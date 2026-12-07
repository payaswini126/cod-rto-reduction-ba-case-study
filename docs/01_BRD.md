# Business Requirements Document (BRD)
**Project:** COD Return-to-Origin (RTO) Reduction Program for an Indian D2C brand
**Version:** 1.0 · **Author:** Payaswini N (Business Analyst) · **Date:** 07-Dec-2026 · **Status:** Draft for sign-off

> The brand ("ShopKart D2C") is a fictional mid-size Indian direct-to-consumer brand shipping ~1 lakh orders a month through 3 courier partners. Benchmarks come from public industry data (see README sources).

## 1. Executive summary
Cash-on-delivery (COD) is still the default payment choice outside Indian metros, but **one in four COD orders never reaches the customer**. Each such Return-to-Origin (RTO) costs the brand forward and reverse shipping, packaging, blocked inventory and damage, about **₹350 per RTO** on average (₹160-₹561 across sources). Today the brand ships every COD order without any risk check, relies on couriers to manage failed attempts (NDR), and cannot see why orders fail. This program puts in place a risk-based order screening, address validation, NDR and courier-SLA process that aims to **cut blended RTO from ~18% to ≤11% within two quarters**.

## 2. Background and problem statement
| | |
|---|---|
| **Problem** | High RTO on COD orders (29% in the sample, 22-38% industry range) erodes contribution margin and blocks working capital. |
| **Affects** | Finance (logistics leakage), Operations (warehouse re-inward), Marketing (wasted CAC), Customers (poor delivery experience). |
| **Impact** | ~2.1 lakh RTOs/year, roughly **₹7.5 crore/year** of logistics leakage at ₹350/RTO, plus GMV not realised. |
| **Root causes** | (1) No pre-ship intent/risk check on COD; (2) unstructured addresses and wrong PIN codes; (3) slow first delivery attempt; (4) weak NDR follow-up; (5) no closed loop on repeat-RTO customers. |

## 3. Objectives (SMART)
| ID | Objective | Target | By |
|---|---|---|---|
| OBJ-1 | Reduce blended RTO rate | 17.8% → ≤ 11% | End of Q2 after go-live |
| OBJ-2 | Reduce COD RTO rate | 29% → ≤ 20% | End of Q2 |
| OBJ-3 | Raise prepaid share of orders | +8 pp | End of Q2 |
| OBJ-4 | First delivery attempt within 2 days | ≥ 85% of shipments | End of Q1 |
| OBJ-5 | Cut annual RTO logistics cost | ≥ ₹2.5 crore saved | 12 months |

## 4. Scope
**In scope:** checkout risk scoring, COD confirmation (WhatsApp/IVR), prepaid nudges, address validation (PIN-locality check, map pin, DIGIPIN capture), NDR self-serve rescheduling, courier first-attempt SLA tracking, RTO dashboard.
**Out of scope:** changes to courier contracts beyond SLA clauses, post-delivery customer returns (RVP), marketplace (Amazon/Flipkart) orders, fraud chargebacks on prepaid.

## 5. Stakeholders
See [02_stakeholder_analysis.md](02_stakeholder_analysis.md). Sponsor: Head of Operations. Decision owners: Ops, Finance, Product.

