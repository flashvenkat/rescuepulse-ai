from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
import pandas as pd

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
FIN_DIR = PROJECT_ROOT / "financial"
MEDIA_DIR = PROJECT_ROOT / "submission" / "media"
FIN_DIR.mkdir(parents=True, exist_ok=True)
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

FX_MYR_PER_USD = 4.45  # Explicitly tagged [REFERENCE ASSUMPTION]

# Scenarios for RescuePulse AI (per 1,000 MAUs unless noted in Traffic Stress Test)
SCENARIOS = [
    {
        "name": "Conservative",
        "maus": 1000,
        "donor_cvr_pct": 1.2,
        "avg_gift_myr": 20.0,
        "repeat_mult": 1.0,
        "sponsor_rev_myr": 0.0,
        "keepsake_rev_myr": 0.0,
        "gw_pct": 0.005, "gw_flat_myr": 1.00,  # ~90% ToyyibPay FPX + ~10% Stripe card
        "hosting_usd": 0.0,    # Cloudflare Pages + Workers Free (100k req/day)
        "storage_db_usd": 0.0, # SQLite / Supabase Free (500 MB)
        "inference_usd": 0.0,  # Browser Edge AI + Canvas CV ($0)
        "mod_usd": 20.0,       # Part-time manual verification allowance
        "maint_usd": 10.0,     # Routine maintenance reserve
        "epistemic": "Mixed: Public Cloudflare/ToyyibPay rates + Unverified 1.2% CVR & RM20 gift hypothesis",
    },
    {
        "name": "Base",
        "maus": 1000,
        "donor_cvr_pct": 3.0,
        "avg_gift_myr": 35.0,
        "repeat_mult": 1.15,
        "sponsor_rev_myr": 300.0,
        "keepsake_rev_myr": 0.0,  # Zero premium revenue included (no paid keepsake checkout built in V2)
        "gw_pct": 0.006, "gw_flat_myr": 1.00,
        "hosting_usd": 5.0,    # Cloudflare Workers Paid ($5/mo, 10M req)
        "storage_db_usd": 0.0, # Lightweight DB / Free tier active
        "inference_usd": 0.5,  # Minimal server fallback CPU
        "mod_usd": 35.0,       # Moderation / KYC review reserve
        "maint_usd": 15.0,     # Maintenance & backups
        "epistemic": "Mixed: Public pricing + Unverified 3.0% MAU CVR, RM35 gift & RM300 CSR match",
    },
    {
        "name": "Optimistic",
        "maus": 1000,
        "donor_cvr_pct": 6.0,
        "avg_gift_myr": 50.0,
        "repeat_mult": 1.30,
        "sponsor_rev_myr": 1000.0,
        "keepsake_rev_myr": 0.0,  # Zero unbuilt premium revenue
        "gw_pct": 0.008, "gw_flat_myr": 1.00,
        "hosting_usd": 10.0,   # Workers + light API container
        "storage_db_usd": 25.0,# Supabase Pro ($25/mo, always-on 8 GB)
        "inference_usd": 1.5,  # Edge-first + light server scoring
        "mod_usd": 60.0,       # Expanded shelter/vet receipt verification
        "maint_usd": 25.0,
        "epistemic": "Mixed: Public pricing + Optimistic 6.0% CVR & RM1,000 sponsor match hypothesis",
    },
    {
        "name": "Zero-Sponsor Stress",
        "maus": 1000,
        "donor_cvr_pct": 2.5,
        "avg_gift_myr": 30.0,
        "repeat_mult": 1.10,
        "sponsor_rev_myr": 0.0,
        "keepsake_rev_myr": 0.0,
        "gw_pct": 0.005, "gw_flat_myr": 1.00,
        "hosting_usd": 5.0,
        "storage_db_usd": 0.0,
        "inference_usd": 0.5,
        "mod_usd": 30.0,
        "maint_usd": 10.0,
        "epistemic": "Stress Test: 100% corporate sponsorship removed",
    },
    {
        "name": "Zero-Donation Stress",
        "maus": 1000,
        "donor_cvr_pct": 0.0,
        "avg_gift_myr": 0.0,
        "repeat_mult": 1.0,
        "sponsor_rev_myr": 0.0,
        "keepsake_rev_myr": 0.0,
        "gw_pct": 0.0, "gw_flat_myr": 0.0,
        "hosting_usd": 0.0,
        "storage_db_usd": 0.0,
        "inference_usd": 0.0,
        "mod_usd": 10.0,
        "maint_usd": 5.0,
        "epistemic": "Stress Test: Worst-case RM0 inflow (measures max cash burn = $15/mo)",
    },
    {
        "name": "Zero-Free-Tier Stress (All Paid Infra)",
        "maus": 1000,
        "donor_cvr_pct": 3.0,
        "avg_gift_myr": 35.0,
        "repeat_mult": 1.15,
        "sponsor_rev_myr": 300.0,
        "keepsake_rev_myr": 0.0,
        "gw_pct": 0.006, "gw_flat_myr": 1.00,
        "hosting_usd": 5.0,
        "storage_db_usd": 25.0,  # Managed Postgres Pro ($25/mo) if free tiers end
        "inference_usd": 1.0,
        "mod_usd": 35.0,
        "maint_usd": 15.0,
        "epistemic": "Stress Test: Assumes zero free tiers remain available ($31/mo paid infra)",
    },
    {
        "name": "10x Traffic Stress (10k MAUs)",
        "maus": 10000,
        "donor_cvr_pct": 3.0,
        "avg_gift_myr": 35.0,
        "repeat_mult": 1.15,
        "sponsor_rev_myr": 2500.0,
        "keepsake_rev_myr": 0.0,
        "gw_pct": 0.006, "gw_flat_myr": 1.00,
        "hosting_usd": 20.0,   # Cloudflare Workers + redundant API
        "storage_db_usd": 25.0,# Supabase Pro ($25/mo handles 100k MAU auth)
        "inference_usd": 4.0,  # Browser Edge handles ~90% of risk/CV checks
        "mod_usd": 220.0,      # Scaled human KYC review
        "maint_usd": 50.0,
        "epistemic": "Stress Test: 10,000 MAUs verifying sub-linear edge infra scaling",
    },
]


