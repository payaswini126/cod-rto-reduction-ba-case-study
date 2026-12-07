"""
Build the Requirements Traceability Matrix (RTM) as Excel (formatted) and CSV.
Traces: Objective -> Business Req -> Functional Req -> Gap -> User Story -> Process step -> KPI -> Test case.

Usage: python deliverables/build_rtm.py
"""
from pathlib import Path

import pandas as pd
from openpyxl import load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

OUT = Path(__file__).resolve().parent
COLS = ["Req ID", "Requirement", "Type", "MoSCoW", "Objective", "Source / Stakeholder", "Gap ID",
        "Functional Req", "User Story", "TO-BE process step", "KPI", "Test case ID", "Test / acceptance summary", "Status"]
ROWS = [
    ["BR-01", "Risk score (Low/Medium/High) for every order at checkout", "Business", "Must", "OBJ-1, OBJ-2", "Head of Ops; data analysis",
     "G-01", "FR-01", "US-01", "Risk score API", "Risk-score capture @20%", "TC-01", "Score + band + reasons stored; p95 <= 300 ms; fail-safe to Medium", "Approved"],
    ["BR-02", "Pre-ship WhatsApp/IVR confirmation for high-risk COD; auto-cancel after 24 h", "Business", "Must", "OBJ-1, OBJ-2, OBJ-5", "Head of Ops; Finance",
     "G-02", "FR-02, FR-03", "US-02, US-03", "PENDING_CONFIRMATION", "Confirmation rate; False-cancel rate", "TC-02", "High-band COD hidden from WMS until confirmed; IVR at 4 h; cancel at 24 h", "Approved"],
    ["BR-03", "Targeted prepaid incentive for medium/high-risk COD buyers", "Business", "Must", "OBJ-3", "Growth; Finance",
     "G-03", "FR-04", "US-04", "Prepaid nudge", "Prepaid share", "TC-03", "Incentive shown only to Medium/High; conversion logged for A/B", "Approved"],
    ["BR-04", "Address validation: structured fields, PIN-locality match, map pin / DIGIPIN", "Business", "Must", "OBJ-1, OBJ-2", "Delivery execs; CX",
     "G-04", "FR-05", "US-05, US-06", "Address validation", "COD RTO rate (address reason)", "TC-04", "Wrong PIN flagged inline; score<50 prompts map pin; geo passed to manifest", "Approved"],
    ["BR-05", "Courier first attempt within 2 days for >=85% shipments; weekly scorecard", "Business", "Should", "OBJ-4", "Logistics lead; Couriers",
     "G-05", "FR-07", "US-08", "First attempt SLA", "First attempt <= 2 days", "TC-05", "Scorecard by courier x tier x week every Monday 8 AM IST", "In review"],
    ["BR-06", "NDR self-serve link within 1 h; re-attempt within 24 h", "Business", "Must", "OBJ-1", "CX lead; Couriers",
     "G-06", "FR-06", "US-07", "NDR webhook + self-serve", "NDR -> delivered recovery", "TC-06", "Message <= 1 h after NDR; reschedule reaches courier <= 15 min", "Approved"],
    ["BR-07", "Prepaid-only after 2 RTOs in 90 days, restored after one prepaid order", "Business", "Should", "OBJ-2, OBJ-5", "Finance",
     "G-07", "FR-08", "US-09", "COD eligibility rule", "COD RTO rate", "TC-07", "COD hidden with message; restored next day after prepaid order", "In review"],
    ["BR-08", "Daily RTO dashboard by payment, tier, courier, reason, risk band", "Business", "Must", "OBJ-1..OBJ-5", "Head of Ops; Finance",
     "G-08", "FR-09", "US-10", "Daily RTO dashboard", "All KPIs", "TC-08", "Refreshed by 8 AM IST; numbers reconcile with KPI SQL", "Approved"],
    ["BR-09", "Ops-configurable thresholds, incentives, timeouts and SLA days", "Business", "Should", "OBJ-1", "Ops manager",
     "G-09", "-", "US-11", "Admin configuration", "-", "TC-09", "Edits apply without deploy; audit log with user + time", "In review"],
    ["BR-10", "DPDP Act 2023 compliance for scoring and messaging", "Business", "Must", "-", "Legal / Compliance",
     "G-10", "-", "US-03, US-07", "Consent at checkout", "-", "TC-10", "Consent captured and stored; purpose limited; opt-out honoured", "Approved"],
    ["NFR-01", "Checkout latency increase <= 300 ms p95", "Non-functional", "Must", "-", "Product / Tech",
     "G-01", "FR-01", "US-01", "Risk score API", "Checkout conversion (guardrail)", "TC-11", "Load test 200 rps, p95 <= 300 ms", "Approved"],
    ["NFR-02", "Messaging delivery >= 98%", "Non-functional", "Must", "-", "CX lead",
     "G-02, G-06", "FR-03, FR-06", "US-03, US-07", "WhatsApp / IVR", "Confirmation rate", "TC-12", "Delivery receipts >= 98% over 7 days", "Approved"],
    ["NFR-03", "Dashboard freshness <= 24 h, 99.5% uptime", "Non-functional", "Should", "-", "Head of Ops",
     "G-08", "FR-09", "US-10", "Daily RTO dashboard", "-", "TC-13", "Freshness monitor alerts if data > 24 h old", "In review"],
    ["NFR-04", "PII encrypted at rest, RBAC, audit log", "Non-functional", "Must", "-", "Legal / Compliance",
     "G-10", "FR-08", "US-09, US-11", "All", "-", "TC-14", "Security review passed; access logs retained 1 year", "Approved"],
]


def main():
    df = pd.DataFrame(ROWS, columns=COLS)
    df.to_csv(OUT / "requirements_traceability_matrix.csv", index=False)
    xlsx = OUT / "requirements_traceability_matrix.xlsx"
    df.to_excel(xlsx, index=False, sheet_name="RTM")
    wb = load_workbook(xlsx); ws = wb["RTM"]
    head = PatternFill("solid", fgColor="30343F")
    fills = {"Must": "F8D7DA", "Should": "FFF3CD", "Could": "D4EDDA"}
    widths = [9, 48, 14, 9, 14, 24, 10, 14, 13, 24, 26, 10, 50, 11]
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = head; c.alignment = Alignment(wrap_text=True, vertical="center")
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        row[3].fill = PatternFill("solid", fgColor=fills.get(row[3].value, "FFFFFF"))
    ws.freeze_panes = "B2"; ws.auto_filter.ref = ws.dimensions
    # Coverage summary sheet
    s = wb.create_sheet("Coverage")
    s.append(["Check", "Result"])
    s.append(["Requirements", len(df)])
    s.append(["Requirements with a user story", int((df["User Story"] != "-").sum())])
    s.append(["Requirements with a test case", int((df["Test case ID"] != "-").sum())])
    s.append(["Requirements with a KPI", int((df["KPI"] != "-").sum())])
    s.append(["Must-have requirements", int((df["MoSCoW"] == "Must").sum())])
    for c in s[1]:
        c.font = Font(bold=True, color="FFFFFF"); c.fill = head
    s.column_dimensions["A"].width = 36; s.column_dimensions["B"].width = 10
    wb.save(xlsx)
    print(f"RTM written: {len(df)} requirements -> {xlsx.name}, requirements_traceability_matrix.csv")


if __name__ == "__main__":
    main()
