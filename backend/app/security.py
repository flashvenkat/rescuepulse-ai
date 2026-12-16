import base64
import hashlib
import hmac
import io
import json
import secrets
import time
from collections import defaultdict, deque
from typing import Dict, Optional, Tuple

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from PIL import Image

from backend.app.config import AUTH_SECRET_KEY, MAX_UPLOAD_BYTES, RATE_LIMIT_PER_MIN

bearer_scheme = HTTPBearer(auto_error=False)


def hash_password(password: str, salt: Optional[str] = None) -> str:
    salt_hex = salt or secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 200_000)
    return f"pbkdf2_sha256${salt_hex}${dk.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        alg, salt_hex, expected_hex = stored.split("$", 2)
        if alg != "pbkdf2_sha256":
            return False
        dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), bytes.fromhex(salt_hex), 200_000)
        return hmac.compare_digest(dk.hex(), expected_hex)
    except Exception:
        return False


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def _b64url_decode(s: str) -> bytes:
    pad = "=" * (-len(s) % 4)
    return base64.urlsafe_b64decode(s + pad)


def create_token(user_id: str, email: str, role: str, full_name: str, ttl_sec: int = 86400) -> str:
    header = _b64url(json.dumps({"alg": "HS256", "typ": "JWT"}).encode("utf-8"))
    payload = _b64url(json.dumps({
        "sub": user_id,
        "email": email,
        "role": role,
        "name": full_name,
        "iat": int(time.time()),
        "exp": int(time.time()) + ttl_sec,
    }).encode("utf-8"))
    signing_input = f"{header}.{payload}".encode("ascii")
    sig = hmac.new(AUTH_SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()
    return f"{header}.{payload}.{_b64url(sig)}"


def decode_token(token: str) -> Dict:
    try:
        parts = token.split(".")
        if len(parts) != 3:
            raise ValueError("Malformed token")
        header_raw = json.loads(_b64url_decode(parts[0]))
        if header_raw.get("alg") != "HS256":
            raise ValueError("Unsupported alg")
        signing_input = f"{parts[0]}.{parts[1]}".encode("ascii")
        expected_sig = hmac.new(AUTH_SECRET_KEY.encode("utf-8"), signing_input, hashlib.sha256).digest()
        actual_sig = _b64url_decode(parts[2])
        if not hmac.compare_digest(expected_sig, actual_sig):
            raise ValueError("Invalid signature")
        payload = json.loads(_b64url_decode(parts[1]))
        if int(payload.get("exp", 0)) < int(time.time()):
            raise ValueError("Token expired")
        return payload
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=f"Invalid or expired credentials: {exc}")


async def get_current_user(creds: Optional[HTTPAuthorizationCredentials] = Depends(bearer_scheme)) -> Dict:
    if not creds or not creds.credentials:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Authentication required")
    return decode_token(creds.credentials)


def require_roles(*allowed_roles: str):
    async def checker(user: Dict = Depends(get_current_user)) -> Dict:
        if user.get("role") not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Role '{user.get('role')}' is not authorized for this resource (requires {', '.join(allowed_roles)}).",
            )
        return user
    return checker


class SlidingRateLimiter:
    def __init__(self, max_per_min: int = RATE_LIMIT_PER_MIN):
        self.max_per_min = max_per_min
        self.events: Dict[str, deque] = defaultdict(deque)

    def check(self, key: str):
        now = time.time()
        q = self.events[key]
        while q and now - q[0] > 60.0:
            q.popleft()
        if len(q) >= self.max_per_min:
            raise HTTPException(status_code=429, detail="Rate limit exceeded. Please wait before retrying.")
        q.append(now)

    def reset(self):
        self.events.clear()


rate_limiter = SlidingRateLimiter()


def validate_image_upload(raw_bytes: bytes) -> Tuple[str, int, int]:
    if not raw_bytes:
        raise HTTPException(status_code=400, detail="Empty file uploaded.")
    if len(raw_bytes) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"File exceeds {MAX_UPLOAD_BYTES // (1024*1024)} MB upload cap.")
    # Magic byte check: JPEG (FF D8 FF) or PNG (89 50 4E 47 0D 0A 1A 0A)
    is_jpeg = raw_bytes[:3] == b"\xff\xd8\xff"
    is_png = raw_bytes[:8] == b"\x89PNG\r\n\x1a\n"
    if not (is_jpeg or is_png):
        raise HTTPException(status_code=400, detail="Unsupported image signature. Only valid JPEG or PNG images are accepted.")
    try:
        with Image.open(io.BytesIO(raw_bytes)) as im:
            im.load()
            w, h = im.size
            fmt = im.format or ("JPEG" if is_jpeg else "PNG")
        if w < 16 or h < 16 or w > 12000 or h > 12000:
            raise HTTPException(status_code=400, detail="Image dimensions out of supported range (16px to 12,000px).")
        return fmt, int(w), int(h)
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(status_code=400, detail="Corrupted or unreadable image file.")


def ip_hash(request: Request) -> str:
    host = request.client.host if request.client else "unknown"
    return hashlib.sha256(f"rp-ip-{host}".encode("utf-8")).hexdigest()[:16]
