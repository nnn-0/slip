let customFields = [];
let selectedFile = null;
let selectedLogo = null;
let fieldConfigForUpload = null;

const companyName = document.getElementById('companyName');
const companyAddress = document.getElementById('companyAddress');
const companyPhone = document.getElementById('companyPhone');
const companyEmail = document.getElementById('companyEmail');
const companyLogo = document.getElementById('companyLogo');
const customFieldsList = document.getElementById('customFieldsList');
const addFieldBtn = document.getElementById('addFieldBtn');
const downloadCustomTemplateBtn = document.getElementById('downloadCustomTemplateBtn');
const uploadSection = document.getElementById('uploadSection');
const uploadArea = document.getElementById('uploadArea');
const fileInput = document.getElementById('fileInput');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const generateBtn = document.getElementById('generateBtn');
const browseBtn = document.getElementById('browseBtn');
const statusSection = document.getElementById('statusSection');
const statusMessage = document.getElementById('statusMessage');
const downloadSection = document.getElementById('downloadSection');
const downloadMessage = document.getElementById('downloadMessage');
const downloadButtons = document.getElementById('downloadButtons');

function removeField(btn) {
    const fieldItem = btn.parentElement;
    fieldItem.remove();
}

addFieldBtn.addEventListener('click', () => {
    const fieldItem = document.createElement('div');
    fieldItem.className = 'custom-field-item';
    fieldItem.innerHTML = `
        <input type="text" class="field-name-input" placeholder="Field Name (e.g., HRA, Medical Allowance)">
        <select class="field-type-select">
            <option value="number">Number/Amount</option>
            <option value="text">Text</option>
            <option value="date">Date</option>
        </select>
        <select class="field-category-select">
            <option value="earnings">Earnings</option>
            <option value="deductions">Deductions</option>
            <option value="other">Other Info</option>
        </select>
        <button class="remove-field-btn" onclick="removeField(this)">×</button>
    `;
    customFieldsList.appendChild(fieldItem);
});

companyLogo.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        selectedLogo = e.target.files[0];
    }
});

downloadCustomTemplateBtn.addEventListener('click', async () => {
    if (!companyName.value.trim()) {
        alert('Please enter your company name first');
        companyName.focus();
        return;
    }
    
    const fieldInputs = document.querySelectorAll('.field-name-input');
    const fieldTypeSelects = document.querySelectorAll('.field-type-select');
    const fieldCategorySelects = document.querySelectorAll('.field-category-select');
    
    customFields = [];
    for (let i = 0; i < fieldInputs.length; i++) {
        const fieldName = fieldInputs[i].value.trim();
        if (fieldName) {
            customFields.push({
                name: fieldName,
                type: fieldTypeSelects[i].value,
                category: fieldCategorySelects[i].value
            });
        }
    }
    
    if (customFields.length === 0) {
        alert('Please add at least one custom field');
        return;
    }
    
    fieldConfigForUpload = customFields;
    
    statusSection.style.display = 'block';
    statusMessage.textContent = 'Generating your custom Excel template...';
    
    try {
        const response = await fetch('/generate-custom-template', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                company_name: companyName.value.trim(),
                fields: customFields
            })
        });
        
        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${companyName.value.trim()}_Custom_Payroll_Template.xlsx`;
            document.body.appendChild(a);
            a.click();
            window.URL.revokeObjectURL(url);
            a.remove();
            
            statusSection.style.display = 'none';
            uploadSection.style.display = 'block';
            alert('Custom template downloaded! Fill it with employee data and upload it below.');
        } else {
            const error = await response.json();
            alert('Error generating template: ' + error.error);
            statusSection.style.display = 'none';
        }
    } catch (error) {
        alert('Error: ' + error.message);
        statusSection.style.display = 'none';
    }
});

uploadArea.addEventListener('click', (e) => {
    if (e.target !== browseBtn && !browseBtn.contains(e.target)) {
        fileInput.click();
    }
});

browseBtn.addEventListener('click', (e) => {
    e.stopPropagation();
    fileInput.click();
});

uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('drag-over');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect(files[0]);
    }
});

fileInput.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        handleFileSelect(e.target.files[0]);
    }
});

function handleFileSelect(file) {
    const validTypes = ['application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', 
                        'application/vnd.ms-excel'];
    
    if (!validTypes.includes(file.type) && !file.name.match(/\.(xlsx|xls)$/i)) {
        alert('Please select a valid Excel file (.xlsx or .xls)');
        return;
    }
    
    selectedFile = file;
    fileName.textContent = file.name;
    fileInfo.style.display = 'block';
    downloadSection.style.display = 'none';
    statusSection.style.display = 'none';
}

generateBtn.addEventListener('click', async () => {
    if (!companyName.value.trim()) {
        alert('Please enter your company name');
        companyName.focus();
        return;
    }
    
    if (!companyAddress.value.trim()) {
        alert('Please enter your company address');
        companyAddress.focus();
        return;
    }
    
    if (!companyPhone.value.trim()) {
        alert('Please enter your company phone number');
        companyPhone.focus();
        return;
    }
    
    if (!companyEmail.value.trim()) {
        alert('Please enter your company email');
        companyEmail.focus();
        return;
    }
    
    if (!selectedFile) {
        alert('Please select an Excel file');
        return;
    }
    
    if (!fieldConfigForUpload || fieldConfigForUpload.length === 0) {
        alert('Please download the custom template first');
        return;
    }
    
    generateBtn.disabled = true;
    statusSection.style.display = 'block';
    downloadSection.style.display = 'none';
    statusMessage.textContent = 'Uploading and processing your custom Excel file...';
    
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('company_name', companyName.value.trim());
    formData.append('company_address', companyAddress.value.trim());
    formData.append('company_phone', companyPhone.value.trim());
    formData.append('company_email', companyEmail.value.trim());
    formData.append('field_config', JSON.stringify(fieldConfigForUpload));
    
    if (selectedLogo) {
        formData.append('logo', selectedLogo);
    }
    
    try {
        const response = await fetch('/upload-custom', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            statusSection.style.display = 'none';
            downloadSection.style.display = 'block';
            downloadMessage.textContent = result.message;
            
            if (result.download_url) {
                downloadButtons.innerHTML = `
                    <a href="${result.download_url}" class="download-btn">Download Single Payslip PDF</a>
                `;
            } else if (result.zip_url) {
                downloadButtons.innerHTML = `
                    <a href="${result.zip_url}" class="download-btn">Download All Payslips (ZIP)</a>
                `;
            }
        } else {
            statusSection.style.display = 'block';
            statusMessage.innerHTML = `<div class="error-message">Error: ${result.error}</div>`;
        }
    } catch (error) {
        statusSection.style.display = 'block';
        statusMessage.innerHTML = `<div class="error-message">Error: ${error.message}</div>`;
    } finally {
        generateBtn.disabled = false;
    }
});