def compute_rows():
    rows = []
    for s in SCENARIOS:
        tx = s["maus"] * (s["donor_cvr_pct"] / 100.0) * s["repeat_mult"]
        prem_tx = s["keepsake_rev_myr"] / 20.0 if s["keepsake_rev_myr"] > 0 else 0.0
        gross_don = tx * s["avg_gift_myr"]
        gross_total = gross_don + s["sponsor_rev_myr"] + s["keepsake_rev_myr"]
        gw_fee = (gross_don + s["keepsake_rev_myr"]) * s["gw_pct"] + (tx + prem_tx) * s["gw_flat_myr"]
        infra_usd = s["hosting_usd"] + s["storage_db_usd"] + s["inference_usd"]
        op_usd = infra_usd + s["mod_usd"] + s["maint_usd"]
        op_myr = op_usd * FX_MYR_PER_USD
        net_myr = gross_total - gw_fee - op_myr
        net_usd = net_myr / FX_MYR_PER_USD
        infra_myr = infra_usd * FX_MYR_PER_USD

        net_per_tx = s["avg_gift_myr"] * (1.0 - s["gw_pct"]) - s["gw_flat_myr"] if s["avg_gift_myr"] > 0 else 0.0
        be_infra_tx = (infra_myr / net_per_tx) if net_per_tx > 0 else 0.0
        be_full_tx = (op_myr / net_per_tx) if net_per_tx > 0 else 0.0

        rows.append({
            "Scenario": s["name"],
            "MAUs": s["maus"],
            "Donor_CVR_Pct": s["donor_cvr_pct"],
            "Donation_Tx": round(tx, 1),
            "Avg_Gift_MYR": s["avg_gift_myr"],
            "Gross_Donations_MYR": round(gross_don, 2),
            "Sponsor_Funding_MYR": s["sponsor_rev_myr"],
            "Premium_Keepsake_MYR": s["keepsake_rev_myr"],
            "Gross_Total_MYR": round(gross_total, 2),
            "Payment_Fees_MYR": round(gw_fee, 2),
            "Hosting_USD": s["hosting_usd"],
            "Storage_DB_USD": s["storage_db_usd"],
            "Inference_USD": s["inference_usd"],
            "Infra_Subtotal_USD": round(infra_usd, 2),
            "Moderation_USD": s["mod_usd"],
            "Maintenance_USD": s["maint_usd"],
            "Total_Op_Cost_USD": round(op_usd, 2),
            "Total_Op_Cost_MYR": round(op_myr, 2),
            "Net_Welfare_MYR": round(net_myr, 2),
            "Net_Welfare_USD": round(net_usd, 2),
            "Cost_Per_MAU_USD": round(op_usd / s["maus"], 4),
            "Infra_Per_1k_MAU_USD": round(infra_usd / (s["maus"] / 1000.0), 2),
            "Cost_Per_Sponsorship_USD": round(op_usd / tx, 2) if tx > 0 else None,
            "Fundraising_to_Infra_Ratio": round(gross_total / infra_myr, 2) if infra_myr > 0 else None,
            "Breakeven_Tx_Infra": round(be_infra_tx, 1),
            "Breakeven_Tx_Full_Op": round(be_full_tx, 1),
            "Epistemic_Tag": s["epistemic"],
        })
    return pd.DataFrame(rows)


