import openpyxl
from datetime import datetime

def safe_float(value, default=0):
    if value is None:
        return default
    try:
        if isinstance(value, (int, float)):
            return float(value)
        str_value = str(value).strip()
        if str_value.startswith('='):
            return default
        str_value = str_value.replace('%', '').replace(',', '')
        return float(str_value) if str_value else default
    except (ValueError, TypeError):
        return default

def safe_int(value, default=0):
    if value is None:
        return default
    try:
        if isinstance(value, int):
            return value
        if isinstance(value, float):
            return int(value)
        str_value = str(value).strip().replace(',', '')
        return int(float(str_value)) if str_value else default
    except (ValueError, TypeError):
        return default

def read_payroll_excel(filepath):
    employees_data = []
    
    try:
        workbook = openpyxl.load_workbook(filepath, data_only=True)
        sheet = workbook.active
        
        month_name = sheet.title.upper()
        month_year = f"{month_name}, 2025"
        
        blank_count = 0
        for row_idx in range(3, sheet.max_row + 1):
            emp_code = sheet.cell(row=row_idx, column=2).value
            
            if not emp_code:
                blank_count += 1
                if blank_count >= 5:
                    break
                continue
            
            blank_count = 0
            
            emp_name = sheet.cell(row=row_idx, column=3).value or ""
            department = sheet.cell(row=row_idx, column=4).value or "N/A"
            joining_date_val = sheet.cell(row=row_idx, column=5).value
            
            if isinstance(joining_date_val, datetime):
                joining_date = joining_date_val.strftime("%d-%b-%Y")
            elif joining_date_val:
                joining_date = str(joining_date_val)
            else:
                joining_date = "N/A"
            
            account_number = sheet.cell(row=row_idx, column=7).value or "N/A"
            ifsc_code = sheet.cell(row=row_idx, column=8).value or "N/A"
            
            total_working_days = safe_int(sheet.cell(row=row_idx, column=12).value, 30)
            lop_days = safe_int(sheet.cell(row=row_idx, column=13).value, 0)
            present_days = safe_int(sheet.cell(row=row_idx, column=17).value, 30)
            
            basic = safe_float(sheet.cell(row=row_idx, column=19).value, 0)
            hra = safe_float(sheet.cell(row=row_idx, column=20).value, 0)
            medical = safe_float(sheet.cell(row=row_idx, column=21).value, 0)
            conveyance = safe_float(sheet.cell(row=row_idx, column=22).value, 0)
            special_allowance = safe_float(sheet.cell(row=row_idx, column=23).value, 0)
            
            pt = safe_float(sheet.cell(row=row_idx, column=31).value, 0)
            pf_employee = safe_float(sheet.cell(row=row_idx, column=33).value, 0)
            pf_employer = safe_float(sheet.cell(row=row_idx, column=34).value, 0)
            tds = safe_float(sheet.cell(row=row_idx, column=35).value, 0)
            
            gross_earnings = basic + hra + medical + conveyance + special_allowance
            total_deductions = pt + pf_employee + tds
            net_salary = gross_earnings - total_deductions
            
            employee = {
                'emp_code': str(emp_code),
                'name': emp_name,
                'department': department,
                'designation': 'N/A',
                'joining_date': joining_date,
                'father_name': 'N/A',
                'pan': 'N/A',
                'uan': 'N/A',
                'account_number': str(account_number),
                'ifsc_code': str(ifsc_code),
                'month_year': month_year,
                'total_working_days': total_working_days,
                'lop_days': lop_days,
                'present_days': present_days,
                'basic': basic,
                'hra': hra,
                'medical': medical,
                'conveyance': conveyance,
                'special_allowance': special_allowance,
                'pt': pt,
                'pf_employee': pf_employee,
                'pf_employer': pf_employer,
                'tds': tds,
                'gross_earnings': gross_earnings,
                'total_deductions': total_deductions,
                'net_salary': net_salary,
                'cl_balance': 0,
                'sl_balance': 0,
                'el_balance': 0
            }
            
            employees_data.append(employee)
        
        workbook.close()
        return employees_data
    
    except Exception as e:
        raise Exception(f"Error reading Excel file: {str(e)}")
