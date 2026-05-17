
// Configuration
const CONFIG = {
    API_BASE_URL: window.KIRANAFLOW_CONFIG?.API_BASE_URL || 'http://localhost:8000',
    MAX_IMAGE_SIZE: 10 * 1024 * 1024, 
    MAX_IMAGES: 4,
    MIN_IMAGES: 3,
};

// Global state
let selectedImages = [];
let analysisResult = null;
let startTime = null;

// DOM Elements
const formSection = document.getElementById('formSection');
const loadingSection = document.getElementById('loadingSection');
const resultsSection = document.getElementById('resultsSection');
const errorSection = document.getElementById('errorSection');
const analysisForm = document.getElementById('analysisForm');
const uploadArea = document.getElementById('uploadArea');
const imageInput = document.getElementById('imageInput');
const cameraInput = document.getElementById('cameraInput');
const cameraBtn = document.getElementById('cameraBtn');
const imagePreviewContainer = document.getElementById('imagePreviewContainer');
const submitBtn = document.getElementById('submitBtn');
const progressFill = document.getElementById('progressFill');

// Event Listeners
document.addEventListener('DOMContentLoaded', initializeApp);
analysisForm.addEventListener('submit', handleFormSubmit);
uploadArea.addEventListener('click', () => imageInput.click());
uploadArea.addEventListener('dragover', handleDragOver);
uploadArea.addEventListener('dragleave', handleDragLeave);
uploadArea.addEventListener('drop', handleDropFiles);
imageInput.addEventListener('change', handleImageSelect);
cameraBtn.addEventListener('click', () => cameraInput.click());
cameraInput.addEventListener('change', handleImageSelect);
document.getElementById('useCurrentLocation').addEventListener('click', getCurrentLocation);

// Tab navigation
document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', (e) => {
        switchTab(e.target.dataset.tab, e.target);
    });
});

// Export buttons
document.getElementById('downloadJsonBtn').addEventListener('click', downloadJSON);
document.getElementById('downloadReportBtn').addEventListener('click', downloadReport);


// Initialization


function initializeApp() {
    console.log('KiranaFlow - Initialized');
    // Load any saved data
    loadAutoSavedData();
}


// Location Management


function getCurrentLocation(event) {
    if (!navigator.geolocation) {
        alert('Geolocation is not supported by your browser');
        return;
    }

    const btn = event.target;
    btn.disabled = true;
    btn.textContent = 'Getting location...';

    navigator.geolocation.getCurrentPosition(
        (position) => {
            const { latitude, longitude } = position.coords;
            document.getElementById('latitude').value = latitude.toFixed(4);
            document.getElementById('longitude').value = longitude.toFixed(4);
            btn.disabled = false;
            btn.textContent = 'Use Current Location';
        },
        (error) => {
            alert(`Error getting location: ${error.message}`);
            btn.disabled = false;
            btn.textContent = 'Use Current Location';
        }
    );
}


// File Upload Handling


function handleDragOver(e) {
    e.preventDefault();
    uploadArea.classList.add('dragover');
}

function handleDragLeave(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');
}

function handleDropFiles(e) {
    e.preventDefault();
    uploadArea.classList.remove('dragover');

    const files = e.dataTransfer.files;
    handleImageFiles(files);
}

function handleImageSelect(e) {
    const files = e.target.files;
    handleImageFiles(files);
    e.target.value = ''; // Reset input to allow selecting the same file again
}

function handleImageFiles(files) {
    // Append instead of replacing existing images

    for (let file of files) {
        // Validate file type
        if (!file.type.startsWith('image/')) {
            showError(`${file.name} is not an image`);
            continue;
        }

        // Validate file size
        if (file.size > CONFIG.MAX_IMAGE_SIZE) {
            showError(`${file.name} is too large (max 10MB)`);
            continue;
        }

        selectedImages.push(file);

        if (selectedImages.length > CONFIG.MAX_IMAGES) {
            showError(`Maximum ${CONFIG.MAX_IMAGES} images allowed`);
            selectedImages = selectedImages.slice(0, CONFIG.MAX_IMAGES);
            break;
        }
    }

    updateImagePreview();
    validateForm();
}

function updateImagePreview() {
    imagePreviewContainer.innerHTML = '';

    selectedImages.forEach((file, index) => {
        const reader = new FileReader();

        reader.onload = (e) => {
            const div = document.createElement('div');
            div.className = 'image-preview';

            const img = document.createElement('img');
            img.src = e.target.result;

            const btn = document.createElement('button');
            btn.className = 'image-remove';
            btn.type = 'button';
            btn.innerHTML = 'x';
            btn.onclick = (evt) => {
                evt.preventDefault();
                selectedImages.splice(index, 1);
                updateImagePreview();
                validateForm();
            };

            div.appendChild(img);
            div.appendChild(btn);
            imagePreviewContainer.appendChild(div);
        };

        reader.readAsDataURL(file);
    });

    validateForm();
}

