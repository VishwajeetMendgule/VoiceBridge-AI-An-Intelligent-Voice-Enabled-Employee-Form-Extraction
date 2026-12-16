
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from io import BytesIO


def generate_excel(responses):

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "Employee Responses"

    headers = [
        "ID",
        "Employee Name",
        "SAP ID",
        "Bottleneck",
        "Core Issue",
        "Occurrence",
        "Workaround Status",
        "Bypass Method",
        "Time Saved (Hours)",
        "Game Changer Rating",
        "Submitted At"
    ]

    sheet.append(headers)

    for response in responses:
        sheet.append([
            response["id"],
            response["name"],
            response["sap_id"],
            response["bottleneck"],
            response["core_issue"],
            response["occurrence"],
            response["workaround"],
            response["bypass_method"],
            response["time_saved_hours"],
            response["game_changer_rating"],
            response["created_at"]
        ])

    # Header formatting
    for cell in sheet[1]:
        cell.font = Font(bold=True, color="FFFFFF")
        cell.fill = PatternFill(
            start_color="263B5E",
            end_color="263B5E",
            fill_type="solid"
        )
        cell.alignment = Alignment(horizontal="center")

    # Adjust column widths
    for column in sheet.columns:
        max_length = max(
            len(str(cell.value or "")) for cell in column
        )
        sheet.column_dimensions[column[0].column_letter].width = min(
            max_length + 4, 50
        )

    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions

    output = BytesIO()
    workbook.save(output)
    output.seek(0)

    return output
