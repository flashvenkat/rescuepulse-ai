import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
AXE_JS = PROJECT_ROOT / "frontend" / "node_modules" / "axe-core" / "axe.min.js"
DEMO_DIR = PROJECT_ROOT / "submission" / "demo"
DEMO_DIR.mkdir(parents=True, exist_ok=True)
TESTS_DIR = PROJECT_ROOT / "tests"
PORT = 8012
BASE_URL = f"http://127.0.0.1:{PORT}"

ALL_15_ROUTES = [
    "/",
    "/discover",
    "/pets/pet_demo_tuah",
    "/adopt-or-sponsor/pet_demo_tuah",
    "/sponsor/checkout/cmp_tuah",
    "/supporter",
    "/rescuer",
    "/builder",
    "/risk-ai",
    "/ledger",
    "/sponsor-portal",
    "/transparency",
    "/calculator",
    "/privacy-security",
    "/demo",
]


def wait_for_server(timeout_sec: float = 20.0):
    deadline = time.time() + timeout_sec
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(f"{BASE_URL}/api/v1/health", timeout=2) as r:
                if r.status == 200:
                    return
        except Exception:
            time.sleep(0.35)
    raise RuntimeError("Uvicorn server failed to start for audit.")


def measure_clean_session_transfers(browser):
    """Measure uncached HTTP network byte transfers on Landing vs /risk-ai (Desktop & 3G Low-End Mobile)."""
    results = {}
    for profile_name, throttle_kbps in [("desktop_broadband", None), ("low_end_mobile_3g", 750)]:
        ctx = browser.new_context(viewport={"width": 390 if throttle_kbps else 1280, "height": 844 if throttle_kbps else 800})
        page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        cdp.send("Network.enable")
        if throttle_kbps:
            # Emulate 750 kbps Fast-3G downlink + 100 ms RTT
            cdp.send("Network.emulateNetworkConditions", {
                "offline": False,
                "latency": 100,
                "downloadThroughput": int((throttle_kbps * 1024) / 8),
                "uploadThroughput": int((350 * 1024) / 8),
            })

        req_bytes = {}
        req_urls = {}

        def on_resp(ev):
            req_urls[ev["requestId"]] = ev["response"]["url"]

        def on_fin(ev):
            rid = ev["requestId"]
            req_bytes[rid] = req_bytes.get(rid, 0) + ev.get("encodedDataLength", 0)

        cdp.on("Network.responseReceived", on_resp)
        cdp.on("Network.loadingFinished", on_fin)

        t0 = time.perf_counter()
        page.goto(f"{BASE_URL}/", wait_until="networkidle")
        page.wait_for_selector("h1")
        landing_ms = round((time.perf_counter() - t0) * 1000.0, 1)

        landing_total = sum(req_bytes.values())
        landing_ml_bytes = sum(req_bytes.get(rid, 0) for rid, u in req_urls.items() if "/models/" in u or ".wasm" in u or ".onnx" in u)

        # Now clear counters and open /risk-ai + trigger inference
        req_bytes.clear()
        req_urls.clear()
        t1 = time.perf_counter()
        page.goto(f"{BASE_URL}/risk-ai", wait_until="networkidle")
        page.wait_for_selector("button:has-text('Evaluate Prolonged-Stay Risk')")
        page.click("button:has-text('Evaluate Prolonged-Stay Risk')")
        page.wait_for_selector("text=Server/Browser Delta:", timeout=10000)
        risk_ms = round((time.perf_counter() - t1) * 1000.0, 1)

        risk_total = sum(req_bytes.values())
        risk_ml_bytes = sum(req_bytes.get(rid, 0) for rid, u in req_urls.items() if "/models/" in u or ".wasm" in u or ".onnx" in u)
        results[profile_name] = {
            "landing_load_ms": landing_ms,
            "landing_total_transfer_kb": round(landing_total / 1024.0, 2),
            "landing_ml_or_wasm_kb": round(landing_ml_bytes / 1024.0, 2),
            "risk_ai_nav_plus_infer_ms": risk_ms,
            "risk_ai_incremental_transfer_kb": round(risk_total / 1024.0, 2),
            "risk_ai_model_transfer_kb": round(risk_ml_bytes / 1024.0, 2),
        }
        ctx.close()
    return results


