from flask import Flask, render_template, request, send_file, jsonify
import os
import json
from werkzeug.utils import secure_filename
from utils.excel_reader import read_payroll_excel
from utils.pdf_generator import generate_payslips
from utils.custom_excel import generate_custom_excel_template, read_custom_excel
from utils.custom_pdf_generator import generate_custom_payslips
import zipfile
from datetime import datetime
from io import BytesIO

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['PDF_FOLDER'] = 'generated_pdfs'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
app.secret_key = os.environ.get('SESSION_SECRET', 'dev-secret-key-change-in-production')

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['PDF_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'xlsx', 'xls'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/custom')
def custom():
    return render_template('custom.html')

@app.route('/download-template')
def download_template():
    try:
        template_path = os.path.join('attached_assets', 'Sep Payroll report_1762356618755.xlsx')
        if os.path.exists(template_path):
            return send_file(template_path, as_attachment=True, download_name='Payroll_Template.xlsx')
        else:
            return jsonify({'error': 'Template file not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/upload', methods=['POST'])
def upload_file():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if not file.filename or file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload Excel file (.xlsx or .xls)'}), 400
        
        company_details = {
            'name': request.form.get('company_name', '').strip(),
            'address': request.form.get('company_address', '').strip(),
            'phone': request.form.get('company_phone', '').strip(),
            'email': request.form.get('company_email', '').strip(),
            'logo': None
        }
        
        if not company_details['name']:
            return jsonify({'error': 'Company name is required'}), 400
        if not company_details['address']:
            return jsonify({'error': 'Company address is required'}), 400
        if not company_details['phone']:
            return jsonify({'error': 'Company phone number is required'}), 400
        if not company_details['email']:
            return jsonify({'error': 'Company email is required'}), 400
        
        if 'logo' in request.files and request.files['logo'].filename:
            logo_file = request.files['logo']
            if logo_file.filename:
                logo_filename = secure_filename(logo_file.filename)
                logo_path = os.path.join(app.config['UPLOAD_FOLDER'], logo_filename)
                logo_file.save(logo_path)
                company_details['logo'] = logo_path
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        employees_data = read_payroll_excel(filepath)
        
        if not employees_data:
            return jsonify({'error': 'No employee data found in Excel file'}), 400
        
        pdf_files = generate_payslips(employees_data, app.config['PDF_FOLDER'], company_details)
        
        if os.path.exists(filepath):
            os.remove(filepath)
        if company_details['logo'] and os.path.exists(company_details['logo']):
            os.remove(company_details['logo'])
        
        if len(pdf_files) == 1:
            return jsonify({
                'success': True,
                'message': f'Generated {len(pdf_files)} payslip',
                'pdf_files': pdf_files,
                'download_url': f'/download/{pdf_files[0]}'
            })
        else:
            zip_filename = f'payslips_{datetime.now().strftime("%Y%m%d_%H%M%S")}.zip'
            zip_path = os.path.join(app.config['PDF_FOLDER'], zip_filename)
            
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for pdf_file in pdf_files:
                    pdf_path = os.path.join(app.config['PDF_FOLDER'], pdf_file)
                    zipf.write(pdf_path, pdf_file)
            
            return jsonify({
                'success': True,
                'message': f'Generated {len(pdf_files)} payslips',
                'pdf_files': pdf_files,
                'zip_url': f'/download/{zip_filename}'
            })
    
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"ERROR in upload: {error_trace}")
        return jsonify({'error': str(e)}), 500

@app.route('/download/<filename>')
def download_file(filename):
    try:
        file_path = os.path.join(app.config['PDF_FOLDER'], filename)
        if os.path.exists(file_path):
            return send_file(file_path, as_attachment=True)
        else:
            return jsonify({'error': 'File not found'}), 404
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/generate-custom-template', methods=['POST'])
def generate_custom_template():
    try:
        data = request.get_json()
        company_name = data.get('company_name', '').strip()
        fields = data.get('fields', [])
        
        if not company_name:
            return jsonify({'error': 'Company name is required'}), 400
        
        if not fields or len(fields) == 0:
            return jsonify({'error': 'At least one custom field is required'}), 400
        
        wb = generate_custom_excel_template(company_name, fields)
        
        output = BytesIO()
        wb.save(output)
        output.seek(0)
        
        filename = f"{company_name.replace(' ', '_')}_Custom_Payroll_Template.xlsx"
        
        return send_file(
            output,
            as_attachment=True,
            download_name=filename,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
    
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"ERROR in generate_custom_template: {error_trace}")
        return jsonify({'error': str(e)}), 500

@app.route('/upload-custom', methods=['POST'])
def upload_custom():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        
        if not file.filename or file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'Invalid file type. Please upload Excel file (.xlsx or .xls)'}), 400
        
        company_details = {
            'name': request.form.get('company_name', '').strip(),
            'address': request.form.get('company_address', '').strip(),
            'phone': request.form.get('company_phone', '').strip(),
            'email': request.form.get('company_email', '').strip(),
            'logo': None
        }
        
        if not company_details['name']:
            return jsonify({'error': 'Company name is required'}), 400
        if not company_details['address']:
            return jsonify({'error': 'Company address is required'}), 400
        if not company_details['phone']:
            return jsonify({'error': 'Company phone number is required'}), 400
        if not company_details['email']:
            return jsonify({'error': 'Company email is required'}), 400
        
        field_config_str = request.form.get('field_config', '[]')
        try:
            field_config = json.loads(field_config_str)
        except:
            return jsonify({'error': 'Invalid field configuration'}), 400
        
        if not field_config or len(field_config) == 0:
            return jsonify({'error': 'Field configuration is required'}), 400
        
        if 'logo' in request.files and request.files['logo'].filename:
            logo_file = request.files['logo']
            if logo_file.filename:
                logo_filename = secure_filename(logo_file.filename)
                logo_path = os.path.join(app.config['UPLOAD_FOLDER'], logo_filename)
                logo_file.save(logo_path)
                company_details['logo'] = logo_path
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)
        
        employees_data = read_custom_excel(filepath, field_config)
        
        if not employees_data:
            return jsonify({'error': 'No employee data found in Excel file'}), 400
        
        pdf_files = generate_custom_payslips(employees_data, app.config['PDF_FOLDER'], company_details, field_config)
        
        if os.path.exists(filepath):
            os.remove(filepath)
        if company_details['logo'] and os.path.exists(company_details['logo']):
            os.remove(company_details['logo'])
        
        if len(pdf_files) == 1:
            return jsonify({
                'success': True,
                'message': f'Generated {len(pdf_files)} custom payslip',
                'pdf_files': pdf_files,
                'download_url': f'/download/{pdf_files[0]}'
            })
        else:
            zip_filename = f'custom_payslips_{datetime.now().strftime("%Y%m%d_%H%M%S")}.zip'
            zip_path = os.path.join(app.config['PDF_FOLDER'], zip_filename)
            
            with zipfile.ZipFile(zip_path, 'w') as zipf:
                for pdf_file in pdf_files:
                    pdf_path = os.path.join(app.config['PDF_FOLDER'], pdf_file)
                    zipf.write(pdf_path, pdf_file)
            
            return jsonify({
                'success': True,
                'message': f'Generated {len(pdf_files)} custom payslips',
                'pdf_files': pdf_files,
                'zip_url': f'/download/{zip_filename}'
            })
    
    except Exception as e:
        import traceback
        error_trace = traceback.format_exc()
        print(f"ERROR in upload_custom: {error_trace}")
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
