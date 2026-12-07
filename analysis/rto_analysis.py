"""
COD RTO analysis: quantifies the AS-IS problem and models the TO-BE business case.

Steps
  1. Load data/orders_synthetic.csv into SQLite and run every KPI query in sql/rto_kpis.sql
  2. Save KPI tables to outputs/*.csv and charts to charts/*.png
  3. Build a transparent, rule-based RTO risk score (BR-01) and check its lift on a later time window
  4. Simulate the TO-BE interventions (assumptions are explicit and editable below)
  5. Write outputs/findings.md

Usage: python analysis/rto_analysis.py
"""
import re
import sqlite3
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA, SQL, CHARTS, OUT = ROOT / "data/orders_synthetic.csv", ROOT / "sql/rto_kpis.sql", ROOT / "charts", ROOT / "outputs"
CHARTS.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)

# ---------------- Business assumptions (edit here) ----------------
COST_PER_RTO = {"conservative": 160, "base": 350, "high": 561}  # INR; RetailTribe / ClickPost / Razorpay
ANNUAL_ORDERS = 1_200_000            # mid-size D2C brand scale (~1 lakh orders/month)
TOBE = {                              # effect-size assumptions for the TO-BE simulation
    "confirm_prevent_share": 0.55,    # share of refusal/fake/cash-not-ready RTOs on HIGH-risk COD stopped by pre-ship confirmation
    "confirm_false_cancel": 0.06,     # share of good HIGH-risk COD orders lost because customer didn't confirm
    "prepaid_nudge_conversion": 0.15, # share of MEDIUM/HIGH-risk COD orders converting to prepaid with an incentive
    "prepaid_incentive_inr": 25,      # cost of the incentive per converted order
    "address_fix_share": 0.45,        # share of address-related RTOs fixed by PIN-locality check + map pin / DIGIPIN capture
    "ndr_recovery_share": 0.30,       # share of not-available/phone-unreachable RTOs recovered by self-serve reschedule
    "sla_cap_days": 2,                # first-attempt SLA for couriers
}
SEED = 7
COLORS = {"COD": "#d1495b", "Prepaid": "#00798c", "accent": "#edae49", "grey": "#8d99ae", "dark": "#30343f"}
plt.rcParams.update({"figure.dpi": 130, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titleweight": "bold", "font.size": 10})


def run_sql(con):
    text = SQL.read_text()
    blocks = re.split(r"^-- name: (\w+)\s*$", text, flags=re.M)[1:]
    res = {}
    for name, q in zip(blocks[::2], blocks[1::2]):
        res[name] = pd.read_sql_query(q, con)
        res[name].to_csv(OUT / f"{name}.csv", index=False)
    return res


def save(fig, name):
    fig.tight_layout(); fig.savefig(CHARTS / name, bbox_inches="tight"); plt.close(fig)


def risk_score(df):
    """BR-01: transparent points-based RTO risk score computed at checkout."""
    s = np.zeros(len(df))
    s += np.where(df.payment_mode == "COD", 30, 0)
    s += np.where(df.customer_prior_rto >= 1, 20, 0)
    s += np.where(~df.phone_valid, 20, 0)
    s += np.where(df.address_quality_score < 50, 15, np.where(df.address_quality_score < 65, 7, 0))
    s += np.where(df.pincode_locality_mismatch, 10, 0)
    s += df.city_tier.map({"Metro": 0, "Tier 1": 3, "Tier 2": 6, "Tier 3": 10}).values
    s += np.where(df.customer_prior_orders == 0, 5, 0)
    s += np.where((df.payment_mode == "COD") & (df.order_value_inr > 2000), 5, 0)
    return s


def band(score):
    return np.where(score >= 55, "High", np.where(score >= 40, "Medium", "Low"))


def main():
    df = pd.read_csv(DATA, parse_dates=["order_date"])
    df["is_rto"] = (df.final_status == "RTO").astype(int)
    con = sqlite3.connect(":memory:")
    df.assign(order_date=df.order_date.dt.strftime("%Y-%m-%d")).to_sql("orders", con, index=False)
    r = run_sql(con)
    k = r["kpi_overall"].iloc[0]

    # ---------- Charts ----------
    # 1. Payment mode
    pm = df.groupby("payment_mode").is_rto.mean() * 100
    fig, ax = plt.subplots(figsize=(5.5, 4))
    bars = ax.bar(pm.index, pm.values, color=[COLORS[i] for i in pm.index])
    ax.bar_label(bars, fmt="%.1f%%"); ax.set_ylabel("RTO rate (%)")
    ax.set_title(f"COD orders return {pm['COD']/pm['Prepaid']:.0f}x more often than prepaid")
    save(fig, "01_rto_by_payment_mode.png")

    # 2. Tier x payment
    tp = r["rto_by_tier_payment"].pivot(index="city_tier", columns="payment_mode", values="rto_pct").loc[["Metro", "Tier 1", "Tier 2", "Tier 3"]]
    fig, ax = plt.subplots(figsize=(7, 4)); x = np.arange(len(tp)); w = 0.38
    for i, c in enumerate(["COD", "Prepaid"]):
        b = ax.bar(x + (i - 0.5) * w, tp[c], w, label=c, color=COLORS[c]); ax.bar_label(b, fmt="%.1f", fontsize=8)
    ax.set_xticks(x, tp.index); ax.set_ylabel("RTO rate (%)"); ax.legend(frameon=False)
    ax.set_title("COD RTO climbs steeply from Metro to Tier 3 cities")
    save(fig, "02_rto_by_city_tier.png")

    # 3. Monthly trend
    mt = r["monthly_trend"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.plot(mt.month, mt.cod_rto_pct, marker="o", color=COLORS["COD"], label="COD RTO %")
    ax.plot(mt.month, mt.blended_rto_pct, marker="o", color=COLORS["dark"], label="Blended RTO %")
    for m in ("2025-10", "2025-11"):
        ax.axvspan(list(mt.month).index(m) - 0.4, list(mt.month).index(m) + 0.4, color=COLORS["accent"], alpha=0.25)
    ax.text(list(mt.month).index("2025-10") - 0.3, mt.cod_rto_pct.max() + 1, "Festive peak", fontsize=9)
    ax.set_ylim(0, mt.cod_rto_pct.max() + 6); ax.set_ylabel("%"); ax.legend(frameon=False, loc="lower right")
    ax.set_title("RTO spikes in the festive season (Oct-Nov)"); plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    save(fig, "03_monthly_rto_trend.png")

    # 4. NDR reason pareto
    nr = r["ndr_reason_pareto"]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.barh(nr.ndr_reason[::-1], nr.share_pct[::-1], color=COLORS["COD"])
    for y, v in enumerate(nr.share_pct[::-1]): ax.text(v + 0.5, y, f"{v:.1f}%", va="center", fontsize=9)
    ax.set_xlabel("Share of RTO orders (%)"); ax.set_title("Why orders come back: last failed-attempt (NDR) reason")
    save(fig, "04_ndr_reason_pareto.png")

    # 5. Address quality
    aq = r["rto_by_address_quality"]
    fig, ax = plt.subplots(figsize=(6.5, 4))
    b = ax.bar(aq.address_band.str[3:], aq.rto_pct, color=[COLORS["COD"], "#e07a5f", COLORS["accent"], COLORS["Prepaid"]])
    ax.bar_label(b, fmt="%.1f%%"); ax.set_ylabel("COD RTO rate (%)"); ax.set_xlabel("Address quality score")
    ax.set_title("Poorly structured addresses double COD RTO")
    save(fig, "05_rto_by_address_quality.png")

    # 6. First attempt delay
    fa = r["rto_by_first_attempt_delay"]
    fig, ax = plt.subplots(figsize=(6, 4))
    b = ax.bar(fa.first_attempt_bucket, fa.rto_pct, color=[COLORS["Prepaid"], COLORS["accent"], COLORS["COD"]])
    ax.bar_label(b, fmt="%.1f%%"); ax.set_ylabel("COD RTO rate (%)"); ax.set_xlabel("Days from order to first delivery attempt")
    ax.set_title("Every extra day before the first attempt raises RTO")
    save(fig, "06_rto_by_first_attempt_delay.png")

    # ---------- Risk score (BR-01) with out-of-time check ----------
    df["risk_score"] = risk_score(df); df["risk_band"] = band(df.risk_score)
    later = df[df.order_date >= "2026-01-01"]  # out-of-time check on the last quarter (Jan-Mar 2026)
    rb = later.groupby("risk_band").agg(orders=("is_rto", "size"), rto_pct=("is_rto", "mean")).reindex(["Low", "Medium", "High"])
    rb["rto_pct"] *= 100; rb["share_of_orders_pct"] = 100 * rb.orders / rb.orders.sum()
    rb["share_of_rto_pct"] = 100 * later.groupby("risk_band").is_rto.sum().reindex(rb.index) / later.is_rto.sum()
    rb.round(2).to_csv(OUT / "risk_band_performance.csv")
    srt = later.sort_values("risk_score", ascending=False)
    cap = srt.is_rto.cumsum() / srt.is_rto.sum(); pct = np.arange(1, len(srt) + 1) / len(srt)
    top20_capture = cap.iloc[int(0.2 * len(srt)) - 1] * 100

    fig, axes = plt.subplots(1, 2, figsize=(10, 4))
    b = axes[0].bar(rb.index, rb.rto_pct, color=[COLORS["Prepaid"], COLORS["accent"], COLORS["COD"]])
    axes[0].bar_label(b, fmt="%.1f%%"); axes[0].set_ylabel("RTO rate (%)"); axes[0].set_title("RTO rate by risk band (Jan-Mar 2026)")
    axes[1].plot(pct * 100, cap * 100, color=COLORS["COD"], label="Risk score")
    axes[1].plot([0, 100], [0, 100], ls="--", color=COLORS["grey"], label="Random")
    axes[1].axvline(20, color=COLORS["accent"], lw=1); axes[1].text(22, 15, f"Top 20% riskiest orders\ncapture {top20_capture:.0f}% of RTOs", fontsize=9)
    axes[1].set_xlabel("% of orders flagged (riskiest first)"); axes[1].set_ylabel("% of RTOs captured")
    axes[1].set_title("Capture curve of the rule-based score"); axes[1].legend(frameon=False, loc="lower right")
    save(fig, "07_risk_score_performance.png")

    # ---------- TO-BE simulation ----------
    rng = np.random.default_rng(SEED)
    n = len(df); base_rto = df.is_rto.sum()
    cod = df.payment_mode == "COD"; high = df.risk_band == "High"; med = df.risk_band == "Medium"
    rto = df.is_rto.astype(bool).values.copy()
    prevented = {}
    # a) Prepaid nudge on medium/high-risk COD
    conv = (cod & (high | med)).values & (rng.random(n) < TOBE["prepaid_nudge_conversion"])
    prepaid_rate = df.loc[~cod, "is_rto"].mean()
    keep = rng.random(n) < prepaid_rate
    before = rto.sum(); rto = np.where(conv, rto & keep, rto); prevented["Prepaid nudge (medium/high-risk COD)"] = before - rto.sum()
    # b) Pre-ship COD confirmation for high-risk COD (still COD after nudge)
    intent = df.ndr_reason.isin(["Customer refused / changed mind", "Fake / duplicate order", "COD amount not ready"]).values
    target = (cod & high).values & ~conv
    stop = target & rto & intent & (rng.random(n) < TOBE["confirm_prevent_share"])
    before = rto.sum(); rto = rto & ~stop; prevented["Pre-ship COD confirmation (high-risk)"] = before - rto.sum()
    false_cancel = (target & ~df.is_rto.astype(bool).values & (rng.random(n) < TOBE["confirm_false_cancel"])).sum()
    # c) Address validation
    addr = (df.ndr_reason == "Address incomplete / not found").values
    before = rto.sum(); rto = rto & ~(addr & (rng.random(n) < TOBE["address_fix_share"])); prevented["Address validation + map pin / DIGIPIN"] = before - rto.sum()
    # d) Courier first-attempt SLA: late orders get the RTO rate of on-time orders in same tier & payment mode
    late = (df.days_to_first_attempt > TOBE["sla_cap_days"]).values
    ontime_rate = df[~late].groupby(["city_tier", "payment_mode"]).is_rto.mean()
    late_rate = df[late].groupby(["city_tier", "payment_mode"]).is_rto.mean()
    ratio = (ontime_rate / late_rate).clip(upper=1)
    keep_p = df.set_index(["city_tier", "payment_mode"]).index.map(ratio).values.astype(float)
    before = rto.sum(); rto = np.where(late, rto & (rng.random(n) < keep_p), rto); prevented["Courier first-attempt SLA (<= 2 days)"] = before - rto.sum()
    # e) NDR self-serve reschedule
    ndr = df.ndr_reason.isin(["Customer not available", "Phone unreachable"]).values
    before = rto.sum(); rto = rto & ~(ndr & (rng.random(n) < TOBE["ndr_recovery_share"])); prevented["NDR self-serve reschedule (24h)"] = before - rto.sum()

    asis_rate = base_rto / n * 100; tobe_rate = rto.sum() / n * 100
    cod_tobe = rto[cod.values & ~conv].sum() / (cod.values & ~conv).sum() * 100
    scale = ANNUAL_ORDERS / n
    bridge = pd.DataFrame({"lever": list(prevented), "rto_prevented_sample": list(prevented.values())})
    bridge["rto_prevented_annual"] = (bridge.rto_prevented_sample * scale).round()
    bridge["savings_lakh_inr_base"] = (bridge.rto_prevented_annual * COST_PER_RTO["base"] / 1e5).round(1)
    bridge.to_csv(OUT / "tobe_savings_bridge.csv", index=False)
    annual_rto_asis = base_rto * scale; annual_prevented = bridge.rto_prevented_annual.sum()
    incentive_cost = conv.sum() * scale * TOBE["prepaid_incentive_inr"] / 1e5
    lost_gmv = df.order_value_inr.values[target & ~df.is_rto.astype(bool).values].mean() * false_cancel * scale / 1e5
    sens = {kname: round(annual_prevented * v / 1e5, 1) for kname, v in COST_PER_RTO.items()}

    # 8. Bridge chart
    fig, ax = plt.subplots(figsize=(9, 4.5))
    vals = [asis_rate] + [-v / n * 100 for v in prevented.values()] + [tobe_rate]
    labels = ["AS-IS"] + [l.split(" (")[0] for l in prevented] + ["TO-BE"]
    cum = asis_rate
    for i, (lab, v) in enumerate(zip(labels, vals)):
        if i == 0 or i == len(vals) - 1:
            ax.bar(i, v, color=COLORS["COD"] if i == 0 else COLORS["Prepaid"]); ax.text(i, v + 0.3, f"{v:.1f}%", ha="center")
        else:
            ax.bar(i, v, bottom=cum, color=COLORS["accent"]); ax.text(i, cum + v - 0.9, f"{v:.1f} pp", ha="center", fontsize=9); cum += v
    ax.set_xticks(range(len(labels)), [l.replace(" ", "\n", 2) for l in labels], fontsize=8)
    ax.set_ylim(0, asis_rate * 1.15); ax.set_ylabel("Blended RTO rate (%)"); ax.set_title("TO-BE bridge: blended RTO rate after each lever (simulated)")
    save(fig, "08_tobe_rto_bridge.png")

    # ---------- Findings ----------
    t = r["rto_by_tier_payment"].set_index(["city_tier", "payment_mode"]).rto_pct
    fa_d = fa.set_index("first_attempt_bucket").rto_pct; aq_d = aq.set_index("address_band").rto_pct
    rep = r["repeat_rto_customers"].set_index("customer_segment").rto_pct
    lines = [
        "# Key findings (auto-generated by analysis/rto_analysis.py)", "",
        "> Data is **synthetic**, calibrated to public Indian benchmarks (see README). Figures show the method and magnitudes, not a real brand's numbers.", "",
        "## AS-IS problem",
        f"- Sample: **{int(k.shipped_orders):,} shipped orders**, COD share **{k.cod_share_pct:.1f}%**.",
        f"- Blended RTO **{k.blended_rto_pct:.1f}%**; COD RTO **{k.cod_rto_pct:.1f}%** vs prepaid **{k.prepaid_rto_pct:.1f}%** "
        f"(**{k.cod_rto_pct / k.prepaid_rto_pct:.0f}x**). Industry range: 22-38% COD RTO.",
        f"- Tier 3 COD RTO **{t[('Tier 3','COD')]:.1f}%** vs Metro COD **{t[('Metro','COD')]:.1f}%**.",
        f"- Festive months peak at **{mt.cod_rto_pct.max():.1f}%** COD RTO (vs {mt.cod_rto_pct.median():.1f}% median month).",
        f"- Top NDR reasons: " + "; ".join(f"{a} {b:.0f}%" for a, b in zip(nr.ndr_reason[:3], nr.share_pct[:3])) + ".",
        f"- COD RTO with poor addresses (<40 score) **{aq_d.iloc[0]:.1f}%** vs structured (80+) **{aq_d.iloc[-1]:.1f}%**.",
        f"- First attempt in 1-2 days: **{fa_d['1-2 days']:.1f}%** COD RTO vs 5+ days: **{fa_d['5+ days']:.1f}%**.",
        f"- Customers with a prior RTO return **{rep['Repeat, has prior RTO']:.1f}%** of COD orders.",
        f"- At ~{ANNUAL_ORDERS/1e5:.0f} lakh orders/year this is ~**{annual_rto_asis:,.0f} RTOs/year**, "
        f"~**₹{annual_rto_asis*COST_PER_RTO['base']/1e7:.2f} crore** of pure logistics leakage at ₹{COST_PER_RTO['base']}/RTO.", "",
        "## Risk score (BR-01), checked on Jan-Mar 2026",
        f"- High band: **{rb.loc['High','rto_pct']:.1f}%** RTO on {rb.loc['High','share_of_orders_pct']:.0f}% of orders; Low band: **{rb.loc['Low','rto_pct']:.1f}%**.",
        f"- Flagging the riskiest 20% of orders captures **{top20_capture:.0f}%** of all RTOs.", "",
        "## TO-BE business case (simulated)",
        f"- Blended RTO **{asis_rate:.1f}% -> {tobe_rate:.1f}%** ({(asis_rate-tobe_rate)/asis_rate:.0%} relative reduction); COD RTO on remaining COD orders ≈ **{cod_tobe:.1f}%**.",
        f"- ~**{annual_prevented:,.0f} RTOs avoided/year** -> savings **₹{sens['base']} lakh** (base), range ₹{sens['conservative']}-{sens['high']} lakh.",
        f"- Costs to net off: prepaid incentives ≈ ₹{incentive_cost:.1f} lakh/yr; GMV at risk from unconfirmed good orders ≈ ₹{lost_gmv:.1f} lakh/yr (margin impact is a fraction of this).", "",
        "| Lever | RTOs avoided / year | Savings (₹ lakh, base) |", "|---|---:|---:|",
        *[f"| {a} | {int(b):,} | {c} |" for a, b, c in zip(bridge.lever, bridge.rto_prevented_annual, bridge.savings_lakh_inr_base)], "",
        "### Simulation assumptions", *[f"- `{a}` = {b}" for a, b in TOBE.items()],
        f"- Cost per RTO (INR): {COST_PER_RTO}; annual orders: {ANNUAL_ORDERS:,}",
    ]
    (OUT / "findings.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