def run_axe_and_ui_audit(browser):
    """Run axe-core accessibility audit + broken image + keyboard focus + simulation disclosure across all 15 routes."""
    assert AXE_JS.exists(), f"Missing axe-core script at {AXE_JS}"
    axe_src = AXE_JS.read_text(encoding="utf-8")

    # bypass_csp=True used strictly in test harness so external axe.min.js runs cleanly while production CSP stays strict ('script-src self')
    ctx = browser.new_context(viewport={"width": 1280, "height": 840}, bypass_csp=True)
    page = ctx.new_page()
    # Sign in cleanly first so gated dashboard views render interactive UI too
    page.goto(f"{BASE_URL}/demo", wait_until="networkidle")
    page.click("button:has-text('Sign In as Supporter')")
    page.wait_for_load_state("networkidle")

    route_audits = []
    for r in ALL_15_ROUTES:
        page.goto(f"{BASE_URL}{r}", wait_until="networkidle")
        page.wait_for_selector("h1", timeout=10000)
        page.wait_for_timeout(200)

        # Check images loaded cleanly, single h1, and simulation disclosure text
        dom_checks = page.evaluate("""() => {
            const imgs = Array.from(document.querySelectorAll('img'));
            const brokenImgs = imgs.filter(im => !im.complete || im.naturalWidth === 0).map(im => im.src);
            const h1s = document.querySelectorAll('h1').length;
            const hasDemoBanner = document.body.innerText.includes('DEMO MODE ACTIVE') && document.body.innerText.includes('SIMULATED');
            return { imgCount: imgs.length, brokenImgs, h1Count: h1s, hasDemoBanner };
        }""")

        # Keyboard Tab focus test
        page.keyboard.press("Tab")
        active_tag = page.evaluate("() => document.activeElement?.tagName || 'NONE'")

        # Inject & run axe-core
        page.add_script_tag(content=axe_src)
        axe_res = page.evaluate("""async () => {
            const res = await axe.run(document, { runOnly: { type: 'tag', values: ['wcag2a', 'wcag2aa'] } });
            return {
                violations: res.violations.map(v => ({ id: v.id, impact: v.impact, help: v.help, nodes: v.nodes.length })),
                passesCount: res.passes.length
            };
        }""")
        route_audits.append({
            "route": r,
            "broken_imgs": dom_checks["brokenImgs"],
            "h1_count": dom_checks["h1Count"],
            "has_demo_banner": dom_checks["hasDemoBanner"],
            "first_tab_focus_tag": active_tag,
            "axe_passes": axe_res["passesCount"],
            "axe_violations": axe_res["violations"],
        })
    ctx.close()
    return route_audits


