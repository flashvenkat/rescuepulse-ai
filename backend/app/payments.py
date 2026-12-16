import secrets
from typing import Dict

# Documented Malaysian & Global Gateway Fee Models (for transparent simulation ONLY)
RAIL_RATES = {
    "toyyibpay_fpx_sim": {"label": "ToyyibPay FPX (Simulated RM1.00 flat)", "pct": 0.0, "flat_myr": 1.00},
    "billplz_fpx_sim": {"label": "Billplz Basic FPX (Simulated RM1.25 flat)", "pct": 0.0, "flat_myr": 1.25},
    "stripe_card_sim": {"label": "Stripe Malaysia Card (Simulated 3% + RM1.00)", "pct": 0.03, "flat_myr": 1.00},
}


def simulate_checkout(
    amount_myr: float,
    payment_rail: str,
    simulate_outcome: str = "success",
) -> Dict:
    """
    Provider-independent payment simulation adapter.
    NEVER communicates with live payment endpoints or moves real money.
    """
    rail = RAIL_RATES.get(payment_rail)
    if not rail:
        raise ValueError(f"Unsupported simulated payment rail: {payment_rail}")

    fee = round(amount_myr * rail["pct"] + rail["flat_myr"], 2)
    net_alloc = round(max(0.0, amount_myr - fee), 2)
    receipt_code = f"RP-SIM-{secrets.token_hex(4).upper()}"

    if simulate_outcome == "failed":
        return {
            "status": "simulated_failed",
            "is_simulated": True,
            "rail_label": rail["label"],
            "gross_myr": round(amount_myr, 2),
            "gateway_fee_myr": 0.0,
            "net_allocation_myr": 0.0,
            "receipt_code": receipt_code,
            "message": "Simulated gateway decline triggered for QA testing. No real funds attempted.",
        }

    return {
        "status": "simulated_succeeded",
        "is_simulated": True,
        "rail_label": rail["label"],
        "gross_myr": round(amount_myr, 2),
        "gateway_fee_myr": fee,
        "net_allocation_myr": net_alloc,
        "receipt_code": receipt_code,
        "message": "Simulated contribution recorded cleanly in local demonstration ledger (NO REAL PAYMENT PROCESSED).",
    }
