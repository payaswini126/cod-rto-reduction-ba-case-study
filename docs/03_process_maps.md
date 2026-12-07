# AS-IS and TO-BE Process Maps

## AS-IS: COD order to delivery / RTO
Every COD order is shipped as placed. Nobody checks intent, address quality or the customer's RTO history. Failed attempts are handled by the courier, and the brand only learns about the RTO when the parcel arrives back at the warehouse 7-15 days later.

```mermaid
flowchart TD
    A([Customer places COD order]) --> B[OMS creates order<br/>no risk check]
    B --> C[Warehouse picks & packs]
    C --> D[Courier pickup & line-haul]
    D --> E{First delivery attempt<br/>often 3-5 days in Tier 2/3}
    E -->|Delivered & cash collected| F([Delivered])
    E -->|Failed: not available / refused /<br/>address not found / phone off| G[Courier marks NDR]
    G --> H{Courier re-attempts?<br/>no customer contact by brand}
    H -->|Up to 2 more attempts| E
    H -->|Attempts exhausted| I[Marked RTO]
    I --> J[Reverse line-haul 7-15 days]
    J --> K[Warehouse re-inward & QC]
    K --> L[(Stock blocked / damaged<br/>~₹350 lost per RTO)]

    classDef pain fill:#f8d7da,stroke:#d1495b,color:#000;
    class B,E,H,L pain
```

**Pain points (red):** no screening at order creation · slow first attempt · NDR left to the courier · cost found only after the fact.

## TO-BE: risk-based COD order journey
```mermaid
flowchart TD
    A([Customer at checkout]) --> V[Address validation<br/>PIN-locality check, landmark,<br/>map pin / DIGIPIN]
    V --> S[Risk score API<br/>Low / Medium / High]
    S -->|Medium / High + COD| N[Prepaid nudge<br/>₹ off or partial advance]
    N -->|Switches to prepaid| P([Prepaid order])
    N -->|Stays COD| R{Risk band}
    S -->|Low or prepaid| P2[Order released to WMS]
    R -->|Medium| P2
    R -->|High| W[PENDING_CONFIRMATION<br/>WhatsApp, IVR after 4h]
    W -->|Confirmed / Paid| P2
    W -->|Cancelled or no reply 24h| X([Auto-cancel<br/>no shipping cost])
    P --> P2
    P2 --> C[Pick, pack, allocate to courier<br/>with best SLA for that PIN]
    C --> E{First attempt within 2 days<br/>SLA tracked}
    E -->|Delivered| F([Delivered])
    E -->|Failed attempt| G[NDR webhook in 15 min]
    G --> H[Customer self-serve link within 1h:<br/>reschedule / fix address / pay now]
    H -->|Action taken| E2[Re-attempt within 24h] --> E
    H -->|No action after 2 attempts| I[RTO + customer RTO count +1]
    I --> Q{2+ RTOs in 90 days?}
    Q -->|Yes| Z[COD disabled until one prepaid order]
    Q -->|No| D[(Daily RTO dashboard)]
    Z --> D

    classDef new fill:#d4edda,stroke:#00798c,color:#000;
    class V,S,N,W,G,H,Z,D new
```

**New steps (green):** address validation, risk scoring, prepaid nudge, pre-ship confirmation, NDR self-serve, COD eligibility rule, dashboard.

## Swimlane view of the TO-BE NDR flow
```mermaid
sequenceDiagram
    autonumber
    participant DE as Delivery executive
    participant CP as Courier platform
    participant OMS as Brand OMS
    participant CU as Customer
    DE->>CP: Attempt failed (reason code)
    CP-->>OMS: NDR webhook (≤15 min)
    OMS->>CU: WhatsApp: "We missed you. Reschedule / update address / pay now"
    CU->>OMS: Picks new slot + map pin
    OMS->>CP: Re-attempt instruction + updated geo-location
    CP->>DE: Re-attempt within 24h
    DE-->>CP: Delivered
    CP-->>OMS: Delivered event, KPI updated
```