def write_excel(df: pd.DataFrame):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Scenarios_Model"

    hdr_fill = PatternFill("solid", fgColor="184D37")
    hdr_font = Font(color="FFFFFF", bold=True)
    for c_idx, col in enumerate(df.columns, 1):
        cell = ws.cell(row=1, column=c_idx, value=col)
        cell.fill = hdr_fill
        cell.font = hdr_font
        cell.alignment = Alignment(horizontal="center", wrap_text=True)

    for r_idx, row in enumerate(df.itertuples(index=False), 2):
        for c_idx, val in enumerate(row, 1):
            ws.cell(row=r_idx, column=c_idx, value=val)

    for col in ws.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(max_len + 3, 12), 42)

    # Sheet 2: Documented Price Benchmarks & Explicit Classification
    ws2 = wb.create_sheet("Documented_Benchmarks")
    bench = [
        ["Category", "Provider / Source", "Published Price / Metric", "Verification Date & Source", "Classification", "Notes"],
        ["Static UI Hosting", "Cloudflare Pages", "$0/mo unlimited bandwidth (or $20 Pro)", "Public docs checked 2026-12-16", "PUBLICLY DOCUMENTED", "Browser LightGBM JSON ($0 WASM) cuts egress"],
        ["Serverless Compute", "Cloudflare Workers / Fly.io", "$0 Free (100k req/day) / $5/mo Paid (10M req)", "Public pricing checked 2026-12-16", "PUBLICLY DOCUMENTED", "Free tier NOT assumed permanent (see Stress scenario)"],
        ["Database", "Supabase PostgreSQL", "$0 Free (500MB, pauses 7d idle) / $25/mo Pro", "Public pricing checked 2026-12-16", "PUBLICLY DOCUMENTED", "Local dev uses $0 SQLite; Zero-Free-Tier budgets $25/mo"],
        ["FPX Payment Rail", "ToyyibPay Malaysia", "RM1.00 flat per tx, RM0 monthly", "Public ToyyibPay pricing checked 2026-12-16", "PUBLICLY DOCUMENTED", "6.67% on RM15, 2.00% on RM50"],
        ["FPX Payment Rail", "Billplz Malaysia", "RM1.25/tx Basic (RM0/mo) / RM0.75 Pro (RM999/yr)", "Public Billplz pricing checked 2026-12-16", "PUBLICLY DOCUMENTED", "Pro saves money >1,332 tx/yr"],
        ["Card Payment Rail", "Stripe Malaysia", "3.0% + RM1.00 domestic (+1% intl)", "Public Stripe MY pricing checked 2026-12-16", "PUBLICLY DOCUMENTED", "Higher drag vs pure FPX"],
        ["Edge ML Inference", "RescuePulse Pure-JS LGBM Browser-50 + CPU", "Pure-JS JSON (<350 KB, $0 WASM) / CPU <1 ms", "Locally benchmarked 2026-12-16", "MEASURED TECHNICAL COST", "$0 external LLM / GPU API cost"],
        ["Moderation & Maint", "Manual Shelter Verification Reserve", "$15–$85/mo (1k MAUs)", "Engineering ops estimate (no historical ledger)", "ESTIMATED OPERATING COST", "Manual human KYC/disbursement checks"],
        ["MAU Conversion", "RescuePulse Planning Hypothesis", "1.2%–6.0% MAU CVR; RM20–RM50 gift; RM0 keepsake", "Historical data has 0 donation labels", "HYPOTHETICAL REVENUE", "Requires live NGO pilot validation"],
    ]
    for r_idx, r in enumerate(bench, 1):
        for c_idx, val in enumerate(r, 1):
            c = ws2.cell(row=r_idx, column=c_idx, value=val)
            if r_idx == 1:
                c.fill = hdr_fill
                c.font = hdr_font
    for col in ws2.columns:
        max_len = max(len(str(cell.value or "")) for cell in col)
        ws2.column_dimensions[col[0].column_letter].width = min(max_len + 4, 48)

    wb.save(FIN_DIR / "FINANCIAL_MODEL.xlsx")


