import os
from weasyprint import HTML
from num2words import num2words

def format_indian_currency(amount):
    try:
        amount = float(amount)
    except:
        return "0.00"
    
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

def generate_custom_payslip_html(employee, company_details, field_config):
    logo_html = ''
    if company_details.get('logo'):
        import base64
        with open(company_details['logo'], 'rb') as logo_file:
            logo_data = base64.b64encode(logo_file.read()).decode()
            ext = company_details['logo'].split('.')[-1].lower()
            mime_type = f'image/{ext}' if ext in ['png', 'jpg', 'jpeg', 'gif'] else 'image/png'
            logo_html = f'<div><img src="data:{mime_type};base64,{logo_data}" style="max-width: 120px; max-height: 60px; margin-bottom: 10px;"></div>'
    
    earnings_fields = []
    deductions_fields = []
    other_fields = []
    
    total_earnings = 0
    total_deductions = 0
    
    for field in field_config:
        field_name = field['name']
        field_value = employee['custom_fields'].get(field_name, 0)
        field_category = field.get('category', 'other')
        
        if field['type'] == 'number':
            try:
                field_value = float(field_value)
            except:
                field_value = 0
            
            if field_category == 'earnings':
                earnings_fields.append({'name': field_name, 'value': field_value})
                total_earnings += field_value
            elif field_category == 'deductions':
                deductions_fields.append({'name': field_name, 'value': field_value})
                total_deductions += field_value
            else:
                other_fields.append({'name': field_name, 'value': field_value, 'type': field['type']})
        else:
            other_fields.append({'name': field_name, 'value': field_value, 'type': field['type']})
    
    net_salary = total_earnings - total_deductions
    
    earnings_html = ''
    for earning in earnings_fields:
        earnings_html += f'''
        <tr>
            <td>{earning['name']}</td>
            <td style="text-align: right;">{format_indian_currency(earning['value'])}</td>
        </tr>
        '''
    
    deductions_html = ''
    for deduction in deductions_fields:
        deductions_html += f'''
        <tr>
            <td>{deduction['name']}</td>
            <td style="text-align: right;">{format_indian_currency(deduction['value'])}</td>
        </tr>
        '''
    
    other_info_html = ''
    for field in other_fields:
        value = field['value']
        if field['type'] == 'number':
            value = format_indian_currency(value)
        other_info_html += f'''
        <tr>
            <td style="padding: 8px; border: 1px solid #ddd; background-color: #f8f9fa;">{field['name']}</td>
            <td style="padding: 8px; border: 1px solid #ddd;">{value}</td>
        </tr>
        '''
    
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
                color: #444;
                margin-top: 5px;
            }}
            table {{
                width: 100%;
                border-collapse: collapse;
                margin-top: 15px;
            }}
            th, td {{
                padding: 8px;
                text-align: left;
                border: 1px solid #ddd;
            }}
            th {{
                background-color: #4472C4;
                color: white;
                font-weight: bold;
            }}
            .total-row {{
                background-color: #f0f0f0;
                font-weight: bold;
            }}
            .net-salary-row {{
                background-color: #4472C4;
                color: white;
                font-weight: bold;
                font-size: 11pt;
            }}
            .footer {{
                margin-top: 30px;
                padding-top: 15px;
                border-top: 2px solid #000;
                font-size: 9pt;
                text-align: center;
                color: #666;
            }}
        </style>
    </head>
    <body>
        <div class="header">
            {logo_html}
            <div class="company-name">{company_details['name']}</div>
            <div class="company-address">{company_details['address'].replace(chr(10), '<br>')}</div>
            <div class="company-address">Phone: {company_details['phone']} | Email: {company_details['email']}</div>
            <div class="payslip-title">SALARY SLIP</div>
            <div class="month-year">For the Month of {employee['month_year']}</div>
        </div>

        <table>
            <tr>
                <th colspan="2">Employee Information</th>
            </tr>
            <tr>
                <td style="background-color: #f8f9fa;">Employee Code</td>
                <td>{employee['emp_code']}</td>
            </tr>
            <tr>
                <td style="background-color: #f8f9fa;">Employee Name</td>
                <td>{employee['name']}</td>
            </tr>
            <tr>
                <td style="background-color: #f8f9fa;">Department</td>
                <td>{employee['department']}</td>
            </tr>
            <tr>
                <td style="background-color: #f8f9fa;">Account Number</td>
                <td>{employee['account_number']}</td>
            </tr>
            {other_info_html}
        </table>

        <table>
            <tr>
                <th>Earnings</th>
                <th style="text-align: right;">Amount (₹)</th>
                <th>Deductions</th>
                <th style="text-align: right;">Amount (₹)</th>
            </tr>
            <tr>
                <td colspan="2">
                    <table style="width: 100%; border: none;">
                        {earnings_html}
                    </table>
                </td>
                <td colspan="2">
                    <table style="width: 100%; border: none;">
                        {deductions_html}
                    </table>
                </td>
            </tr>
            <tr class="total-row">
                <td>Total Earnings</td>
                <td style="text-align: right;">{format_indian_currency(total_earnings)}</td>
                <td>Total Deductions</td>
                <td style="text-align: right;">{format_indian_currency(total_deductions)}</td>
            </tr>
            <tr class="net-salary-row">
                <td colspan="3">NET SALARY</td>
                <td style="text-align: right;">{format_indian_currency(net_salary)}</td>
            </tr>
        </table>

        <table>
            <tr>
                <th colspan="2">Net Salary in Words</th>
            </tr>
            <tr>
                <td colspan="2" style="font-weight: bold; padding: 12px;">{amount_to_words(net_salary)}</td>
            </tr>
        </table>

        <div class="footer">
            <p>This is a computer-generated payslip and does not require a signature.</p>
            <p>For any queries, please contact the HR Department.</p>
        </div>
    </body>
    </html>
    """
    
    return html_content

def generate_custom_payslips(employees_data, output_folder, company_details, field_config):
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)
    
    pdf_files = []
    
    for employee in employees_data:
        try:
            html_content = generate_custom_payslip_html(employee, company_details, field_config)
            
            pdf_filename = f"payslip_{employee['emp_code']}_{employee['name'].replace(' ', '_')}.pdf"
            pdf_path = os.path.join(output_folder, pdf_filename)
            
            HTML(string=html_content).write_pdf(pdf_path)
            pdf_files.append(pdf_filename)
            
        except Exception as e:
            print(f"Error generating payslip for {employee['name']}: {str(e)}")
            continue
    
    return pdf_files