## 6. Business requirements
| ID | Requirement | Priority (MoSCoW) | Rationale / Evidence |
|---|---|---|---|
| BR-01 | The system shall assign every order an RTO risk score (Low/Medium/High) at checkout using payment mode, customer RTO history, address quality, phone validity and city tier. | Must | Top 20% riskiest orders hold ~51% of RTOs |
| BR-02 | High-risk COD orders shall be confirmed by the customer (WhatsApp/IVR) before they are packed; unconfirmed orders auto-cancel after 24 h. | Must | Refusal + fake + cash-not-ready ≈ 46% of RTOs |
| BR-03 | Medium/high-risk COD customers shall be offered a prepaid incentive or partial advance at checkout and on the confirmation message. | Must | Prepaid RTO ~2% vs COD ~29% |
| BR-04 | Addresses shall be validated at checkout (mandatory house/street/landmark fields, PIN-locality match, optional map pin / DIGIPIN). | Must | Poor addresses: 53% COD RTO vs 17% for structured |
| BR-05 | Couriers shall make the first delivery attempt within 2 days of dispatch for ≥ 85% of shipments; breaches are tracked and reported weekly per courier. | Should | COD RTO 25% at 1-2 days vs 51% at 5+ days |
| BR-06 | On a failed attempt (NDR), the customer shall receive a self-serve link to reschedule, update address/phone or switch to prepaid within 1 hour, and the courier shall re-attempt within 24 h. | Must | Not available + phone unreachable ≈ 35% of RTOs |
| BR-07 | Customers with ≥ 2 RTOs in 90 days shall be restricted to prepaid until they complete a prepaid order. | Should | Prior-RTO customers return 36.5% of COD orders |
| BR-08 | Operations and Finance shall have a daily RTO dashboard by payment mode, city tier, courier, NDR reason and risk band. | Must | No visibility today (Gap G-06) |
| BR-09 | Risk thresholds, incentives and SLA values shall be configurable by Ops without code changes. | Should | Festive season needs different thresholds |
| BR-10 | Customer data used for scoring and messaging shall comply with the DPDP Act, 2023 (consent, purpose limitation). | Must | Regulatory |

## 7. Functional requirements (summary)
| ID | Linked BR | Requirement |
|---|---|---|
| FR-01 | BR-01 | Score API returns score + band + top reasons in < 300 ms at checkout. |
| FR-02 | BR-02 | Order status `PENDING_CONFIRMATION`; WMS must not release these orders for picking. |
| FR-03 | BR-02 | Confirmation via WhatsApp template with Confirm / Cancel / Pay now buttons; IVR fallback after 4 h. |
| FR-04 | BR-03 | Checkout shows a dynamic prepaid incentive (₹ off or free shipping) to Medium/High bands only. |
| FR-05 | BR-04 | PIN-locality validation against the India Post PIN directory; map-pin / DIGIPIN capture stored with the address. |
| FR-06 | BR-06 | Courier NDR webhook ingested within 15 min; customer notified within 1 h with a self-serve link. |
| FR-07 | BR-05 | SLA report: % first attempt ≤ 2 days by courier, city tier and week. |
| FR-08 | BR-07 | COD eligibility flag at customer level, rechecked nightly. |
| FR-09 | BR-08 | Dashboard refreshed daily by 8 AM IST with KPIs defined in [06_kpi_definitions.md](06_kpi_definitions.md). |

## 8. Non-functional requirements
| ID | Requirement |
|---|---|
| NFR-01 | Checkout latency increase ≤ 300 ms at p95. |
| NFR-02 | Messaging delivery ≥ 98%; WhatsApp opt-in captured at checkout. |
| NFR-03 | Dashboard data freshness ≤ 24 h; 99.5% monthly uptime. |
| NFR-04 | Personal data encrypted at rest; access role-based; audit log of COD eligibility changes. |

## 9. Assumptions, constraints, dependencies
- Couriers expose NDR events through API/webhooks (dependency on aggregator, e.g. Shiprocket/ClickPost-type platform).
- WhatsApp Business API account and approved templates are available.
- Average loaded cost per RTO is ₹350 (sensitivity ₹160-₹561).
- DIGIPIN adoption by customers is voluntary and low at first; it is optional, never mandatory.

## 10. Risks
| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| Confirmation step cancels genuine orders | Medium | Medium | Only High band; 24 h window; Pay-now option; monitor false-cancel rate |
| Prepaid incentives cost more than they save | Low | Medium | A/B test; cap incentive at ₹25-₹40; target Medium/High only |
| Courier pushback on SLA | Medium | Medium | Shift allocation volume to best SLA performer |
| Customers see COD restriction as unfair | Low | Low | Clear message, auto-restore after one prepaid order |

## 11. Success criteria and sign-off
The program is successful when OBJ-1 to OBJ-5 are met for two consecutive months. Sign-off: Head of Operations, Finance Controller, Head of Product, CX Lead.
