import os
from weasyprint import HTML
from num2words import num2words

def format_indian_currency(amount):
    amount = float(amount)
    if amount < 0:
        sign = '-'
        amount = abs(amount)
    else:
        sign = ''
    
    amount_str = f"{amount:,.2f}"
    parts = amount_str.split('.')
    integer_part = parts[0].replace(',', '')
    decimal_part = parts[1] if len(parts) > 1 else '00'
    
    if len(integer_part) > 3:
        last_three = integer_part[-3:]
        remaining = integer_part[:-3]
        remaining_formatted = ''
        while len(remaining) > 2:
            remaining_formatted = ',' + remaining[-2:] + remaining_formatted
            remaining = remaining[:-2]
        if remaining:
            remaining_formatted = remaining + remaining_formatted
        formatted = remaining_formatted + ',' + last_three
    else:
        formatted = integer_part
    
    return f"{sign}{formatted}.{decimal_part}"

def amount_to_words(amount):
    try:
        amount = float(amount)
        rupees = int(amount)
        paise = int(round((amount - rupees) * 100))
        
        words = num2words(rupees, lang='en_IN').title()
        
        if paise > 0:
            paise_words = num2words(paise, lang='en_IN').title()
            return f"{words} Rupees and {paise_words} Paise Only"
        else:
            return f"{words} Rupees Only"
    except:
        return "Zero Rupees Only"