def make_charts(df: pd.DataFrame):
    # Sensitivity across CVR (0.5% to 7.0%) at Base parameters (1k MAU)
    cvrs = np.linspace(0.5, 7.0, 14)
    net_fpx = []
    net_stripe = []
    net_llm = []
    for c in cvrs:
        tx = 1000 * (c / 100.0) * 1.15
        gross = tx * 35.0 + 300.0  # Base RM35 gift + RM300 sponsor
        op_edge = (5.5 + 35.0 + 15.0) * FX_MYR_PER_USD
        op_llm = (63.0 + 35.0 + 15.0) * FX_MYR_PER_USD
        net_fpx.append(gross - (tx * 1.00) - op_edge)
        net_stripe.append(gross - (tx * (35.0 * 0.03 + 1.00)) - op_edge)
        net_llm.append(gross - (tx * (35.0 * 0.03 + 1.00)) - op_llm)

    fig, ax = plt.subplots(figsize=(8.6, 4.9))
    ax.plot(cvrs, net_fpx, "o-", color="#184d37", lw=2.2, label="RescuePulse Edge + ToyyibPay FPX ($5.50 infra)")
    ax.plot(cvrs, net_stripe, "s--", color="#2a7b76", lw=1.8, label="RescuePulse Edge + Stripe Card ($5.50 infra)")
    ax.plot(cvrs, net_llm, "^:", color="#b45309", lw=1.8, label="Hosted LLM API + Stripe Card ($63.00 infra)")
    ax.axhline(0, color="#991b1b", lw=1.0, ls="--")
    ax.set_xlabel("Monthly Active User Donor Conversion Rate (%) [Hypothesized Range]")
    ax.set_ylabel("Net Funds Available for Animal Welfare (MYR / month)")
    ax.set_title("Sensitivity Analysis: Net Welfare Impact per 1,000 MAUs", fontweight="bold")
    ax.legend(fontsize=8.5)
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(FIN_DIR / "SENSITIVITY_ANALYSIS.png", dpi=150)
    fig.savefig(MEDIA_DIR / "operating_cost_comparison.png", dpi=150)
    plt.close(fig)

    # Break-even chart comparing dynamically computed Infra-only vs Full-Op break-even transactions
    row_map = {r["Scenario"]: r for r in df.to_dict(orient="records")}
    llm_base_net_per_tx = 35.0 * (1.0 - 0.006) - 1.00
    llm_be_inf = round((63.0 * FX_MYR_PER_USD) / llm_base_net_per_tx, 1)
    llm_be_full = round(((63.0 + 35.0 + 15.0) * FX_MYR_PER_USD) / llm_base_net_per_tx, 1)
    labels = [
        "Conservative\n($0 infra)",
        "Base\n($5.50 infra)",
        "Zero-Free-Tier\n($31 infra)",
        "Optimistic\n($36.50 infra)",
        "Hosted LLM\nRef ($63 infra)",
    ]
    be_inf = [
        row_map["Conservative"]["Breakeven_Tx_Infra"],
        row_map["Base"]["Breakeven_Tx_Infra"],
        row_map["Zero-Free-Tier Stress (All Paid Infra)"]["Breakeven_Tx_Infra"],
        row_map["Optimistic"]["Breakeven_Tx_Infra"],
        llm_be_inf,
    ]
    be_full = [
        row_map["Conservative"]["Breakeven_Tx_Full_Op"],
        row_map["Base"]["Breakeven_Tx_Full_Op"],
        row_map["Zero-Free-Tier Stress (All Paid Infra)"]["Breakeven_Tx_Full_Op"],
        row_map["Optimistic"]["Breakeven_Tx_Full_Op"],
        llm_be_full,
    ]
    x = np.arange(len(labels))
    w = 0.35
    fig, ax = plt.subplots(figsize=(8.4, 4.8))
    b1 = ax.bar(x - w/2, be_inf, w, label="Break-Even Donors (Infra Only)", color="#2a7b76")
    b2 = ax.bar(x + w/2, be_full, w, label="Break-Even Donors (Infra + Moderation + Maint)", color="#184d37")
    for b in list(b1) + list(b2):
        ax.text(b.get_x() + b.get_width()/2, b.get_height() + 0.3, f"{b.get_height():.1f}", ha="center", fontsize=8.5, fontweight="bold")
    ax.set_xticks(x)
    ax.set_xticklabels(labels)
    ax.set_ylim(0, max(be_full) * 1.2)
    ax.set_ylabel("Paying Donors / Month Needed to Break Even (excl. Sponsor)")
    ax.set_title("Break-Even Threshold Analysis per 1,000 Monthly Active Users", fontweight="bold")
    ax.legend()
    ax.grid(alpha=0.25, axis="y")
    fig.tight_layout()
    fig.savefig(FIN_DIR / "BREAK_EVEN_ANALYSIS.png", dpi=150)
    plt.close(fig)


def main():
    df = compute_rows()
    df.to_csv(FIN_DIR / "COST_BENCHMARKS.csv", index=False)
    write_excel(df)
    make_charts(df)
    print(df[["Scenario", "Gross_Total_MYR", "Infra_Subtotal_USD", "Total_Op_Cost_USD", "Net_Welfare_MYR", "Breakeven_Tx_Full_Op"]].to_string(index=False))


if __name__ == "__main__":
    main()