// ====================
// Form Validation
// ====================

function validateForm() {
    const hasLocation =
        document.getElementById('latitude').value &&
        document.getElementById('longitude').value;
    const hasImages = selectedImages.length >= CONFIG.MIN_IMAGES;

    submitBtn.disabled = !hasLocation || !hasImages;

    if (!hasImages) {
        submitBtn.title = `Upload ${CONFIG.MIN_IMAGES}-${CONFIG.MAX_IMAGES} images`;
    } else if (!hasLocation) {
        submitBtn.title = 'Enter store location';
    } else {
        submitBtn.title = 'Click to analyze store';
    }
}

// Listen for input changes
document.getElementById('latitude').addEventListener('change', validateForm);
document.getElementById('longitude').addEventListener('change', validateForm);

// ====================
// Form Submission
// ====================

async function handleFormSubmit(e) {
    e.preventDefault();

    const latitude = parseFloat(document.getElementById('latitude').value);
    const longitude = parseFloat(document.getElementById('longitude').value);
    const storeName = document.getElementById('storeName').value || 'Store';

    if (!latitude || !longitude) {
        showError('Please enter valid coordinates');
        return;
    }

    if (selectedImages.length < CONFIG.MIN_IMAGES) {
        showError(`Please upload at least ${CONFIG.MIN_IMAGES} images`);
        return;
    }

    // Show loading
    formSection.style.display = 'none';
    loadingSection.style.display = 'block';
    resultsSection.style.display = 'none';
    errorSection.style.display = 'none';

    startTime = performance.now();
    animateProgress();

    try {
        const result = await submitAnalysis(latitude, longitude, storeName);
        displayResults(result);
    } catch (error) {
        displayError(error.message);
    }
}

async function submitAnalysis(latitude, longitude, storeName) {
    const formData = new FormData();
    formData.append('latitude', latitude);
    formData.append('longitude', longitude);
    formData.append('store_name', storeName);

    selectedImages.forEach((image) => {
        formData.append('images', image);
    });

    const response = await fetch(`${CONFIG.API_BASE_URL}/api/v1/analyze`, {
        method: 'POST',
        body: formData,
        headers: {
            'Accept': 'application/json',
        },
    });

    if (!response.ok) {
        const error = await response.json();
        throw new Error(error.detail || `Analysis failed (${response.status})`);
    }

    return await response.json();
}

// ====================
// Results Display
// ====================

function displayResults(result) {
    analysisResult = result;

    const endTime = performance.now();
    const responseTime = Math.round(endTime - startTime);

    // Hide loading, show results
    loadingSection.style.display = 'none';
    resultsSection.style.display = 'block';

    // Update metrics
    updateMetrics(result);

    // Update recommendation banner
    updateRecommendationBanner(result.recommendation);

    // Update drivers
    updateDriversList(result.key_drivers);

    // Update risks
    updateRisksList(result.risk_flags);

    // Update details
    updateDetails(result);

    // Update footer
    document.getElementById('responseTime').textContent = responseTime;
    document.getElementById('analysisId').textContent = generateAnalysisId();

    // Save to session
    saveAutoSavedData(result);

    // Scroll to results
    setTimeout(() => {
        resultsSection.scrollIntoView({ behavior: 'smooth' });
    }, 100);
}

function updateMetrics(result) {
    const formatCurrency = (value) =>
        'INR ' +
        Math.round(value).toLocaleString('en-IN', {
            maximumFractionDigits: 0,
        });

    document.getElementById('dailySales').textContent =
        `${formatCurrency(result.daily_sales_range[0])} - ${formatCurrency(result.daily_sales_range[1])}`;

    document.getElementById('monthlyRevenue').textContent =
        `${formatCurrency(result.monthly_revenue_range[0])} - ${formatCurrency(result.monthly_revenue_range[1])}`;

    document.getElementById('monthlyIncome').textContent =
        `${formatCurrency(result.monthly_income_range[0])} - ${formatCurrency(result.monthly_income_range[1])}`;

    document.getElementById('confidenceScore').textContent =
        `${Math.round(result.confidence_score * 100)}%`;

    document.getElementById('resalePotential').textContent =
        `${Math.round(result.resale_potential_index)}/100`;

    document.getElementById('timeToLiquidate').textContent =
        `${result.time_to_liquidate_days[0]}-${result.time_to_liquidate_days[1]} days`;
}

