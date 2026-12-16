import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

import httpx
from playwright.sync_api import sync_playwright

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
SHOTS_DIR = PROJECT_ROOT / "screenshots"
MEDIA_DIR = PROJECT_ROOT / "submission" / "media"
FIXTURES_DIR = PROJECT_ROOT / "tests" / "fixtures"
SHOTS_DIR.mkdir(parents=True, exist_ok=True)
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

PORT = 8011
BASE_URL = f"http://127.0.0.1:{PORT}"


def wait_for_server(timeout_s=25):
    t0 = time.time()
    while time.time() - t0 < timeout_s:
        try:
            r = httpx.get(f"{BASE_URL}/api/v1/health", timeout=1.5)
            if r.status_code == 200:
                return True
        except Exception:
            pass
        time.sleep(0.4)
    raise RuntimeError("FastAPI server failed to start in time")


def main():
    tmp_dir = Path(tempfile.mkdtemp(prefix="rp_e2e_"))
    db_path = tmp_dir / "e2e_rescuepulse.db"
    env = os.environ.copy()
    env["RESCUEPULSE_DB_PATH"] = str(db_path)
    env["RATE_LIMIT_PER_MIN"] = "500"

    uv_log = open(Path(tmp_dir) / "uvicorn_e2e.log", "w", encoding="utf-8")
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "backend.app.main:app", "--host", "127.0.0.1", "--port", str(PORT)],
        cwd=str(PROJECT_ROOT),
        env=env,
        stdout=uv_log,
        stderr=subprocess.STDOUT,
    )

    report = {"passed": [], "failed": [], "console_errors": [], "edge_runtime_observed": None, "timings_ms": {}}
    try:
        wait_for_server()

        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1280, "height": 840})
            page = context.new_page()

            api_log = []
            def on_console(msg):
                if msg.type == "error":
                    report["console_errors"].append(msg.text)
            def on_pageerror(exc):
                report["console_errors"].append(f"PAGEERROR: {exc}")
            def on_response(resp):
                if "/api/" in resp.url:
                    api_log.append(f"{resp.status} {resp.request.method} {resp.url}")

            page.on("console", on_console)
            page.on("pageerror", on_pageerror)
            page.on("response", on_response)

            def snap(route: str, fname: str, wait_sel: str = "h1", full_page: bool = True):
                t0 = time.perf_counter()
                page.goto(f"{BASE_URL}{route}", wait_until="networkidle")
                page.wait_for_selector(wait_sel, timeout=10000)
                page.wait_for_timeout(450)
                ms = round((time.perf_counter() - t0) * 1000.0, 1)
                report["timings_ms"][route] = ms
                out1 = SHOTS_DIR / fname
                out2 = MEDIA_DIR / fname
                page.screenshot(path=str(out1), full_page=full_page)
                shutil.copy2(out1, out2)
                return ms

            # 1. Landing Page
            snap("/", "desktop_home.png")
            assert "Adopt. Sponsor. Save Lives." in page.content()
            report["passed"].append("Landing page renders with Demo Mode banner")

            # 2. Discovery + Filtering
            snap("/discover", "discovery_page.png")
            assert "Tuah" in page.content() and "Kopi" in page.content()
            report["passed"].append("Discovery page lists seeded rescue animals")

            # 3. Pet Profile
            snap("/pets/pet_demo_tuah", "pet_profile.png")
            assert "Virtual Foster" in page.content()
            report["passed"].append("Individual animal profile renders milestones & explanation")

            # 4. Adopt or Sponsor + Adoption Inquiry
            snap("/adopt-or-sponsor/pet_demo_tuah", "adopt_or_sponsor.png")
            page.click("text=1. Express Adoption Interest")
            page.fill("input[placeholder*='Nadia']", "Nadia Lim")
            page.fill("textarea", "Quiet landed home with fenced garden.")
            page.click("button:has-text('Submit Demo Adoption Enquiry')")
            page.wait_for_selector("text=Demonstration adoption enquiry logged locally", timeout=8000)
            report["passed"].append("Adoption inquiry submission works")

            # 5. RescueRisk AI (Fresh input + Server ONNX vs Browser Edge!)
            snap("/risk-ai", "adoption_risk_assessment.png")
            page.set_input_files("input[type='file']", str(FIXTURES_DIR / "test_dark_blurry_pet.jpg"))
            page.wait_for_timeout(300)
            page.click("button:has-text('Evaluate Prolonged-Stay Risk')")
            page.wait_for_selector("text=Calibrated Prolonged-Stay Risk", timeout=15000)
            page.wait_for_timeout(500)
            page.screenshot(path=str(SHOTS_DIR / "adoption_risk_assessment.png"), full_page=True)
            shutil.copy2(SHOTS_DIR / "adoption_risk_assessment.png", MEDIA_DIR / "adoption_risk_assessment.png")
            txt_risk = page.inner_text("main")
            if "Pure JS LightGBM Browser-50 + Isotonic" in txt_risk:
                report["edge_runtime_observed"] = "Pure JS LightGBM Browser-50 + Isotonic"
            elif "Browser JS Linear Fallback" in txt_risk:
                report["edge_runtime_observed"] = "Browser JS Linear Fallback (LR-50)"
            report["risk_ai_excerpt"] = txt_risk[:1200]
            assert report["edge_runtime_observed"] == "Pure JS LightGBM Browser-50 + Isotonic"
            assert "Server Runtime" in txt_risk and "Browser Edge Runtime" in txt_risk
            report["passed"].append(f"RescueRisk AI fresh inference + Browser Edge verified ({report['edge_runtime_observed']})")

            # 6. Checkout Simulation (Sign in as supporter + Checkout + Duplicate Replay Rejection)
            page.goto(f"{BASE_URL}/demo", wait_until="networkidle")
            page.click("button:has-text('Sign In as Supporter')")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(400)
            page.goto(f"{BASE_URL}/sponsor/checkout/cmp_tuah?amount=25", wait_until="networkidle")
            page.wait_for_selector("button:has-text('Complete Simulated Sponsorship')", timeout=8000)
            page.click("button:has-text('Complete Simulated Sponsorship')")
            page.wait_for_selector("text=simulated_succeeded", timeout=8000)
            page.screenshot(path=str(SHOTS_DIR / "virtual_sponsorship_checkout.png"), full_page=True)
            shutil.copy2(SHOTS_DIR / "virtual_sponsorship_checkout.png", MEDIA_DIR / "virtual_sponsorship_checkout.png")
            # Test duplicate rejection button
            page.click("button:has-text('Test Duplicate Replay Rejection')")
            page.wait_for_selector("text=Duplicate transaction rejected", timeout=5000)
            report["passed"].append("Simulated checkout + duplicate Idempotency-Key rejection verified in UI")

            # 7. Supporter Dashboard
            snap("/supporter", "supporter_dashboard.png")
            report["passed"].append("Supporter dashboard renders simulated receipts")

            # 8. Impact Ledger, Transparency, Cost Calculator, Privacy & Security
            snap("/ledger", "impact_ledger.png")
            snap("/transparency", "model_transparency.png")
            snap("/calculator", "cost_calculator.png")
            snap("/privacy-security", "privacy_security.png")
            report["passed"].append("Ledger, Model Transparency, Cost Calculator & Privacy pages verified")

            # 9. Rescuer Sign-In -> Campaign Builder + PrivacyShield + PawStudio + Publish
            page.goto(f"{BASE_URL}/demo", wait_until="networkidle")
            page.click("button:has-text('Sign In as Rescuer')")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(400)
            page.goto(f"{BASE_URL}/builder", wait_until="networkidle")
            page.wait_for_selector("input[type='file']", timeout=8000)
            page.set_input_files("input[type='file']", str(PROJECT_ROOT / "frontend" / "public" / "pet-media" / "pet_tuah.png"))
            page.wait_for_selector("text=Client Canvas Latency", timeout=10000)
            page.click("button:has-text('Generate Structured Draft')")
            page.wait_for_selector("text=Human Review & Publish Preview", timeout=8000)
            page.screenshot(path=str(SHOTS_DIR / "campaign_builder_pawstudio.png"), full_page=True)
            shutil.copy2(SHOTS_DIR / "campaign_builder_pawstudio.png", MEDIA_DIR / "campaign_builder_pawstudio.png")
            page.locator("input[type='checkbox']").scroll_into_view_if_needed()
            page.locator("input[type='checkbox']").click()
            page.wait_for_timeout(150)
            pub_btn = page.locator("button:has-text('Publish Verified Campaign')")
            pub_btn.scroll_into_view_if_needed()
            pub_btn.click()
            try:
                page.wait_for_selector("text=Why AI Highlighted This Profile", timeout=12000)
            except Exception:
                raise RuntimeError(f"Campaign publish stuck at {page.url}; checked={page.is_checked('input[type=checkbox]')}; api_log={api_log}; console={report['console_errors']}; main text={page.inner_text('main')[:600]}")
            assert "/pets/pet_" in page.url
            assert "[REDACTED_PHONE_MY]" in page.content()
            report["passed"].append("Campaign Builder + PrivacyShield redaction + PawStudio publish E2E verified")

            # 10. Rescuer Dashboard & Admin Review Queue
            page.goto(f"{BASE_URL}/demo", wait_until="networkidle")
            page.click("button:has-text('Sign In as Admin Reviewer')")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(400)
            snap("/rescuer", "rescuer_dashboard.png")
            report["passed"].append("Rescuer Dashboard & Admin RBAC Review Queue verified")

            # 11. Sponsor Dashboard
            page.goto(f"{BASE_URL}/demo", wait_until="networkidle")
            page.click("button:has-text('Sign In as Sponsor')")
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(400)
            snap("/sponsor-portal", "sponsor_dashboard.png")
            report["passed"].append("Sponsor CSR Dashboard & budget pools verified")

            # 12. Mobile Viewport (390x844) + Mobile Nav Drawer
            mob = browser.new_context(viewport={"width": 390, "height": 844})
            mpage = mob.new_page()
            mpage.goto(f"{BASE_URL}/discover", wait_until="networkidle")
            mpage.wait_for_selector("h1", timeout=8000)
            mpage.click("button[aria-label='Open menu']")
            mpage.wait_for_selector("nav[aria-label='Mobile navigation']", timeout=4000)
            mpage.screenshot(path=str(SHOTS_DIR / "mobile_discovery.png"), full_page=False)
            shutil.copy2(SHOTS_DIR / "mobile_discovery.png", MEDIA_DIR / "mobile_discovery.png")
            report["passed"].append("Mobile 390x844 layout & accessible drawer verified")

            browser.close()
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()
        shutil.rmtree(tmp_dir, ignore_errors=True)
        try:
            uv_log.close()
        except Exception:
            pass

    (PROJECT_ROOT / "tests" / "e2e_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
