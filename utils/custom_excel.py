import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter
from datetime import datetime

def generate_custom_excel_template(company_name, fields):
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = datetime.now().strftime("%B").upper()
    
    header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    header_font = Font(bold=True, color="FFFFFF", size=11)
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    total_columns = 5 + len(fields)
    
    ws['A1'] = f'{company_name} - PAYROLL DATA'
    ws['A1'].font = Font(bold=True, size=14, color="1F4E78")
    ws['A1'].alignment = Alignment(horizontal='center')
    ws.merge_cells(f'A1:{get_column_letter(total_columns)}1')
    
    default_headers = ['S.No', 'Employee Code', 'Employee Name', 'Department', 'Account Number']
    
    col_idx = 1
    for header in default_headers:
        cell = ws.cell(row=3, column=col_idx)
        cell.value = header
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border
        col_idx += 1
    
    for field in fields:
        cell = ws.cell(row=3, column=col_idx)
        cell.value = field['name']
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border
        col_idx += 1
    
    for row_num in range(4, 14):
        ws.cell(row=row_num, column=1).value = row_num - 3
        for col in range(1, col_idx):
            ws.cell(row=row_num, column=col).border = border
    
    for col_num in range(1, col_idx):
        ws.column_dimensions[get_column_letter(col_num)].width = 18
    
    return wb

def read_custom_excel(filepath, field_config):
    employees_data = []
    
    try:
        workbook = openpyxl.load_workbook(filepath, data_only=True)
        sheet = workbook.active
        
        month_name = sheet.title.upper() if sheet.title else datetime.now().strftime("%B").upper()
        month_year = f"{month_name}, {datetime.now().year}"
        
        blank_count = 0
        for row_idx in range(4, sheet.max_row + 1):
            emp_code = sheet.cell(row=row_idx, column=2).value
            
            if not emp_code:
                blank_count += 1
                if blank_count >= 5:
                    break
                continue
            
            blank_count = 0
            
            emp_name = sheet.cell(row=row_idx, column=3).value or "N/A"
            department = sheet.cell(row=row_idx, column=4).value or "N/A"
            account_number = sheet.cell(row=row_idx, column=5).value or "N/A"
            
            employee = {
                'emp_code': str(emp_code),
                'name': emp_name,
                'department': department,
                'account_number': str(account_number),
                'month_year': month_year,
                'custom_fields': {}
            }
            
            col_idx = 6
            for field in field_config:
                cell_value = sheet.cell(row=row_idx, column=col_idx).value
                
                if field['type'] == 'number':
                    try:
                        if cell_value is None:
                            cell_value = 0
                        elif isinstance(cell_value, (int, float)):
                            cell_value = float(cell_value)
                        else:
                            str_val = str(cell_value).strip().replace(',', '').replace('%', '')
                            cell_value = float(str_val) if str_val else 0
                    except:
                        cell_value = 0
                elif field['type'] == 'date':
                    if isinstance(cell_value, datetime):
                        cell_value = cell_value.strftime("%d-%b-%Y")
                    elif cell_value:
                        cell_value = str(cell_value)
                    else:
                        cell_value = "N/A"
                else:
                    cell_value = str(cell_value) if cell_value else "N/A"
                
                employee['custom_fields'][field['name']] = cell_value
                col_idx += 1
            
            employees_data.append(employee)
        
        workbook.close()
        return employees_data
    
    except Exception as e:
        raise Exception(f"Error reading custom Excel file: {str(e)}")