def generate_payslip_html(employee, company_details):
    address_lines = company_details['address'].split('\n')
    
    logo_html = ''
    if company_details.get('logo'):
        import base64
        with open(company_details['logo'], 'rb') as logo_file:
            logo_data = base64.b64encode(logo_file.read()).decode()
            ext = company_details['logo'].split('.')[-1].lower()
            mime_type = f'image/{ext}' if ext in ['png', 'jpg', 'jpeg', 'gif'] else 'image/png'
            logo_html = f'<div><img src="data:{mime_type};base64,{logo_data}" style="max-width: 120px; max-height: 60px; margin-bottom: 10px;"></div>'
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            @page {{
                size: A4;
                margin: 15mm;
            }}
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            body {{
                font-family: Arial, sans-serif;
                font-size: 10pt;
                line-height: 1.4;
            }}
            .header {{
                text-align: center;
                margin-bottom: 15px;
                border-bottom: 2px solid #000;
                padding-bottom: 10px;
            }}
            .company-name {{
                font-size: 18pt;
                font-weight: bold;
                color: #1a1a1a;
                margin-bottom: 5px;
            }}
            .company-address {{
                font-size: 9pt;
                color: #333;
                margin-bottom: 3px;
            }}
            .payslip-title {{
                font-size: 14pt;
                font-weight: bold;
                margin-top: 10px;
                text-decoration: underline;
            }}
            .month-year {{
                font-size: 11pt;
                font-weight: bold;
                margin-top: 5px;
            }}
            .employee-info {{
                margin: 15px 0;
                border: 1px solid #000;
                padding: 10px;
            }}
            .info-row {{
                display: flex;
                margin-bottom: 5px;
            }}
            .info-label {{
                width: 150px;
                font-weight: bold;
            }}
            .info-value {{
                flex: 1;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin: 10px 0;
            }}
            th, td {{
                border: 1px solid #000;
                padding: 6px;
                text-align: left;
            }}
            th {{
                background-color: #f0f0f0;
                font-weight: bold;
            }}
            .text-right {{
                text-align: right;
            }}
            .text-center {{
                text-align: center;
            }}
            .total-row {{
                font-weight: bold;
                background-color: #f8f8f8;
            }}
            .net-salary {{
                font-size: 11pt;
                font-weight: bold;
                margin: 10px 0;
                padding: 8px;
                background-color: #f0f0f0;
                border: 1px solid #000;
            }}
            .footer {{
                margin-top: 20px;
                font-size: 9pt;
                text-align: center;
                font-style: italic;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            {logo_html}
            <div class="company-name">{company_details['name'].upper()}</div>
            {''.join([f'<div class="company-address">{line}</div>' for line in address_lines])}
            <div class="company-address">Phone: {company_details['phone']} | Email: {company_details['email']}</div>
            <div class="payslip-title">SALARY SLIP</div>
            <div class="month-year">For the month of {employee['month_year']}</div>
        </div>
        
        <div class="employee-info">
            <div class="info-row">
                <div class="info-label">Employee Code:</div>
                <div class="info-value">{employee['emp_code']}</div>
                <div class="info-label">Employee Name:</div>
                <div class="info-value">{employee['name']}</div>
            </div>
            <div class="info-row">
                <div class="info-label">Father's Name:</div>
                <div class="info-value">{employee['father_name']}</div>
                <div class="info-label">Department:</div>
                <div class="info-value">{employee['department']}</div>
            </div>
            <div class="info-row">
                <div class="info-label">Designation:</div>
                <div class="info-value">{employee['designation']}</div>
                <div class="info-label">Date of Joining:</div>
                <div class="info-value">{employee['joining_date']}</div>
            </div>
            <div class="info-row">
                <div class="info-label">PAN:</div>
                <div class="info-value">{employee['pan']}</div>
                <div class="info-label">UAN:</div>
                <div class="info-value">{employee['uan']}</div>
            </div>
            <div class="info-row">
                <div class="info-label">Bank Account No:</div>
                <div class="info-value">{employee['account_number']}</div>
                <div class="info-label">IFSC Code:</div>
                <div class="info-value">{employee['ifsc_code']}</div>
            </div>
        </div>
        
        <table>
            <thead>
                <tr>
                    <th colspan="2" class="text-center">EARNINGS</th>
                    <th colspan="2" class="text-center">DEDUCTIONS</th>
                </tr>
                <tr>
                    <th>Description</th>
                    <th class="text-right">Amount (₹)</th>
                    <th>Description</th>
                    <th class="text-right">Amount (₹)</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>Basic Salary</td>
                    <td class="text-right">{format_indian_currency(employee['basic'])}</td>
                    <td>Professional Tax (PT)</td>
                    <td class="text-right">{format_indian_currency(employee['pt'])}</td>
                </tr>
                <tr>
                    <td>House Rent Allowance (HRA)</td>
                    <td class="text-right">{format_indian_currency(employee['hra'])}</td>
                    <td>Provident Fund (Employee)</td>
                    <td class="text-right">{format_indian_currency(employee['pf_employee'])}</td>
                </tr>
                <tr>
                    <td>Medical Allowance</td>
                    <td class="text-right">{format_indian_currency(employee['medical'])}</td>
                    <td>TDS</td>
                    <td class="text-right">{format_indian_currency(employee['tds'])}</td>
                </tr>
                <tr>
                    <td>Conveyance Allowance</td>
                    <td class="text-right">{format_indian_currency(employee['conveyance'])}</td>
                    <td></td>
                    <td></td>
                </tr>
                <tr>
                    <td>Special Allowance</td>
                    <td class="text-right">{format_indian_currency(employee['special_allowance'])}</td>
                    <td></td>
                    <td></td>
                </tr>
                <tr class="total-row">
                    <td>GROSS EARNINGS</td>
                    <td class="text-right">{format_indian_currency(employee['gross_earnings'])}</td>
                    <td>TOTAL DEDUCTIONS</td>
                    <td class="text-right">{format_indian_currency(employee['total_deductions'])}</td>
                </tr>
            </tbody>
        </table>
        
        <table>
            <thead>
                <tr>
                    <th class="text-center">ATTENDANCE DETAILS</th>
                    <th class="text-center">LEAVE BALANCE</th>
                </tr>
            </thead>
            <tbody>
                <tr>
                    <td>
                        <strong>Total Working Days:</strong> {employee['total_working_days']}<br>
                        <strong>Loss of Pay Days:</strong> {employee['lop_days']}<br>
                        <strong>Present Days:</strong> {employee['present_days']}
                    </td>
                    <td>
                        <strong>Casual Leave (CL):</strong> {employee['cl_balance']}<br>
                        <strong>Sick Leave (SL):</strong> {employee['sl_balance']}<br>
                        <strong>Earned Leave (EL):</strong> {employee['el_balance']}
                    </td>
                </tr>
            </tbody>
        </table>
        
        <div class="net-salary">
            <div style="display: flex; justify-content: space-between;">
                <span>NET SALARY:</span>
                <span>₹ {format_indian_currency(employee['net_salary'])}</span>
            </div>
            <div style="margin-top: 5px; font-size: 9pt; font-weight: normal;">
                (In Words: {amount_to_words(employee['net_salary'])})
            </div>
        </div>
        
        <div style="margin-top: 30px;">
            <div style="text-align: right; font-size: 10pt;">
                <div style="margin-bottom: 50px;"><strong>For {company_details['name'].upper()}</strong></div>
                <div>_________________________</div>
                <div style="margin-top: 5px;"><strong>Authorized Signatory</strong></div>
            </div>
        </div>
        
        <div class="footer">
            This is a computer-generated payslip and does not require a signature.
        </div>
    </body>
    </html>
    """
    return html_content

def generate_payslips(employees_data, output_folder, company_details):
    pdf_files = []
    
    for employee in employees_data:
        html_content = generate_payslip_html(employee, company_details)
        
        emp_name_safe = employee['name'].replace(' ', '_').replace('/', '_')
        emp_code_safe = employee['emp_code'].replace('/', '_')
        pdf_filename = f"Payslip_{emp_code_safe}_{emp_name_safe}.pdf"
        pdf_path = os.path.join(output_folder, pdf_filename)
        
        HTML(string=html_content).write_pdf(pdf_path)
        pdf_files.append(pdf_filename)
    
    return pdf_files
