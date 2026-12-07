# User Stories & Acceptance Criteria
Format: *As a <role>, I want <capability> so that <benefit>.* Acceptance criteria use Given/When/Then.

| ID | Epic | Story | BR | Priority |
|---|---|---|---|---|
| US-01 | Risk scoring | As an **Ops manager**, I want every order scored for RTO risk at checkout so that I can treat risky COD orders differently. | BR-01 | Must |
| US-02 | Confirmation | As an **Ops manager**, I want high-risk COD orders confirmed before packing so that we stop shipping orders the customer won't accept. | BR-02 | Must |
| US-03 | Confirmation | As a **customer**, I want to confirm, cancel or pay for my order in one tap on WhatsApp so that it's easy to keep my order. | BR-02 | Must |
| US-04 | Prepaid nudge | As a **Growth manager**, I want to show a prepaid incentive only to medium/high-risk COD buyers so that we lower RTO without giving discounts to everyone. | BR-03 | Must |
| US-05 | Address | As a **customer**, I want the checkout to flag a wrong PIN code and let me drop a map pin so that my parcel reaches the right door. | BR-04 | Must |
| US-06 | Address | As a **delivery executive**, I want the customer's map pin / DIGIPIN in my app so that I don't waste time searching for the address. | BR-04 | Should |
| US-07 | NDR | As a **customer**, I want a reschedule link right after a missed delivery so that I can get the parcel when I'm home. | BR-06 | Must |
| US-08 | Courier SLA | As a **Logistics lead**, I want a weekly first-attempt SLA scorecard per courier so that I can move volume to the best performer. | BR-05 | Should |
| US-09 | COD eligibility | As a **Finance controller**, I want serial-RTO customers limited to prepaid so that we stop losing money on the same customers. | BR-07 | Should |
| US-10 | Dashboard | As the **Head of Ops**, I want a daily RTO dashboard by tier, courier, reason and risk band so that I can act before the month closes. | BR-08 | Must |
| US-11 | Config | As an **Ops manager**, I want to change risk thresholds and incentives myself so that I can tighten rules during festive sales. | BR-09 | Should |

## Acceptance criteria

**US-01 Risk scoring**
- Given an order is submitted, when checkout completes, then a score 0-100, a band (Low < 40 ≤ Medium < 55 ≤ High) and the top 3 reason codes are stored on the order.
- Given the score service is down, when an order is placed, then the order defaults to Medium and an alert is raised (fail-safe, never blocks checkout).
- Score latency p95 ≤ 300 ms.

**US-02 / US-03 Pre-ship confirmation**
- Given a High-band COD order, when it is created, then its status is `PENDING_CONFIRMATION` and it is not visible in the WMS pick list.
- Given the customer taps *Confirm*, then the status becomes `CONFIRMED` within 1 minute and the order is released for picking.
- Given the customer taps *Pay now* and payment succeeds, then the order converts to prepaid and is released.
- Given no response within 4 h, then an IVR call is placed; given no response within 24 h, then the order auto-cancels and the customer gets a cancellation message.

**US-04 Prepaid nudge**
- Given a Medium/High-band customer selects COD, then the checkout shows "Pay online & save ₹X" (X configurable, default ₹25).
- Given a Low-band customer, then no incentive is shown.
- Conversion to prepaid is logged for A/B measurement.

**US-05 / US-06 Address validation**
- Given the entered PIN does not match the selected locality/city per the India Post PIN directory, then an inline error suggests the correct PIN.
- House/flat number, street and landmark are mandatory; addresses scoring < 50 prompt the customer to drop a map pin.
- Given the customer provides a map pin or DIGIPIN, then lat/long is passed to the courier manifest.

**US-07 NDR self-serve**
- Given the courier posts an NDR event, then the customer receives a WhatsApp/SMS within 1 hour with options: reschedule (next 3 days), update address/phone, pay now, cancel.
- Given the customer reschedules, then the courier receives the re-attempt instruction within 15 minutes and the re-attempt happens within 24 h of the chosen slot.

**US-08 Courier SLA scorecard**
- The scorecard shows % shipments with first attempt ≤ 2 days, NDR rate and RTO rate by courier × city tier × week, refreshed every Monday 8 AM IST.

**US-09 COD eligibility**
- Given a customer has ≥ 2 RTOs in the last 90 days, then COD is hidden at checkout with an explanation message.
- Given that customer completes one prepaid order, then COD is restored the next day.

**US-10 Dashboard**
- Daily refresh by 8 AM IST; KPIs match definitions in `06_kpi_definitions.md`; drill-down by payment mode, city tier, courier, NDR reason, risk band.

**US-11 Configuration**
- Ops can edit band thresholds, incentive amount, confirmation timeout and SLA days in an admin screen; every change is audit-logged with user and timestamp.
