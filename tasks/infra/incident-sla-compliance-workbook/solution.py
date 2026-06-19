from openpyxl import Workbook
from openpyxl.worksheet.datavalidation import DataValidation
from datetime import datetime, timedelta


def create_workbook():
    wb = Workbook()

    # ── Sheet 1: SLA_Targets ──────────────────────────────────────────────────
    ws_sla = wb.active
    ws_sla.title = "SLA_Targets"

    ws_sla.append(["Severity", "Target_Hours"])
    sla_data = [
        ("P1", 4),
        ("P2", 8),
        ("P3", 24),
        ("P4", 72),
    ]
    for row in sla_data:
        ws_sla.append(list(row))

    # ── Sheet 2: Incidents ────────────────────────────────────────────────────
    ws_inc = wb.create_sheet(title="Incidents")

    headers = ["ID", "Severity", "Open_Time", "Close_Time",
               "Resolution_Hours", "SLA_Breach"]
    ws_inc.append(headers)

    # Base reference time
    base = datetime(2024, 1, 15, 8, 0, 0)

    # 8 incidents: mix of severities and breach outcomes
    # (id, severity, open_offset_hours, duration_hours)
    # P1 target=4h, P2 target=8h, P3 target=24h, P4 target=72h
    incidents_raw = [
        ("INC-001", "P1", 0,   3.0),   # P1, 3h  -> NO breach
        ("INC-002", "P1", 5,   6.5),   # P1, 6.5h -> YES breach
        ("INC-003", "P2", 10,  7.0),   # P2, 7h  -> NO breach
        ("INC-004", "P2", 20,  10.0),  # P2, 10h -> YES breach
        ("INC-005", "P3", 30,  20.0),  # P3, 20h -> NO breach
        ("INC-006", "P3", 55,  30.0),  # P3, 30h -> YES breach
        ("INC-007", "P4", 80,  60.0),  # P4, 60h -> NO breach
        ("INC-008", "P4", 150, 80.0),  # P4, 80h -> YES breach
    ]

    for idx, (inc_id, severity, open_offset, duration) in enumerate(incidents_raw, start=2):
        open_time  = base + timedelta(hours=open_offset)
        close_time = open_time + timedelta(hours=duration)

        ws_inc[f"A{idx}"] = inc_id
        ws_inc[f"B{idx}"] = severity
        ws_inc[f"C{idx}"] = open_time
        ws_inc[f"D{idx}"] = close_time

        # Resolution hours formula: (Close_Time - Open_Time) * 24
        ws_inc[f"E{idx}"] = f"=(D{idx}-C{idx})*24"

        # SLA Breach formula: VLOOKUP severity in SLA_Targets, compare with E
        # VLOOKUP(B2, SLA_Targets!$A$2:$B$5, 2, FALSE)
        ws_inc[f"F{idx}"] = (
            f'=IF(E{idx}>VLOOKUP(B{idx},SLA_Targets!$A$2:$B$5,2,FALSE),"YES","NO")'
        )

    # ── Data Validation on Severity column ───────────────────────────────────
    dv = DataValidation(
        type="list",
        formula1='"P1,P2,P3,P4"',
        allow_blank=False,
        showDropDown=False,   # False = show the dropdown arrow in Excel
    )
    dv.sqref = "B2:B9"
    ws_inc.add_data_validation(dv)

    # ── Number formats for datetime columns ──────────────────────────────────
    dt_fmt = "YYYY-MM-DD HH:MM:SS"
    for row in range(2, 10):
        ws_inc[f"C{row}"].number_format = dt_fmt
        ws_inc[f"D{row}"].number_format = dt_fmt
        ws_inc[f"E{row}"].number_format = "0.00"

    # ── Column widths ─────────────────────────────────────────────────────────
    ws_inc.column_dimensions["A"].width = 12
    ws_inc.column_dimensions["B"].width = 10
    ws_inc.column_dimensions["C"].width = 22
    ws_inc.column_dimensions["D"].width = 22
    ws_inc.column_dimensions["E"].width = 18
    ws_inc.column_dimensions["F"].width = 12

    wb.save("incident_sla.xlsx")
    print("Saved incident_sla.xlsx")


if __name__ == "__main__":
    create_workbook()
