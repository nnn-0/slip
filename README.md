# Universal Payslip Generator

A free, open-source Flask-based web application that automatically generates professional PDF payslips from Excel payroll data for ANY company.

## Features

- **Dynamic Company Branding**: Enter your company name, logo, address, and contact details to customize payslips
- **Sample Excel Template**: Download a pre-formatted Excel template to fill with your employee data
- **Upload Excel Files**: Drag-and-drop or browse to upload payroll Excel files (.xlsx or .xls)
- **Automatic Data Extraction**: Reads employee details, salary components, deductions, and attendance
- **Professional PDF Generation**: Creates beautifully formatted payslips with your company branding
- **Batch Processing**: Generates payslips for all employees at once
- **Number to Words**: Automatically converts net salary to words in Indian numbering system
- **Easy Download**: Download individual PDFs or all payslips in a ZIP file
- **No Registration Required**: Completely free to use, no signup needed

## System Requirements

- Python 3.11+
- Flask
- openpyxl
- weasyprint
- num2words

## Installation

All dependencies are already installed in this Replit environment.

## Usage

1. **Start the Application**: The Flask app runs automatically on port 5000
2. **Step 1 - Enter Company Details**: 
   - Fill in your company name, address, phone number, and email
   - Optionally upload your company logo (PNG, JPG recommended)
3. **Step 2 - Download Template** (first-time users):
   - Click "Download Sample Excel Template" link
   - Fill the template with your employee data
4. **Step 3 - Upload Excel File**: 
   - Click "Browse Files" or drag-and-drop your completed payroll Excel file
   - The file should contain employee data with columns for:
     - Employee Code, Name, Department
     - Salary components (Basic, HRA, Special Allowance, etc.)
     - Deductions (PF, PT, TDS)
     - Attendance (Present Days, Leave, etc.)
5. **Generate Payslips**: Click "Generate Payslips" button
6. **Download**: Download the ZIP file containing all payslips with your company branding

## Excel File Format

The system expects an Excel file with the following structure:
- **Row 1-2**: Headers (automatically detected)
- **Row 3 onwards**: Employee data
- **Columns**:
  - B: Employee Code
  - C: Employee Name
  - D: Department
  - E: Joining Date
  - G: Account Number
  - H: IFSC Code
  - L: Total Working Days
  - M: Loss of Pay Days
  - Q: Present Days
  - S: Basic Salary
  - T: HRA
  - U: Medical Allowance
  - V: Conveyance Allowance
  - W: Special Allowance
  - AE: Professional Tax (PT)
  - AG: PF Employee Contribution
  - AH: PF Employer Contribution
  - AI: TDS
  - AK: Net Salary

## Dynamic Row Processing

The system automatically processes all employees in the Excel file, regardless of the number of rows. It continues reading until it encounters 5 consecutive blank rows, ensuring complete payroll processing for organizations of any size.

## Payslip Format

Generated payslips include:
- Company header with YOUR company branding (name, logo, address, contact)
- Employee details (Name, Code, Department, Designation)
- Salary breakdown (Earnings, Deductions, Attendance)
- Net salary in words
- Leave balance information
- Computer-generated signature notice with your company name

## File Structure

```
.
├── app.py                  # Main Flask application
├── utils/
│   ├── excel_reader.py     # Excel parsing logic
│   └── pdf_generator.py    # PDF generation with HTML/CSS
├── templates/
│   └── index.html          # Web interface
├── static/
│   ├── css/style.css       # Styling
│   └── js/script.js        # JavaScript for upload
├── uploads/                # Temporary Excel file storage
└── generated_pdfs/         # Generated payslip PDFs
```

## Notes

- The month is automatically detected from the Excel sheet name (e.g., "Sep" → "SEPTEMBER, 2025")
- Default values are used for fields not present in Excel (Father Name, PAN, UAN, etc.)
- All currency amounts are formatted with Indian number system
- PDFs are generated with professional layout matching the company format

## Support

For issues or questions, please contact your system administrator.