function updateRecommendationBanner(recommendation) {
    const banner = document.getElementById('recommendationBanner');
    const iconMap = {
        pre_approve: 'OK:',
        verify: 'VERIFY:',
        reject: 'REJECT:',
    };
    const textMap = {
        pre_approve: 'PRE-APPROVED',
        verify: 'MANUAL VERIFICATION REQUIRED',
        reject: 'NOT RECOMMENDED',
    };

    banner.className = `recommendation-banner ${recommendation}`;
    banner.innerHTML = `${iconMap[recommendation]} ${textMap[recommendation]}`;
}

function updateDriversList(drivers) {
    const container = document.getElementById('driversContainer');
    container.innerHTML = drivers
        .map(
            (driver) => `
        <div class="driver-item ${driver.impact}">
            <div class="driver-factor">
                <strong>${driver.factor}</strong>
                <span class="impact-badge ${driver.impact}">${driver.impact}</span>
            </div>
            <p class="driver-description">${driver.description}</p>
            <small>Contribution: ${(driver.contribution * 100).toFixed(0)}%</small>
        </div>
        `
        )
        .join('');
}

function updateRisksList(risks) {
    const container = document.getElementById('risksContainer');

    if (risks.length === 0) {
        container.innerHTML =
            '<p style="text-align: center; color: var(--text-secondary); padding: 20px;">No significant risks detected.</p>';
        return;
    }

    container.innerHTML = risks
        .map(
            (risk) => `
        <div class="risk-item">
            <div class="risk-flag">
                <strong>${risk.flag.replace(/_/g, ' ').toUpperCase()}</strong>
                <span class="severity-badge ${risk.severity}">${risk.severity}</span>
            </div>
            <p class="risk-description">${risk.description}</p>
        </div>
        `
        )
        .join('');
}

function updateDetails(result) {
    const image = result.image_analysis || {};
    const location = result.location_intelligence || {};
    const percent = (value) => value === undefined ? '-' : `${Math.round(value)}%`;

    document.getElementById('sdiValue').textContent = percent(image.shelf_density_index);
    document.getElementById('skuValue').textContent = percent(image.sku_diversity_score);
    document.getElementById('conditionValue').textContent = percent(image.store_condition_score);
    document.getElementById('refillValue').textContent = percent(image.refill_signal_score);
    document.getElementById('qualityValue').textContent = percent(image.image_quality_score);
    document.getElementById('footfallValue').textContent = percent(location.footfall_index);
    document.getElementById('locationTierValue').textContent =
        location.location_tier ? capitalize(location.location_tier) : '-';
    document.getElementById('competitionValue').textContent =
        location.competition_density === undefined ? '-' : `${location.competition_density} stores`;
    document.getElementById('catchmentValue').textContent =
        location.catchment_density === undefined
            ? '-'
            : Math.round(location.catchment_density).toLocaleString('en-IN');
    document.getElementById('inconsistencyValue').textContent =
        image.inconsistency_detected ? capitalize(image.inconsistency_severity) : 'None';
}

function switchTab(tabName, activeButton) {
    // Hide all tabs
    document.querySelectorAll('.tab-content').forEach((tab) => {
        tab.classList.remove('active');
    });

    // Remove active class from all buttons
    document.querySelectorAll('.tab-btn').forEach((btn) => {
        btn.classList.remove('active');
    });

    // Show selected tab
    document.getElementById(`${tabName}-tab`).classList.add('active');

    // Add active class to clicked button
    activeButton.classList.add('active');
}

function capitalize(value) {
    return `${value.charAt(0).toUpperCase()}${value.slice(1)}`;
}

// ====================
// Export Functions
// ====================

