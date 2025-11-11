# Universal Payslip Generator

## Overview

This is a free, open-source Flask-based web application that automates the generation of professional PDF payslips from Excel payroll data for ANY company. The system allows companies to enter their branding information (name, logo, address, contact) and processes Excel files containing employee payroll information to generate custom-branded PDF payslips. It supports batch processing of multiple employees and provides features like drag-and-drop file upload, automatic data extraction from Excel, dynamic company branding, and bulk PDF generation with ZIP download capabilities.

## User Preferences

Preferred communication style: Simple, everyday language.

## Recent Changes

**November 10, 2025** - Added Custom Payslip Generator Feature
- Built new custom template page with navigation menu (Standard vs Custom)
- Created custom field definition interface allowing users to specify field name, type (number/text/date), and category (earnings/deductions/other)
- Implemented dynamic Excel template generation with unlimited custom fields support using openpyxl.utils.get_column_letter
- Added custom Excel reading functionality that processes user-defined fields
- Created dynamic PDF generator that organizes custom fields into earnings/deductions sections based on explicit category selection
- Fixed critical issues with field classification and column letter calculation
- All custom payslip features reviewed and approved by architect

**November 10, 2025** - Transformed into Universal Payslip Generator
- Added dynamic company information form (name, address, phone, email, logo upload)
- Updated frontend to collect company branding details before Excel upload
- Modified backend to accept and process company details along with Excel file
- Updated PDF generator to use dynamic company information instead of hardcoded Viveja branding
- Added sample Excel template download endpoint
- Implemented server-side validation for required company fields
- Added automatic cleanup of temporary files after PDF generation
- Updated all documentation to reflect universal, open-source nature

## System Architecture

### Frontend Architecture

**Single Page Application (SPA) Pattern**
- Uses vanilla JavaScript without frameworks for simplicity and minimal dependencies
- Implements drag-and-drop file upload with visual feedback
- Real-time status updates during PDF generation process
- Client-side file validation before server upload
- Progressive enhancement approach for better user experience

**Rationale**: Vanilla JavaScript was chosen over frameworks like React/Vue to keep the application lightweight and avoid unnecessary complexity for a single-page utility tool.

### Backend Architecture

**Flask Microframework**
- Lightweight Python web framework for handling HTTP requests
- RESTful endpoint design for file upload and processing
- Session-based security with secret key configuration
- File size limits (16MB max) to prevent resource exhaustion
- Synchronous request processing model

**Rationale**: Flask provides sufficient functionality for this utility application without the overhead of full-featured frameworks like Django. The synchronous model is appropriate given the batch processing nature of the application.

### Data Processing Pipeline

**Excel Data Extraction**
- Uses `openpyxl` library for reading Excel files (.xlsx, .xls)
- Row-based iteration with blank row detection to identify data boundaries
- Automatic month/year extraction from sheet names
- Column mapping for employee details, salary components, deductions, and attendance
- Handles missing/null values with safe defaults

**Design Decision**: Direct Excel reading was chosen over CSV conversion to preserve formatting and support multiple data types without intermediate conversion steps.

### PDF Generation Architecture

**HTML-to-PDF Conversion**
- Uses WeasyPrint for converting HTML templates to PDF
- Template-based approach with dynamic data injection
- Embedded CSS for consistent styling across generated PDFs
- A4 page size with fixed margins for professional appearance
- Number-to-words conversion using `num2words` library with Indian numbering system

**Alternatives Considered**:
- ReportLab (rejected due to complexity of manual layout positioning)
- FPDF (rejected due to limited styling capabilities)

**Pros**: HTML templates are easier to maintain and modify than programmatic PDF generation
**Cons**: Slightly larger dependency footprint with WeasyPrint

### File Management

**Upload Processing**
- Temporary storage in `uploads/` directory
- Secure filename sanitization to prevent path traversal attacks
- File type validation based on extension and MIME type
- Generated PDFs stored in `generated_pdfs/` directory

**Output Packaging**
- Individual PDF files named with employee code and name
- ZIP archive creation for batch download
- Automatic cleanup of temporary files (implementation implied)

## External Dependencies

### Core Framework
- **Flask**: Web framework for routing and request handling
- **Werkzeug**: WSGI utilities bundled with Flask for secure filename handling

### Data Processing
- **openpyxl**: Excel file reading and parsing (.xlsx format support)
- Support for legacy .xls format mentioned in configuration

### PDF Generation
- **WeasyPrint**: HTML to PDF conversion engine
- **num2words**: Number-to-text conversion with locale support (en_IN for Indian numbering)

### File Operations
- **zipfile**: Python standard library for creating ZIP archives
- **os**: File system operations and path management
- **datetime**: Date handling for Excel date fields

### Development Environment
- **Python 3.11+**: Runtime environment
- **Replit**: Hosting and deployment platform
- Environment variable support for configuration (SESSION_SECRET)

### File Storage
- Local filesystem for uploads and generated PDFs
- No external cloud storage integration
- Directory structure: `uploads/`, `generated_pdfs/`, `templates/`, `static/`