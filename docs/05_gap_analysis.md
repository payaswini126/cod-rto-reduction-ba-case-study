# Gap Analysis

| Gap ID | Area | Current state (AS-IS) | Desired state (TO-BE) | Gap | Evidence (sample analysis) | Action / requirement | Priority |
|---|---|---|---|---|---|---|---|
| G-01 | Order screening | All COD orders ship unchecked | Every order risk-scored at checkout | No risk model or rules | Top 20% riskiest orders = ~51% of RTOs | BR-01, FR-01 | High |
| G-02 | Customer intent | No confirmation for COD | High-risk COD confirmed before packing | No confirmation workflow or order state | Refused + fake + cash-not-ready ≈ 46% of RTOs | BR-02, FR-02, FR-03 | High |
| G-03 | Payment mix | Same checkout for all; COD default in Tier 2/3 | Targeted prepaid incentive | No dynamic payment nudge | Prepaid RTO 2.2% vs COD 29.0% | BR-03, FR-04 | High |
| G-04 | Address data | Free-text address, PIN not validated | Structured fields + PIN check + map pin / DIGIPIN | No validation or geocode | COD RTO 53% (score < 40) vs 17% (80+) | BR-04, FR-05 | High |
| G-05 | Courier performance | SLA not in contracts; not measured | First attempt ≤ 2 days for 85% of shipments | No SLA, no scorecard | COD RTO 25% at 1-2 days vs 51% at 5+ days | BR-05, FR-07 | Medium |
| G-06 | NDR handling | Courier-only re-attempts, brand not involved | Customer self-serve within 1 h | No NDR integration or comms | Not available + unreachable ≈ 35% of RTOs | BR-06, FR-06 | High |
| G-07 | Repeat offenders | No memory of past RTOs | COD restricted after 2 RTOs / 90 days | No customer-level flag | Prior-RTO customers: 36.5% COD RTO | BR-07, FR-08 | Medium |
| G-08 | Visibility | Monthly Excel from courier invoices | Daily dashboard with drill-downs | No KPI layer | RTO cost found 2-4 weeks late | BR-08, FR-09 | High |
| G-09 | Agility | Rule changes need tech sprints | Ops-configurable thresholds | No admin config | Festive peak 38% COD RTO needs tighter rules | BR-09 | Medium |
| G-10 | Compliance | Messaging consent not captured | DPDP-compliant consent & purpose | No consent capture | Regulatory | BR-10, NFR-04 | High |

## Capability heat map
| Capability | People | Process | Technology | Data |
|---|---|---|---|---|
| Order risk screening | 🟡 | 🔴 | 🔴 | 🟡 |
| Address quality | 🟡 | 🔴 | 🔴 | 🔴 |
| NDR management | 🟡 | 🔴 | 🔴 | 🟡 |
| Courier SLA management | 🟢 | 🟡 | 🟡 | 🔴 |
| RTO reporting | 🟢 | 🟡 | 🔴 | 🟡 |

🔴 Missing · 🟡 Partial · 🟢 In place
