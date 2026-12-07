# Stakeholder Analysis

## Stakeholder register
| Stakeholder | Role in process | Interest / pain point | Influence | Interest | Strategy |
|---|---|---|---|---|---|
| Head of Operations (Sponsor) | Owns fulfilment & courier relations | RTO inflates logistics cost and warehouse rework | High | High | **Manage closely**: weekly steering |
| Finance Controller | Tracks contribution margin, COD remittance | ₹ leakage, cash stuck in COD and in-transit RTO stock | High | High | **Manage closely**: sign off business case |
| Head of Product / Tech | Owns checkout, OMS, integrations | Checkout conversion must not drop | High | Medium | **Keep satisfied**: co-own FR/NFR, A/B tests |
| Growth / Marketing | Acquisition, campaigns, festive sales | CAC wasted on orders that come back; fears conversion drop | Medium | High | **Keep informed**: share RTO-adjusted CAC |
| Warehouse Manager | Pick-pack, RTO re-inward, QC | Re-inward backlog and damaged returns | Medium | High | **Keep informed**: daily volume forecasts |
| CX / Customer Support Lead | Handles WISMO calls and NDR queries | High call volume on failed deliveries | Medium | High | **Keep informed**: involve in message design |
| Courier partners (A, B, C) | Last-mile delivery, NDR reporting | SLA penalties, extra re-attempts | Medium | Medium | **Keep satisfied**: shared SLA scorecard |
| Delivery executives (field) | Make delivery attempts | Can't find addresses; unreachable customers | Low | High | **Keep informed**: map pin/DIGIPIN in app |
| Customers (COD buyers, Tier 2/3) | Place & receive orders | Trust, convenience, cash on hand | Low (individually) | High | **Keep informed**: simple, fair messaging |
| Legal / Compliance | DPDP Act, consent for messaging | Lawful use of personal data | Medium | Low | **Monitor**: review data flows |

## Power-interest grid
```mermaid
quadrantChart
    title Stakeholder power vs interest
    x-axis Low interest --> High interest
    y-axis Low influence --> High influence
    quadrant-1 Manage closely
    quadrant-2 Keep satisfied
    quadrant-3 Monitor
    quadrant-4 Keep informed
    Head of Ops: [0.9, 0.92]
    Finance: [0.82, 0.85]
    Product and Tech: [0.55, 0.8]
    Couriers: [0.45, 0.6]
    Legal: [0.25, 0.55]
    Growth: [0.75, 0.5]
    Warehouse: [0.8, 0.4]
    CX Lead: [0.85, 0.35]
    Delivery execs: [0.7, 0.15]
    Customers: [0.92, 0.22]
```

## RACI (key decisions)
| Activity | Ops | Finance | Product/Tech | Growth | CX | Couriers |
|---|---|---|---|---|---|---|
| Approve risk thresholds | **A** | C | R | C | I | - |
| Build score + confirmation flow | C | I | **A/R** | C | C | - |
| Prepaid incentive budget | C | **A** | R | R | I | - |
| Courier SLA clauses | **A/R** | C | I | - | I | C |
| NDR self-serve journey | R | I | **A**/R | I | C | C |
| RTO dashboard | R | C | **A**/R | I | I | I |

R = Responsible, A = Accountable, C = Consulted, I = Informed

## Elicitation plan
| Technique | Stakeholders | Output |
|---|---|---|
| 1:1 interviews | Ops head, Finance, CX lead | Pain points, cost model, KPI priorities |
| Process walkthrough (gemba) | Warehouse, courier hub | AS-IS map, RTO re-inward steps |
| Data analysis | Order + NDR data (12 months) | Root causes quantified (see `outputs/findings.md`) |
| Workshop | Product, Growth, Ops | TO-BE design, MoSCoW priorities |
| Customer survey / call listening | 200 COD customers with NDR | Reasons for refusal / unavailability |
