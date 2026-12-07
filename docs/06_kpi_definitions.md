# KPI Definitions

| KPI | Definition / formula | Grain | Source | Baseline (sample) | Target | Owner |
|---|---|---|---|---|---|---|
| **Blended RTO rate** | RTO shipments ÷ shipped orders | Daily, by tier/courier | OMS + courier status | 17.8% | ≤ 11% | Head of Ops |
| **COD RTO rate** | COD RTO shipments ÷ COD shipped orders | Daily | OMS | 29.0% | ≤ 20% | Head of Ops |
| **Prepaid RTO rate** | Prepaid RTO ÷ prepaid shipped | Daily | OMS | 2.2% | ≤ 2.5% (guardrail) | Head of Ops |
| **COD : Prepaid RTO ratio** | COD RTO rate ÷ prepaid RTO rate | Monthly | Derived | 13x | 5-10x | Analytics |
| **Prepaid share** | Prepaid orders ÷ all orders | Daily | Checkout | 41.7% | +8 pp | Growth |
| **First-attempt delivery rate** | Delivered on 1st attempt ÷ shipped | Daily | Courier events | 69.8% | ≥ 80% | Logistics lead |
| **First attempt ≤ 2 days (SLA)** | Shipments with 1st attempt ≤ 2 days of order ÷ shipped | Weekly, by courier | Courier events | 71.6% | ≥ 85% | Logistics lead |
| **NDR rate** | Shipments with ≥ 1 failed attempt ÷ shipped | Daily | Courier NDR | 30.3% | -30% | Logistics lead |
| **NDR → delivered recovery** | NDR shipments finally delivered ÷ NDR shipments | Weekly | Courier NDR | 41.1% | ≥ 55% | CX lead |
| **Confirmation rate** | High-risk COD orders confirmed or paid ÷ high-risk COD orders | Daily | OMS | n/a (new) | ≥ 70% | Ops |
| **False-cancel rate** | Auto-cancelled orders from customers with 0 prior RTO who reorder within 7 days ÷ auto-cancelled | Weekly | OMS | n/a (new) | ≤ 10% | Product |
| **RTO cost leakage (₹)** | RTO count × loaded cost per RTO (forward + reverse + packaging + damage + capital) | Monthly | Finance | ~₹7.5 cr/yr | -₹2.5 cr/yr | Finance |
| **RTO-adjusted CAC** | Marketing spend ÷ delivered (not placed) first orders | Monthly | Marketing + OMS | not in dataset | -10% | Growth |
| **Risk-score capture @20%** | % of RTOs in the top 20% riskiest orders | Monthly | Score logs | 51% | ≥ 50% (model health) | Analytics |

## Notes
- **RTO** = shipment returned to the seller undelivered (not a customer return after delivery).
- Rates use *shipped* orders as denominator; auto-cancelled pre-ship orders are reported separately so the KPI isn't flattered.
- Loaded cost per RTO: ₹350 base, sensitivity ₹160 / ₹561 (see README sources).
- SQL for each baseline is in [`sql/rto_kpis.sql`](../sql/rto_kpis.sql).
