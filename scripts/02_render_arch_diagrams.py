import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["text.parse_math"] = False
import matplotlib.patches as patches
from pathlib import Path
import shutil

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
DOCS_DIR = PROJECT_ROOT / "docs"
MEDIA_DIR = PROJECT_ROOT / "submission" / "media"
DOCS_DIR.mkdir(parents=True, exist_ok=True)
MEDIA_DIR.mkdir(parents=True, exist_ok=True)


def draw_box(ax, x, y, w, h, title, body, header_c="#184d37", fill_c="#faf8f4", edge_c="#184d37"):
    ax.add_patch(patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.06", fc=fill_c, ec=edge_c, lw=1.7))
    ax.add_patch(patches.FancyBboxPatch((x, y + h - 0.38), w, 0.38, boxstyle="round,pad=0.04", fc=header_c, ec=edge_c, lw=1.2))
    ax.text(x + w / 2, y + h - 0.19, title, color="white", ha="center", va="center", fontsize=9.5, fontweight="bold")
    for idx, line in enumerate(body):
        ax.text(x + 0.12, y + h - 0.62 - idx * 0.25, line, color="#1b2622", ha="left", va="center", fontsize=8.0)


def make_system_arch():
    fig, ax = plt.subplots(figsize=(13.5, 8.0))
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 8.0)
    ax.axis("off")
    fig.patch.set_facecolor("#faf8f4")

    draw_box(ax, 0.4, 5.0, 4.0, 2.5, "Browser SPA (React 19 + TS + Lazy Routes)", [
        "15 Accessible Routes (0 axe-core WCAG AA errs)",
        "Edge AI: Pure-JS LGBM Tree JSON (27.3 KB gz)",
        "PawStudio Canvas CV ($0 Server GPU)",
        "PrivacyShield Client Pre-Scan ($0 Server Cost)",
        "Interactive Cost & Impact Calculator",
    ], header_c="#184d37", fill_c="#f2f7f4")

    draw_box(ax, 5.0, 4.5, 4.1, 3.0, "FastAPI Backend (Python 3.12 Fail-Closed)", [
        "Security: Fail-Closed Secret, Strict CSP, GZip",
        "Auth: PBKDF2-SHA256 + HMAC Bearer + WAL Lock",
        "ML Service: LGBM Browser-50 + Nested Isotonic",
        "PrivacyShield Authoritative Redaction (1.00 F1)",
        "Payment Sim Adapter (ToyyibPay/Billplz/Stripe)",
        "Abuse: Atomic Cap + Idempotency + dHash/IF",
    ], header_c="#2a7b76", fill_c="#eef6f6")

    draw_box(ax, 9.7, 5.0, 3.4, 2.5, "Persistence & Artifacts", [
        "SQLite WAL (Postgres/Supabase ready)",
        "Atomic Updates: sponsorships, sponsor_pools,",
        "  expenses_ledger, review_queue, audit",
        "ml/artifacts/: LGBM Joblib (314 KB),",
        "  Pure-JS JSON (112 KB raw / 27.3 KB gz)",
    ], header_c="#334155", fill_c="#f4f6f8")

    draw_box(ax, 0.4, 1.0, 3.8, 2.8, "Payment Simulation Adapter", [
        "Provider-Independent (NO REAL CHARGES)",
        "ToyyibPay FPX Sim: RM1.00 flat/tx",
        "Billplz FPX Sim: RM1.25/tx",
        "Stripe Card Sim: 3% + RM1.00",
        "Idempotency-Key + Atomic Double-Refund Guard",
    ], header_c="#b45309", fill_c="#fffbeb", edge_c="#b45309")

    draw_box(ax, 4.8, 1.0, 4.3, 2.8, "Offline Leak-Free Nested ML Pipeline", [
        "PetFinder.my Historical Data (14,993 train)",
        "Nested 5x3 Duplicate-Aware GroupKFold",
        "50 Identical Server/Browser Features ($0 API)",
        "120/120 Bit-Exact Server-Browser Parity (0.00)",
        "Outputs: 0.7631 ROC-AUC, 0.0054 ECE + CIs",
    ], header_c="#184d37", fill_c="#f2f7f4")

    draw_box(ax, 9.7, 1.0, 3.4, 2.8, "Target Low-Cost Cloud Footprint", [
        "Static UI: Cloudflare Pages ($0/mo)",
        "API: Workers / Light Container ($0-$5/mo)",
        "DB: SQLite / Supabase ($0-$25/mo)",
        "Est Infra / 1k MAUs: $0 - $5.50 / mo",
        "MIT Code / CC BY 4.0 Documentation",
    ], header_c="#0f766e", fill_c="#f0fdfa")

    kw = dict(arrowstyle="<->", lw=1.8, color="#184d37")
    ax.annotate("", xy=(5.0, 6.2), xytext=(4.4, 6.2), arrowprops=kw)
    ax.annotate("", xy=(9.7, 6.2), xytext=(9.1, 6.2), arrowprops=kw)
    ax.annotate("", xy=(2.3, 3.8), xytext=(5.5, 4.5), arrowprops=dict(arrowstyle="->", lw=1.5, color="#b45309"))
    ax.annotate("", xy=(7.0, 4.5), xytext=(7.0, 3.8), arrowprops=dict(arrowstyle="->", lw=1.6, color="#184d37"))
    ax.annotate("", xy=(11.4, 5.0), xytext=(11.4, 3.8), arrowprops=dict(arrowstyle="<->", lw=1.4, color="#0f766e"))

    ax.set_title("RescuePulse AI — System Architecture (Budget Deployment & Edge AI)", fontsize=13.5, fontweight="bold", color="#184d37", pad=12)
    fig.tight_layout()
    fig.savefig(DOCS_DIR / "SYSTEM_ARCHITECTURE.png", dpi=150)
    shutil.copy2(DOCS_DIR / "SYSTEM_ARCHITECTURE.png", MEDIA_DIR / "system_architecture.png")
    plt.close(fig)