function downloadJSON() {
    if (!analysisResult) return;

    const dataStr = JSON.stringify(analysisResult, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);

    const link = document.createElement('a');
    link.href = url;
    link.download = `kirana-analysis-${Date.now()}.json`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

function downloadReport() {
    if (!analysisResult) return;

    const html = generateReportHTML(analysisResult);
    const dataBlob = new Blob([html], { type: 'text/html' });
    const url = URL.createObjectURL(dataBlob);

    const link = document.createElement('a');
    link.href = url;
    link.download = `kirana-report-${Date.now()}.html`;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
}

function generateReportHTML(result) {
    const formatCurrency = (value) =>
        'INR ' +
        Math.round(value).toLocaleString('en-IN', {
            maximumFractionDigits: 0,
        });

    const driversHTML = result.key_drivers
        .map(
            (d) => `
        <tr>
            <td>${d.factor}</td>
            <td>${d.description}</td>
            <td>${d.impact}</td>
        </tr>
        `
        )
        .join('');

    const risksHTML = result.risk_flags
        .map(
            (r) => `
        <tr>
            <td>${r.flag}</td>
            <td>${r.description}</td>
            <td><span style="color: ${getColorForSeverity(r.severity)}">${r.severity.toUpperCase()}</span></td>
        </tr>
        `
        )
        .join('');

    return `
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <title>Kirana Analysis Report</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 20px; }
            h1 { color: #2563eb; }
            table { width: 100%; border-collapse: collapse; margin: 20px 0; }
            th, td { padding: 10px; text-align: left; border: 1px solid #ddd; }
            th { background: #f0f0f0; }
            .metric { display: inline-block; margin: 10px 20px; }
            .recommendation { padding: 15px; border-radius: 5px; margin: 20px 0; font-weight: bold; }
            .pre_approve { background: #d1fae5; color: #065f46; }
            .verify { background: #fef3c7; color: #78350f; }
            .reject { background: #fee2e2; color: #7f1d1d; }
        </style>
    </head>
    <body>
        <h1>KiranaFlow Report</h1>
        <p>Generated: ${new Date().toLocaleString()}</p>

        <div class="recommendation ${result.recommendation}">
            Recommendation: ${result.recommendation.replace(/_/g, ' ').toUpperCase()}
        </div>

        <h2>Financial Estimates</h2>
        <div class="metric">
            <strong>Daily Sales:</strong><br>
            ${formatCurrency(result.daily_sales_range[0])} - ${formatCurrency(result.daily_sales_range[1])}
        </div>
        <div class="metric">
            <strong>Monthly Revenue:</strong><br>
            ${formatCurrency(result.monthly_revenue_range[0])} - ${formatCurrency(result.monthly_revenue_range[1])}
        </div>
        <div class="metric">
            <strong>Monthly Income:</strong><br>
            ${formatCurrency(result.monthly_income_range[0])} - ${formatCurrency(result.monthly_income_range[1])}
        </div>
        <div class="metric">
            <strong>Confidence Score:</strong><br>
            ${Math.round(result.confidence_score * 100)}%
        </div>

        <h2>Key Drivers</h2>
        <table>
            <tr><th>Factor</th><th>Description</th><th>Impact</th></tr>
            ${driversHTML}
        </table>

        <h2>Risk Flags</h2>
        ${result.risk_flags.length === 0
        ? '<p>No significant risks detected.</p>'
        : `<table>
            <tr><th>Flag</th><th>Description</th><th>Severity</th></tr>
            ${risksHTML}
        </table>`
    }

        <hr>
        <p style="color: #666; font-size: 0.9em;">
            Generated by KiranaFlow | Analysis ID: ${generateAnalysisId()}
        </p>
    </body>
    </html>
    `;
}

function getColorForSeverity(severity) {
    const colors = {
        low: '#3b82f6',
        medium: '#f59e0b',
        high: '#ef4444',
        critical: '#7f0000',
    };
    return colors[severity] || '#666';
}

// ====================
// Error Handling
// ====================

function displayError(message) {
    loadingSection.style.display = 'none';
    errorSection.style.display = 'block';
    document.getElementById('errorMessage').textContent =
        message || 'An error occurred during analysis. Please try again.';
}

function showError(message) {
    console.error(message);
    // Show temporary toast
    const toast = document.createElement('div');
    toast.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        background: #ef4444;
        color: white;
        padding: 15px 20px;
        border-radius: 6px;
        box-shadow: 0 10px 15px rgba(0,0,0,0.2);
        z-index: 1000;
        animation: slideIn 0.3s;
    `;
    toast.textContent = message;
    document.body.appendChild(toast);

    setTimeout(() => {
        toast.remove();
    }, 3000);
}

// ====================
// Utility Functions
// ====================

function generateAnalysisId() {
    return 'KIRANA-' + Date.now().toString(36).toUpperCase();
}

function animateProgress() {
    let progress = 0;
    const interval = setInterval(() => {
        progress += Math.random() * 30;
        if (progress > 90) progress = 90;
        progressFill.style.width = progress + '%';

        if (progress >= 90) {
            clearInterval(interval);
        }
    }, 200);
}

function loadAutoSavedData() {
    const saved = sessionStorage.getItem('analysisData');
    if (saved) {
        try {
            const data = JSON.parse(saved);
            document.getElementById('latitude').value = data.latitude || '';
            document.getElementById('longitude').value = data.longitude || '';
            document.getElementById('storeName').value = data.storeName || '';
        } catch (e) {
            console.log('Could not load saved data');
        }
    }
}

function saveAutoSavedData(result) {
    try {
        sessionStorage.setItem('analysisData', JSON.stringify(result));
    } catch (e) {
        console.log('Could not save data');
    }
}

// Health check on load
async function checkAPIHealth() {
    try {
        const response = await fetch(`${CONFIG.API_BASE_URL}/health`);
        if (response.ok) {
            console.log('API is healthy');
        }
    } catch (error) {
        console.warn('API health check failed:', error);
    }
}

checkAPIHealth();