def record_real_walkthrough_video(browser, fixtures_dir: Path, tmp_dir: Path):
    """Record an authentic live interactive Chromium session across core workflows (< 3 minutes)."""
    vid_dir = tmp_dir / "pw_video"
    vid_dir.mkdir(parents=True, exist_ok=True)
    ctx = browser.new_context(viewport={"width": 1280, "height": 720}, record_video_dir=str(vid_dir), record_video_size={"width": 1280, "height": 720})
    page = ctx.new_page()

    # 1. Landing Hero + Discovery
    page.goto(f"{BASE_URL}/", wait_until="networkidle")
    page.wait_for_timeout(2000)
    page.evaluate("window.scrollBy({top: 320, behavior: 'smooth'})")
    page.wait_for_timeout(1800)

    # 2. Live Fresh ML Inference & Pure-JS Edge Parity
    page.goto(f"{BASE_URL}/risk-ai", wait_until="networkidle")
    page.wait_for_timeout(1000)
    page.set_input_files("input[type='file']", str(fixtures_dir / "test_dark_blurry_pet.jpg"))
    page.wait_for_timeout(700)
    page.click("button:has-text('Evaluate Prolonged-Stay Risk')")
    page.wait_for_selector("text=Server/Browser Delta:", timeout=10000)
    page.evaluate("window.scrollBy({top: 240, behavior: 'smooth'})")
    page.wait_for_timeout(2500)

    # 3. Role Switch -> Rescuer Campaign Builder + PrivacyShield + PawStudio + Publish
    page.goto(f"{BASE_URL}/demo", wait_until="networkidle")
    page.click("button:has-text('Sign In as Rescuer')")
    page.wait_for_function("() => { try { return JSON.parse(localStorage.getItem('rp_user') || '{}').role === 'rescuer'; } catch { return false; } }", timeout=8000)
    page.wait_for_timeout(400)
    page.goto(f"{BASE_URL}/builder", wait_until="networkidle")
    page.wait_for_selector("input[type='file']", timeout=10000)
    page.set_input_files("input[type='file']", str(PROJECT_ROOT / "frontend" / "public" / "pet-media" / "pet_tuah.png"))
    page.wait_for_selector("text=Client Canvas Latency", timeout=10000)
    page.click("button:has-text('Generate Structured Draft')")
    page.wait_for_selector("text=Human Review & Publish Preview", timeout=8000)
    page.wait_for_timeout(1500)
    page.locator("input[type='checkbox']").scroll_into_view_if_needed()
    page.locator("input[type='checkbox']").click()
    page.wait_for_timeout(600)
    page.click("button:has-text('Publish Verified Campaign')")
    page.wait_for_selector("text=[REDACTED_PHONE_MY]", timeout=10000)
    page.wait_for_timeout(2000)

    # 4. Discover -> Adopt or Sponsor -> Checkout + Duplicate 409 Guard -> Ledger -> Transparency -> Calculator
    page.goto(f"{BASE_URL}/discover", wait_until="networkidle")
    page.wait_for_timeout(1600)
    page.goto(f"{BASE_URL}/adopt-or-sponsor/pet_demo_tuah", wait_until="networkidle")
    page.wait_for_timeout(1600)

    page.goto(f"{BASE_URL}/demo", wait_until="networkidle")
    page.click("button:has-text('Sign In as Supporter')")
    page.wait_for_function("() => { try { return JSON.parse(localStorage.getItem('rp_user') || '{}').role === 'supporter'; } catch { return false; } }", timeout=8000)
    page.wait_for_timeout(400)
    page.goto(f"{BASE_URL}/sponsor/checkout/cmp_tuah?amount=25", wait_until="networkidle")
    page.wait_for_timeout(900)
    page.click("button:has-text('Complete Simulated Sponsorship')")
    page.wait_for_selector("text=simulated_succeeded", timeout=8000)
    page.wait_for_timeout(1200)
    page.click("button:has-text('Test Duplicate Replay Rejection')")
    page.wait_for_selector("text=Duplicate transaction rejected", timeout=5000)
    page.wait_for_timeout(1500)

    for route in ("/ledger", "/transparency", "/calculator"):
        page.goto(f"{BASE_URL}{route}", wait_until="networkidle")
        page.wait_for_timeout(1800)

    raw_vid = page.video.path()
    ctx.close()

    mp4_out = DEMO_DIR / "RescuePulse_AI_Demo_Walkthrough.mp4"
    cmd = [
        "ffmpeg", "-y", "-i", str(raw_vid),
        "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=44100",
        "-shortest",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "26",
        "-c:a", "aac", "-b:a", "64k",
        str(mp4_out),
    ]
    subprocess.run(cmd, check=True, capture_output=True)
    return {"mp4_path": str(mp4_out), "size_kb": round(mp4_out.stat().st_size / 1024.0, 1)}


def main():
    tmp_dir = tempfile.mkdtemp(prefix="rp_audit_e2e_")
    db_file = Path(tmp_dir) / "audit.db"
    env = os.environ.copy()
    env["RESCUEPULSE_DB_PATH"] = str(db_file)
    env["APP_ENV"] = "development"
    env["DEMO_MODE"] = "true"
    uv_log = open(Path(tmp_dir) / "uv.log", "w", encoding="utf-8")
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", str(PORT)],
        cwd=str(PROJECT_ROOT),
        env=env,
        stdout=uv_log,
        stderr=subprocess.STDOUT,
    )
    try:
        wait_for_server()
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            net_bench = measure_clean_session_transfers(browser)
            axe_audits = run_axe_and_ui_audit(browser)
            total_violations = sum(len(r["axe_violations"]) for r in axe_audits)
            (TESTS_DIR / "accessibility_and_network_report.json").write_text(
                json.dumps({"network_transfers": net_bench, "total_axe_violations": total_violations, "route_audits": axe_audits}, indent=2),
                encoding="utf-8",
            )
            vid_info = record_real_walkthrough_video(browser, TESTS_DIR / "fixtures", Path(tmp_dir))
            browser.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        uv_log.close()
        shutil.rmtree(tmp_dir, ignore_errors=True)

    total_violations = sum(len(r["axe_violations"]) for r in axe_audits)
    out = {
        "network_transfers": net_bench,
        "total_axe_violations": total_violations,
        "route_audits": axe_audits,
        "live_walkthrough_video": vid_info,
    }
    (TESTS_DIR / "accessibility_and_network_report.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({"network_transfers": net_bench, "total_axe_violations": total_violations, "live_walkthrough_video": vid_info}, indent=2))


if __name__ == "__main__":
    main()
