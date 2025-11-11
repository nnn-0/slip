let selectedFile = null;
let selectedLogo = null;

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

const companyName = document.getElementById('companyName');
const companyAddress = document.getElementById('companyAddress');
const companyPhone = document.getElementById('companyPhone');
const companyEmail = document.getElementById('companyEmail');
const companyLogo = document.getElementById('companyLogo');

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

companyLogo.addEventListener('change', (e) => {
    if (e.target.files.length > 0) {
        selectedLogo = e.target.files[0];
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
    
    generateBtn.disabled = true;
    statusSection.style.display = 'block';
    downloadSection.style.display = 'none';
    statusMessage.textContent = 'Uploading and processing your file...';
    
    const formData = new FormData();
    formData.append('file', selectedFile);
    formData.append('company_name', companyName.value.trim());
    formData.append('company_address', companyAddress.value.trim());
    formData.append('company_phone', companyPhone.value.trim());
    formData.append('company_email', companyEmail.value.trim());
    
    if (selectedLogo) {
        formData.append('logo', selectedLogo);
    }
    
    try {
        const response = await fetch('/upload', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            statusSection.style.display = 'none';
            downloadSection.style.display = 'block';
            downloadMessage.textContent = result.message;
            
            downloadButtons.innerHTML = '';
            
            if (result.zip_url) {
                const zipBtn = document.createElement('a');
                zipBtn.href = result.zip_url;
                zipBtn.className = 'download-btn';
                zipBtn.textContent = 'Download All Payslips (ZIP)';
                zipBtn.download = '';
                downloadButtons.appendChild(zipBtn);
            }
            
            if (result.download_url) {
                const pdfBtn = document.createElement('a');
                pdfBtn.href = result.download_url;
                pdfBtn.className = 'download-btn';
                pdfBtn.textContent = 'Download Payslip';
                pdfBtn.download = '';
                downloadButtons.appendChild(pdfBtn);
            }
            
        } else {
            showError(result.error || 'An error occurred while generating payslips');
        }
    } catch (error) {
        showError('Network error: ' + error.message);
    } finally {
        generateBtn.disabled = false;
    }
});

function showError(message) {
    statusSection.style.display = 'block';
    statusSection.className = 'status-section error-message';
    statusMessage.textContent = 'Error: ' + message;
    
    setTimeout(() => {
        statusSection.style.display = 'none';
        statusSection.className = 'status-section';
    }, 5000);
}
