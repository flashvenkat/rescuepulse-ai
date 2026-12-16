import json
import time
import urllib.request
import urllib.error
from pathlib import Path
from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
PUBLIC_URL = "https://rescuepulse-ai.onrender.com"
SCREENSHOT_DIR = PROJECT_ROOT / "screenshots"
REPORT_OUT = PROJECT_ROOT / "tests" / "public_deployment_e2e_report.json"


def check_http_and_headers():
    req = urllib.request.Request(f"{PUBLIC_URL}/api/v1/health", method="GET")
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=45) as resp:
        health_ms = round((time.perf_counter() - t0) * 1000, 1)
        headers = {k.lower(): v for k, v in resp.headers.items()}
        health = json.loads(resp.read().decode("utf-8"))

    pets = json.loads(urllib.request.urlopen(f"{PUBLIC_URL}/api/v1/pets", timeout=30).read().decode("utf-8"))

    # Invalid input check (negative age must return 422, never 500)
    bad_status = None
    try:
        bad_req = urllib.request.Request(
            f"{PUBLIC_URL}/api/v1/ml/assess-risk",
            data=json.dumps({"age_months": -5, "species": 99}).encode(),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(bad_req, timeout=20)
    except urllib.error.HTTPError as e:
        bad_status = e.code

    return {
        "health": health,
        "health_latency_ms": health_ms,
        "showcase_pets_count": pets.get("count", len(pets.get("items", []))),
        "invalid_input_http_status": bad_status,
        "security_headers": {
            "x-content-type-options": headers.get("x-content-type-options"),
            "x-frame-options": headers.get("x-frame-options"),
            "content-security-policy-present": bool(headers.get("content-security-policy")),
        },
    }


def run_playwright_e2e():
    passed = []
    failed = []
    unexpected_console_errors = []
    failed_requests = []
    timings_ms = {}
    risk_excerpt = ""

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        ctx = browser.new_context(viewport={"width": 1280, "height": 840})
        page = ctx.new_page()

        def on_console(msg):
            if msg.type == "error":
                txt = msg.text
                if "409" not in txt:
                    unexpected_console_errors.append(txt)

        def on_response(resp):
            if resp.status >= 400 and resp.status != 409:
                failed_requests.append(f"{resp.status} {resp.url}")

        page.on("console", on_console)
        page.on("response", on_response)

        # 1. Landing page + demo banner + images
        t0 = time.perf_counter()
        page.goto(f"{PUBLIC_URL}/", wait_until="networkidle", timeout=60000)
        timings_ms["/"] = round((time.perf_counter() - t0) * 1000, 1)
        assert "DEMO MODE ACTIVE" in page.inner_text("body")
        broken_imgs = page.evaluate("() => Array.from(document.images).filter(i => !i.complete || i.naturalWidth === 0).map(i => i.src)")
        assert len(broken_imgs) == 0, f"Broken images: {broken_imgs}"
        page.screenshot(path=str(SCREENSHOT_DIR / "live_render_home.png"), full_page=False)
        passed.append("Landing page HTTPS load + Demo Mode banner + zero broken images")

        # 2. Discovery page
        t0 = time.perf_counter()
        page.goto(f"{PUBLIC_URL}/discover", wait_until="networkidle")
        timings_ms["/discover"] = round((time.perf_counter() - t0) * 1000, 1)
        assert "Tuah" in page.inner_text("body")
        passed.append("Discovery page renders live seeded showcase animals")

        # 3. Fresh ML Risk Assessment + Server/Browser Exact Parity
        t0 = time.perf_counter()
        page.goto(f"{PUBLIC_URL}/risk-ai", wait_until="networkidle")
        page.set_input_files("input[type='file']", str(PROJECT_ROOT / "tests" / "fixtures" / "test_dark_blurry_pet.jpg"))
        page.click("button:has-text('Evaluate Prolonged-Stay Risk')")
        page.wait_for_selector("text=Server/Browser Delta: 0.0000", timeout=20000)
        timings_ms["/risk-ai_infer"] = round((time.perf_counter() - t0) * 1000, 1)
        risk_excerpt = page.inner_text("main")[:2000]
        assert "Pure JS LightGBM Browser-50 + Isotonic" in risk_excerpt
        page.screenshot(path=str(SCREENSHOT_DIR / "live_render_risk_ai.png"), full_page=False)
        passed.append("Live /risk-ai fresh inference & 0.0000 Server/Browser parity")

        # 4. Demo Rescuer -> Campaign Builder + PrivacyShield redaction
        page.goto(f"{PUBLIC_URL}/demo", wait_until="networkidle")
        page.click("button:has-text('Sign In as Rescuer')")
        page.wait_for_function("() => { try { return JSON.parse(localStorage.getItem('rp_user') || '{}').role === 'rescuer'; } catch { return false; } }", timeout=10000)
        page.goto(f"{PUBLIC_URL}/builder", wait_until="networkidle")
        page.set_input_files("input[type='file']", str(PROJECT_ROOT / "frontend" / "public" / "pet-media" / "pet_tuah.png"))
        page.wait_for_selector("text=Client Canvas Latency", timeout=15000)
        page.click("button:has-text('Generate Structured Draft')")
        page.wait_for_selector("text=Human Review & Publish Preview", timeout=10000)
        page.locator("input[type='checkbox']").scroll_into_view_if_needed()
        page.locator("input[type='checkbox']").click()
        page.click("button:has-text('Publish Verified Campaign')")
        page.wait_for_selector("text=[REDACTED_PHONE_MY]", timeout=15000)
        passed.append("Rescuer Campaign Builder + PrivacyShield redaction + PawStudio live")

        # 5. Demo Supporter -> Simulated Checkout + 409 Idempotency Guard
        page.goto(f"{PUBLIC_URL}/demo", wait_until="networkidle")
        page.click("button:has-text('Sign In as Supporter')")
        page.wait_for_function("() => { try { return JSON.parse(localStorage.getItem('rp_user') || '{}').role === 'supporter'; } catch { return false; } }", timeout=10000)
        page.goto(f"{PUBLIC_URL}/sponsor/checkout/cmp_tuah?amount=25", wait_until="networkidle")
        page.click("button:has-text('Complete Simulated Sponsorship')")
        page.wait_for_selector("text=simulated_succeeded", timeout=10000)
        page.click("button:has-text('Test Duplicate Replay Rejection')")
        page.wait_for_selector("text=Duplicate transaction rejected", timeout=10000)
        page.screenshot(path=str(SCREENSHOT_DIR / "live_render_checkout.png"), full_page=False)
        passed.append("Simulated FPX checkout + HTTP 409 duplicate replay rejection")

        # 6. Remaining core routes
        for r in ("/supporter", "/rescuer", "/sponsor-portal", "/ledger", "/transparency", "/calculator", "/privacy-security"):
            t0 = time.perf_counter()
            page.goto(f"{PUBLIC_URL}{r}", wait_until="networkidle")
            timings_ms[r] = round((time.perf_counter() - t0) * 1000, 1)
            assert len(page.inner_text("main").strip()) > 50, f"Empty main on {r}"
        passed.append("All dashboards, ledger, transparency, calculator & privacy routes rendered")

        # 7. Mobile responsive check (390x844)
        mob = browser.new_context(viewport={"width": 390, "height": 844})
        mp = mob.new_page()
        mp.goto(f"{PUBLIC_URL}/", wait_until="networkidle")
        mp.click("button[aria-label='Open menu']")
        mp.locator("a:has-text('Discover Pets')").last.wait_for(state="visible", timeout=8000)
        mp.screenshot(path=str(SCREENSHOT_DIR / "live_render_mobile.png"), full_page=False)
        overflow = mp.evaluate("() => document.documentElement.scrollWidth > window.innerWidth + 2")
        assert not overflow, "Mobile horizontal overflow detected!"
        mob.close()
        passed.append("Mobile 390x844 responsive layout & navigation drawer")

        browser.close()

    return {
        "passed": passed,
        "failed": failed,
        "unexpected_console_errors": unexpected_console_errors,
        "failed_requests": failed_requests,
        "timings_ms": timings_ms,
        "risk_excerpt": risk_excerpt,
    }


def main():
    http_res = check_http_and_headers()
    pw_res = run_playwright_e2e()
    report = {
        "public_url": PUBLIC_URL,
        "http_checks": http_res,
        "playwright_checks": pw_res,
    }
    REPORT_OUT.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    assert not pw_res["unexpected_console_errors"], f"Console errors: {pw_res['unexpected_console_errors']}"
    assert not pw_res["failed_requests"], f"Failed API requests: {pw_res['failed_requests']}"
    assert http_res["invalid_input_http_status"] in (400, 422)


if __name__ == "__main__":
    main()
