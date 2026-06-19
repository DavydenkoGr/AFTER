from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font
from copy import copy


def copy_cell_style(src, dst):
    dst.font = copy(src.font)
    dst.fill = copy(src.fill)
    dst.border = copy(src.border)
    dst.alignment = copy(src.alignment)
    dst.number_format = src.number_format
    dst.protection = copy(src.protection)


NUMBER_FORMAT = '#,##0.00;(#,##0.00);-'
BLUE_FONT = Font(color='0000FF')
BLACK_FONT = Font(color='000000')


def apply_input_style(cell):
    cell.font = copy(BLUE_FONT)
    cell.number_format = NUMBER_FORMAT


def apply_formula_style(cell):
    cell.font = copy(BLACK_FONT)
    cell.number_format = NUMBER_FORMAT


def build_module_sheet(ws, items):
    # Headers
    ws['A1'] = 'Item'
    ws['B1'] = 'Unit Cost'
    ws['C1'] = 'Quantity'
    ws['D1'] = 'Line Total'

    for i, (label, unit_cost, quantity) in enumerate(items, start=2):
        ws[f'A{i}'] = label

        ws[f'B{i}'] = unit_cost
        apply_input_style(ws[f'B{i}'])

        ws[f'C{i}'] = quantity
        apply_input_style(ws[f'C{i}'])

        ws[f'D{i}'] = f'=B{i}*C{i}'
        apply_formula_style(ws[f'D{i}'])

    # Module Total row
    ws['A5'] = 'Module Total'
    ws['D5'] = '=SUM(D2:D4)'
    apply_formula_style(ws['D5'])


def main():
    wb = Workbook()

    # Remove default sheet
    default_sheet = wb.active
    wb.remove(default_sheet)

    # --- Compute Sheet ---
    compute_ws = wb.create_sheet('Compute')
    compute_items = [
        ('EC2 Instance', 0.096, 720),
        ('RDS Instance', 0.24, 720),
        ('Lambda', 0.0000002, 1000000),
    ]
    build_module_sheet(compute_ws, compute_items)

    # --- Networking Sheet ---
    networking_ws = wb.create_sheet('Networking')
    networking_items = [
        ('Load Balancer', 0.025, 720),
        ('Data Transfer', 0.09, 500),
        ('CloudFront', 0.0085, 1000),
    ]
    build_module_sheet(networking_ws, networking_items)

    # --- Storage Sheet ---
    storage_ws = wb.create_sheet('Storage')
    storage_items = [
        ('S3 Standard', 0.023, 1000),
        ('EBS Volume', 0.10, 500),
        ('Glacier', 0.004, 2000),
    ]
    build_module_sheet(storage_ws, storage_items)

    # --- Summary Sheet ---
    summary_ws = wb.create_sheet('Summary')
    summary_ws['A1'] = 'Module'
    summary_ws['B1'] = 'Total Cost'

    modules = ['Compute', 'Networking', 'Storage']
    for i, module_name in enumerate(modules, start=2):
        summary_ws[f'A{i}'] = module_name
        summary_ws[f'B{i}'] = f'={module_name}!D5'
        apply_formula_style(summary_ws[f'B{i}'])

    summary_ws['A5'] = 'Grand Total'
    summary_ws['B5'] = '=SUM(B2:B4)'
    apply_formula_style(summary_ws['B5'])

    # Save
    wb.save('terraform_costs.xlsx')
    print('Saved terraform_costs.xlsx')

    # Validate by reopening
    wb2 = load_workbook('terraform_costs.xlsx', data_only=False)
    print('Sheets:', wb2.sheetnames)
    for sheet_name in ['Compute', 'Networking', 'Storage']:
        ws = wb2[sheet_name]
        print(f'{sheet_name} D5 formula: {ws["D5"].value}')
        print(f'{sheet_name} B2 font color: {ws["B2"].font.color.rgb}')
        print(f'{sheet_name} D2 font color: {ws["D2"].font.color.rgb}')
        print(f'{sheet_name} B2 number_format: {ws["B2"].number_format}')
    summary = wb2['Summary']
    print(f'Summary B2 formula: {summary["B2"].value}')
    print(f'Summary B5 formula: {summary["B5"].value}')
    print(f'Summary B2 font color: {summary["B2"].font.color.rgb}')


if __name__ == '__main__':
    main()
