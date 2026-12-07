# 📦 Cutting COD Return-to-Origin (RTO) in Indian D2C E-commerce: a Business Analysis Case Study

![Role](https://img.shields.io/badge/Role-Business%20Analyst-1f6feb) ![Domain](https://img.shields.io/badge/Domain-Last--mile%20logistics%20%7C%20E--commerce-d1495b) ![Python](https://img.shields.io/badge/Python-pandas%20%7C%20matplotlib-3776AB) ![SQL](https://img.shields.io/badge/SQL-SQLite-003B57)

🌐 **Live demo:** [cod-rto-reduction-ba-case-study-ilvelo93x.vercel.app](https://cod-rto-reduction-ba-case-study-ilvelo93x.vercel.app) (production alias, if enabled: [cod-rto-reduction-ba-case-study.vercel.app](https://cod-rto-reduction-ba-case-study.vercel.app)). A static showcase of this case study, served from [`site/`](site/).

> **One in four cash-on-delivery orders in India is shipped, never delivered, and sent back to the seller.** This project takes a mid-size Indian D2C brand through a full BA engagement: research, BRD, stakeholders, AS-IS/TO-BE processes, user stories, gap analysis, KPIs, a data analysis that sizes the problem, and a traceability matrix. The result is a plan to bring blended RTO from **17.8% to ~10.5%** and save about **₹3 crore a year** (simulated).

---

## 1. The problem
**RTO (Return to Origin)** happens when a shipment can't be delivered (customer refuses, isn't home, address not found, phone off) and goes back to the seller. In India it is concentrated in **Cash-on-Delivery** orders:

| Public benchmark | Figure | Source |
|---|---|---|
| COD vs prepaid RTO, D2C brands FY25 | **~26% COD vs < 2% prepaid** | Shipway ShipNotes [2] |
| COD RTO, ClickPost D2C network FY2026 | **37.5% COD vs 5.3% prepaid** | ClickPost [1] |
| Meesho undelivered COD orders FY25 | **22.3% COD vs 2.7% prepaid** | Meesho prospectus via ClickPost [1] |
| Festive peak RTO (Nov 2025) | **39.2%**; brands that fixed operations got to **21%** by Mar 2026 | Unicommerce India D2C Report 2026 [3] |
| Loaded cost of one RTO | **~₹350** typical (₹285-₹490); **₹561** incl. blocked capital & damage | ClickPost [1], Razorpay [4] |
| Slow first attempt | **22%** RTO if attempted in 1-2 days, **27%** if later | Shipway [2] |
| Address quality | **20-30%** of written PIN codes are wrong; a PIN code covers **~170 km²** on average | arXiv [6], India Post DIGIPIN [7] |
| Last-mile share of delivery cost | **~30-35%** in India vs 10-12% in structured-address countries | arXiv [5] |

**Why it matters:** each RTO costs forward and reverse shipping, packaging, damage and weeks of blocked inventory, and earns no revenue. For a brand shipping ~1 lakh orders a month, that is **₹7+ crore a year** of pure leakage, plus wasted marketing spend and annoyed customers.

## 2. Approach (BA lifecycle)
```mermaid
flowchart LR
    A[Research &<br/>benchmarks] --> B[Stakeholder<br/>analysis]
    B --> C[AS-IS process<br/>& pain points]
    C --> D[Data analysis:<br/>size root causes]
    D --> E[Gap analysis]
    E --> F[TO-BE process<br/>& BRD]
    F --> G[User stories +<br/>acceptance criteria]
    G --> H[KPIs & RTM]
    H --> I[Business case<br/>simulation]
```

| Deliverable | File |
|---|---|
| Business Requirements Document (objectives, scope, BR/FR/NFR, risks) | [`docs/01_BRD.md`](docs/01_BRD.md) |
| Stakeholder register, power-interest grid, RACI, elicitation plan | [`docs/02_stakeholder_analysis.md`](docs/02_stakeholder_analysis.md) |
| AS-IS & TO-BE process maps (Mermaid), NDR swimlane | [`docs/03_process_maps.md`](docs/03_process_maps.md) |
| 11 user stories with Given/When/Then acceptance criteria | [`docs/04_user_stories.md`](docs/04_user_stories.md) |
| Gap analysis + capability heat map | [`docs/05_gap_analysis.md`](docs/05_gap_analysis.md) |
| KPI dictionary (formula, baseline, target, owner) | [`docs/06_kpi_definitions.md`](docs/06_kpi_definitions.md) |
| Requirements Traceability Matrix (Excel + CSV) | [`deliverables/requirements_traceability_matrix.xlsx`](deliverables/requirements_traceability_matrix.xlsx) |
| KPI SQL | [`sql/rto_kpis.sql`](sql/rto_kpis.sql) |
| Analysis & business case (auto-generated) | [`outputs/findings.md`](outputs/findings.md) |

## 3. Data
⚠️ **The dataset is synthetic.** No public shipment-level Indian RTO dataset exists, so [`data/generate_synthetic_orders.py`](data/generate_synthetic_orders.py) creates **40,000 orders (FY 2025-26)** across 22 cities in 4 tiers, 5 categories and 3 couriers. It is **calibrated to the public benchmarks above**: COD vs prepaid gap, tier gradient, festive spike, first-attempt delay effect and address quality. The method and the order of magnitude carry over to real data; the exact numbers do not describe any real brand.

Fields: order date, city & tier, category, order value, payment mode, customer prior orders / RTOs, address quality score, PIN-locality mismatch, phone validity, courier, days to first attempt, attempts, NDR reason, final status.

## 4. Key findings
| | |
|---|---|
| ![](charts/01_rto_by_payment_mode.png) | ![](charts/02_rto_by_city_tier.png) |
| ![](charts/03_monthly_rto_trend.png) | ![](charts/04_ndr_reason_pareto.png) |
| ![](charts/05_rto_by_address_quality.png) | ![](charts/06_rto_by_first_attempt_delay.png) |

1. **COD is the problem:** COD RTO **29.0%** vs prepaid **2.2%** (13x); COD is 58% of orders but ~95% of RTOs.
2. **Geography:** Tier 3 COD RTO **44%** vs Metro **20%**.
3. **Festive season** pushes COD RTO to **38%** (vs ~26% in a normal month), in line with Unicommerce's 39% peak.
4. **Intent drives ~46% of RTOs** (refused, cash not ready, fake orders). **~35%** come from customers not being available or reachable, and **~20%** from bad addresses.
5. **Address quality:** COD RTO **53%** for poor addresses vs **17%** for well-structured ones.
6. **Speed:** COD RTO **25%** when attempted within 2 days vs **51%** at 5+ days.
7. **Repeat offenders:** customers with a prior RTO return **36.5%** of COD orders.
8. **Size of the problem:** ~**2.1 lakh RTOs/year**, about **₹7.5 crore** of leakage at ₹350/RTO.

### Risk score & TO-BE business case
![](charts/07_risk_score_performance.png)

A simple, explainable **points-based risk score** (payment mode, RTO history, phone validity, address quality, PIN mismatch, tier, first-time buyer, high-value COD), checked on Jan-Mar 2026, splits orders into **Low 5% / Medium 23% / High 41% RTO**. **The riskiest 20% of orders hold 51% of RTOs.** That makes targeted action possible without adding friction for everyone.

![](charts/08_tobe_rto_bridge.png)

| Lever (TO-BE) | RTOs avoided / yr | Savings (₹ lakh) |
|---|---:|---:|
| Prepaid nudge for medium/high-risk COD | ~24,900 | ~87 |
| NDR self-serve reschedule within 1 h | ~17,500 | ~61 |
| Pre-ship WhatsApp/IVR confirmation (high-risk COD) | ~17,200 | ~60 |
| Address validation + map pin / DIGIPIN | ~16,100 | ~56 |
| Courier first-attempt SLA (≤ 2 days) | ~12,200 | ~43 |
| **Total** | **~87,900** | **~₹3.1 crore** (range ₹1.4-4.9 cr) |

**Impact:** blended RTO **17.8% → 10.5%** (-41%), COD RTO ~29% → ~19%. That is roughly ₹2.6 crore net after ~₹17 lakh of prepaid incentives and ~₹26 lakh of margin lost on genuine orders cancelled at confirmation (40% margin on ~₹64 lakh GMV). Every assumption sits at the top of [`analysis/rto_analysis.py`](analysis/rto_analysis.py) and can be changed.

## 5. Recommendations (prioritised)
1. **Quick wins (0-6 weeks):** NDR self-serve WhatsApp flow; PIN-locality validation and mandatory landmark at checkout; weekly courier SLA scorecard.
2. **Core (6-12 weeks):** risk score at checkout, pre-ship confirmation for the High band, targeted prepaid nudge (A/B tested).
3. **Next:** prepaid-only rule for serial-RTO customers, map pin / **DIGIPIN** capture shared with couriers, volume allocation by courier SLA per PIN code, Ops-configurable thresholds for festive peaks.

## 6. Tech stack
Python (pandas, NumPy, matplotlib), SQLite SQL (KPI layer), openpyxl (formatted RTM), Mermaid (process maps, power-interest grid), Markdown (BRD and BA artefacts).

## 7. How to run
```bash
git clone https://github.com/payaswini126/cod-rto-reduction-ba-case-study.git
cd cod-rto-reduction-ba-case-study
python -m venv .venv && source .venv/bin/activate   # optional
pip install -r requirements.txt
./run_all.sh        # or run the three python scripts in it one by one
```
This regenerates `data/orders_synthetic.csv`, runs every SQL query in `sql/rto_kpis.sql`, and writes `outputs/*.csv`, `outputs/findings.md`, `charts/*.png` and the RTM in `deliverables/`.

## 8. Repository structure
```
├── data/            generate_synthetic_orders.py, orders_synthetic.csv (synthetic)
├── sql/             rto_kpis.sql (KPI queries, run by the analysis script)
├── analysis/        rto_analysis.py (KPIs, charts, risk score, TO-BE simulation)
├── charts/          8 PNG charts
├── outputs/         KPI tables (CSV) + findings.md
├── docs/            BRD, stakeholders, process maps, user stories, gap analysis, KPIs
├── deliverables/    build_rtm.py + Requirements Traceability Matrix (.xlsx/.csv)
├── site/            static showcase website deployed on Vercel (HTML/CSS, no build step)
└── run_all.sh
```

## 9. Limitations
- Synthetic data: the effect sizes for the TO-BE levers are assumptions informed by industry reports, not measured results. In a real engagement each lever would be A/B tested.
- The risk score is rule-based, for explainability. With real data, a gradient-boosted model could be compared against it.
- Cost per RTO varies by brand, weight slab and courier contract, so the sensitivity range is shown.

## Sources
1. ClickPost: *Ecommerce RTO Statistics India 2026: Rates by Category & City*. https://www.clickpost.ai/blog/ecommerce-rto-statistics-india
2. Shipway *ShipNotes* (FY25), via MediaBrief: *26% RTO rate on CoD orders across India*. https://mediabrief.com/shipnotes-reveals-26-rto-rate-on-cod-orders-across-india/
3. Unicommerce: *India D2C Report 2026 (operations, RTO & growth data)*. https://unicommerce.com/india-d2c-report-2026-april/
4. Razorpay: *The True Cost of COD Returns for Indian D2C Brands*. https://razorpay.com/blog/business-banking/the-true-cost-of-cod-returns-for-indian-d2c-brands/
5. *Economic Impact of Discoverability of Localities and Addresses in India* (arXiv:1802.04625). https://arxiv.org/pdf/1802.04625
6. *What is the right Addressing scheme for India?* (arXiv:1801.06540). https://arxiv.org/html/1801.06540
7. India Post / Department of Posts: *DIGIPIN technical document*. https://www.indiapost.gov.in/documents/offerings/intiatives/DIGIPIN_Technical_document.pdf
8. RetailTribe: *Cash on delivery: the festive RTO cost sellers miss*. https://www.retailtribe.in/e-commerce/cash-on-delivery-58-percent-festive-rto-cost

---
**Author:** Payaswini N · Business Analyst · [GitHub](https://github.com/payaswini126)
