"""
Generate a SYNTHETIC shipment-level dataset for a mid-size Indian D2C brand.

!! This data is synthetic. No real customer or brand data is used. !!

Why synthetic: no public, shipment-level Indian RTO dataset exists. The generator is
calibrated to published industry benchmarks so the analysis reflects real-world magnitudes:
  - COD RTO ~26% vs prepaid <2-5%   (Shipway ShipNotes FY25; ClickPost FY2026 network data)
  - Festive-season spike in RTO      (Unicommerce India D2C Report 2026: 39.2% peak in Nov 2025)
  - Higher RTO in Tier 2/3 cities    (ClickPost: blended 6.6% metro -> 12.0% Tier 3)
  - Slower first attempt -> more RTO (Shipway: 22% when attempted in 1-2 days, 27% when later)
  - 20-30% of written PIN codes wrong / unstructured addresses (arXiv:1801.06540)
See README "Sources" for links.

Usage: python data/generate_synthetic_orders.py [--rows 40000] [--seed 42]
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

CITIES = {
    # city: (tier, weight)
    "Mumbai": ("Metro", 9), "Delhi": ("Metro", 9), "Bengaluru": ("Metro", 8),
    "Hyderabad": ("Metro", 6), "Chennai": ("Metro", 5), "Kolkata": ("Metro", 4),
    "Pune": ("Tier 1", 4), "Ahmedabad": ("Tier 1", 4), "Jaipur": ("Tier 1", 3),
    "Lucknow": ("Tier 1", 3), "Indore": ("Tier 2", 2.5), "Nagpur": ("Tier 2", 2),
    "Coimbatore": ("Tier 2", 2), "Patna": ("Tier 2", 2.5), "Bhopal": ("Tier 2", 2),
    "Guwahati": ("Tier 2", 1.5), "Gorakhpur": ("Tier 3", 2.5), "Darbhanga": ("Tier 3", 2),
    "Bareilly": ("Tier 3", 2), "Muzaffarpur": ("Tier 3", 2), "Siliguri": ("Tier 3", 1.5),
    "Bikaner": ("Tier 3", 1.5),
}
CATEGORIES = {  # category: (weight, mean order value INR, logit adj)
    "Fashion & Apparel": (35, 899, 0.25),
    "Beauty & Personal Care": (22, 649, 0.0),
    "Electronics Accessories": (15, 1199, 0.15),
    "Home & Kitchen": (16, 1099, -0.1),
    "Health & Nutrition": (12, 1499, -0.2),
}
COURIERS = {"Courier A": (0.40, 0.0), "Courier B": (0.35, 0.12), "Courier C": (0.25, 0.25)}
TIER_ADJ = {"Metro": -0.3, "Tier 1": -0.1, "Tier 2": 0.1, "Tier 3": 0.3}
TIER_COD_SHARE = {"Metro": 0.45, "Tier 1": 0.58, "Tier 2": 0.70, "Tier 3": 0.80}
FESTIVE_MONTHS = {10, 11}  # Navratri/Diwali + sale events


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def generate(rows: int, seed: int) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    cities = list(CITIES)
    cw = np.array([CITIES[c][1] for c in cities]); cw = cw / cw.sum()
    city = rng.choice(cities, rows, p=cw)
    tier = np.array([CITIES[c][0] for c in city])

    # Order dates: FY 2025-26, with festive volume uplift
    days = pd.date_range("2025-04-01", "2026-03-31", freq="D")
    dw = np.where(days.month.isin(list(FESTIVE_MONTHS)), 1.8, 1.0); dw = dw / dw.sum()
    order_date = rng.choice(days, rows, p=dw)
    month = pd.DatetimeIndex(order_date).month
    festive = np.isin(month, list(FESTIVE_MONTHS))

    cats = list(CATEGORIES)
    catw = np.array([CATEGORIES[c][0] for c in cats], float); catw /= catw.sum()
    category = rng.choice(cats, rows, p=catw)
    mean_val = np.array([CATEGORIES[c][1] for c in category])
    order_value = np.round(rng.lognormal(np.log(mean_val), 0.45), 0)

    cod_share = np.array([TIER_COD_SHARE[t] for t in tier]) + np.where(festive, 0.05, 0)
    payment_mode = np.where(rng.random(rows) < cod_share, "COD", "Prepaid")

    # Customer history
    prior_orders = rng.poisson(1.2, rows)
    prior_rto = np.where(prior_orders > 0, rng.binomial(prior_orders, 0.18), 0)
    first_time = prior_orders == 0

    # Address quality: score 0-100 (structured fields, landmark, valid PIN-locality match)
    base_q = {"Metro": 72, "Tier 1": 66, "Tier 2": 58, "Tier 3": 50}
    addr_q = np.clip(rng.normal([base_q[t] for t in tier], 15), 5, 100).round()
    pincode_mismatch = rng.random(rows) < np.where(addr_q < 50, 0.35, 0.08)
    phone_valid = rng.random(rows) > 0.04

    couriers = list(COURIERS)
    courier = rng.choice(couriers, rows, p=[COURIERS[c][0] for c in couriers])
    lam = 1.6 + np.where(tier == "Tier 3", 1.0, np.where(tier == "Tier 2", 0.6, 0)) + np.where(festive, 0.8, 0)
    days_to_first_attempt = 1 + rng.poisson(lam - 1, rows)

    # AS-IS: COD orders are shipped without any confirmation step
    logit = (
        -4.4
        + np.where(payment_mode == "COD", 2.75, 0)
        + np.array([TIER_ADJ[t] for t in tier])
        + np.array([CATEGORIES[c][2] for c in category])
        + np.array([COURIERS[c][1] for c in courier])
        + np.where(festive, 0.55, 0)
        + 0.022 * (60 - addr_q)
        + np.where(pincode_mismatch, 0.6, 0)
        + np.where(~phone_valid, 1.2, 0)
        + 0.16 * np.clip(days_to_first_attempt - 2, 0, 6)
        + np.where(first_time, 0.3, 0)
        + 0.55 * np.minimum(prior_rto, 3)
        + np.where((payment_mode == "COD") & (order_value > 2000), 0.3, 0)
    )
    p_rto = sigmoid(logit)
    is_rto = rng.random(rows) < p_rto

    # Delivery attempts & NDR reason
    attempts = np.where(is_rto, rng.choice([1, 2, 3], rows, p=[0.25, 0.35, 0.40]),
                        np.where(rng.random(rows) < 0.85, 1, 2))
    reasons = np.array(["Customer not available", "Customer refused / changed mind",
                        "Address incomplete / not found", "Phone unreachable",
                        "COD amount not ready", "Fake / duplicate order"])
    rp = np.tile([0.24, 0.30, 0.16, 0.10, 0.12, 0.08], (rows, 1)).astype(float)
    rp[addr_q < 50] += [0, -0.05, 0.12, 0, 0, -0.07]
    rp[~phone_valid] += [0, -0.10, 0, 0.20, -0.05, -0.05]
    rp = np.clip(rp, 0.001, None); rp /= rp.sum(axis=1, keepdims=True)
    cum = rp.cumsum(axis=1); u = rng.random(rows)[:, None]
    ndr_reason = reasons[(u > cum).sum(axis=1)]
    had_ndr = is_rto | (attempts > 1)
    ndr_reason = np.where(had_ndr, ndr_reason, "")

    df = pd.DataFrame({
        "order_id": [f"ORD{1000000 + i}" for i in range(rows)],
        "order_date": pd.to_datetime(order_date).date,
        "city": city, "city_tier": tier, "category": category,
        "order_value_inr": order_value, "payment_mode": payment_mode,
        "customer_prior_orders": prior_orders, "customer_prior_rto": prior_rto,
        "address_quality_score": addr_q.astype(int),
        "pincode_locality_mismatch": pincode_mismatch,
        "phone_valid": phone_valid, "courier": courier,
        "days_to_first_attempt": days_to_first_attempt,
        "delivery_attempts": attempts, "ndr_reason": ndr_reason,
        "final_status": np.where(is_rto, "RTO", "Delivered"),
    })
    return df.sort_values("order_date").reset_index(drop=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--rows", type=int, default=40000)
    ap.add_argument("--seed", type=int, default=42)
    a = ap.parse_args()
    out = Path(__file__).parent / "orders_synthetic.csv"
    df = generate(a.rows, a.seed)
    df.to_csv(out, index=False)
    cod = df[df.payment_mode == "COD"]; pre = df[df.payment_mode == "Prepaid"]
    print(f"Wrote {len(df):,} synthetic orders -> {out}")
    print(f"COD RTO {(cod.final_status=='RTO').mean():.1%} | Prepaid RTO {(pre.final_status=='RTO').mean():.1%} | "
          f"Blended {(df.final_status=='RTO').mean():.1%} | COD share {len(cod)/len(df):.1%}")