def make_data_flow():
    fig, ax = plt.subplots(figsize=(13.5, 6.5))
    ax.set_xlim(0, 13.5)
    ax.set_ylim(0, 6.5)
    ax.axis("off")
    fig.patch.set_facecolor("#faf8f4")

    steps = [
        (0.3, 3.5, 2.3, 2.1, "1. Rescuer Input", ["Pet traits + story", "Photo upload (<=5MB)", "Care milestones", "Target RM goal"], "#184d37"),
        (3.0, 3.5, 2.3, 2.1, "2. Privacy & CV Edge", ["PrivacyShield PII scan", "Human redaction gate", "Canvas blur/bright QA", "SHA-256/dHash check"], "#2a7b76"),
        (5.7, 3.5, 2.3, 2.1, "3. RescueRisk AI", ["75 deployable feats", "Calibrated prob [0..1]", "Missingness warnings", "Profile uplift tips"], "#184d37"),
        (8.4, 3.5, 2.3, 2.1, "4. Adopt / Sponsor", ["Discovery filter", "Adoption inquiry OR", "Virtual Foster RM15+", "Idempotent Sim Pay"], "#b45309"),
        (11.1, 3.5, 2.1, 2.1, "5. Impact Ledger", ["Simulated receipts", "Sponsor budget match", "Rescuer expenses", "Review queue audit"], "#334155"),
    ]
    for x, y, w, h, t, b, c in steps:
        draw_box(ax, x, y, w, h, t, b, header_c=c)
    for i in range(4):
        x0 = steps[i][0] + steps[i][2]
        x1 = steps[i + 1][0]
        ax.annotate("", xy=(x1, 4.55), xytext=(x0, 4.55), arrowprops=dict(arrowstyle="->", lw=2.0, color="#184d37"))

    draw_box(ax, 1.5, 0.7, 10.5, 1.9, "Security, Ethics & Governance Spine (Continuous Across All Flows)", [
        "1. NEVER auto-hide or penalize high-risk pets; risk highlights overlooked pets for extra virtual foster support.",
        "2. Strictly label [SIMULATED CONTRIBUTION] vs [RESCUER-REPORTED EXPENSE] vs [INDEPENDENTLY VERIFIED EXPENSE].",
        "3. IsolationForest & duplicate hash matches feed Manual Review Queue as suspicious-pattern indicators (not fraud verdicts).",
    ], header_c="#1e293b", fill_c="#f1f5f9")
    ax.set_title("RescuePulse AI — End-to-End Data & Safeguarding Flow", fontsize=13.5, fontweight="bold", color="#184d37", pad=10)
    fig.tight_layout()
    fig.savefig(DOCS_DIR / "DATA_FLOW_DIAGRAM.png", dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    make_system_arch()
    make_data_flow()
    print("Architecture and Data Flow diagrams generated.")
