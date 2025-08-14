// License Lock - Client-side JavaScript

// Document ready
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // File upload preview
    const fileInput = document.getElementById('file');
    if (fileInput) {
        fileInput.addEventListener('change', function(e) {
            const file = e.target.files[0];
            if (file) {
                displayFileInfo(file);
                validateFileSize(file);
            }
        });
    }

    // Form validation
    const forms = document.querySelectorAll('form');
    forms.forEach(function(form) {
        form.addEventListener('submit', function(e) {
            if (!form.checkValidity()) {
                e.preventDefault();
                e.stopPropagation();
            } else if (form.enctype === 'multipart/form-data') {
                showUploadProgress();
            }
            form.classList.add('was-validated');
        });
    });

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            if (alert.parentNode) {
                const bsAlert = new bootstrap.Alert(alert);
                bsAlert.close();
            }
        }, 5000);
    });

    // Table search functionality
    initializeTableSearch();

    // Download progress tracking
    trackDownloadProgress();
});

// File information display
function displayFileInfo(file) {
    const fileSize = formatFileSize(file.size);
    const fileType = getFileType(file.name);
    
    // Create or update file info display
    let fileInfo = document.getElementById('file-info');
    if (!fileInfo) {
        fileInfo = document.createElement('div');
        fileInfo.id = 'file-info';
        fileInfo.className = 'mt-2 p-3 bg-secondary rounded';
        document.getElementById('file').parentNode.appendChild(fileInfo);
    }
    
    fileInfo.innerHTML = `
        <div class="d-flex align-items-center">
            <i class="bi bi-${getFileIcon(fileType)} text-primary me-2"></i>
            <div>
                <strong>${file.name}</strong><br>
                <small class="text-muted">${fileSize} • ${fileType.toUpperCase()}</small>
            </div>
        </div>
    `;
}

// File size validation
function validateFileSize(file) {
    const maxSize = 500 * 1024 * 1024; // 500MB
    if (file.size > maxSize) {
        showAlert('File size exceeds 500MB limit. Please choose a smaller file.', 'danger');
        document.getElementById('file').value = '';
        const fileInfo = document.getElementById('file-info');
        if (fileInfo) fileInfo.remove();
    }
}

// Get file type from filename
function getFileType(filename) {
    const ext = filename.split('.').pop().toLowerCase();
    if (ext === 'pdf') return 'pdf';
    if (['png', 'jpg', 'jpeg', 'gif', 'bmp'].includes(ext)) return 'image';
    if (['mp4', 'avi', 'mov', 'mkv', 'wmv'].includes(ext)) return 'video';
    return 'unknown';
}

// Get appropriate icon for file type
function getFileIcon(fileType) {
    switch(fileType) {
        case 'pdf': return 'file-earmark-pdf';
        case 'image': return 'image';
        case 'video': return 'play-circle';
        default: return 'file-earmark';
    }
}

// Format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

// Show upload progress
function showUploadProgress() {
    const submitBtn = document.querySelector('button[type="submit"]');
    if (submitBtn) {
        submitBtn.innerHTML = `
            <span class="spinner-border spinner-border-sm me-2" role="status"></span>
            Processing...
        `;
        submitBtn.disabled = true;
    }
}

// Show alert message
function showAlert(message, type = 'info') {
    const alertContainer = document.querySelector('.container');
    const alert = document.createElement('div');
    alert.className = `alert alert-${type} alert-dismissible fade show mt-3`;
    alert.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    // Insert after navigation
    const nav = document.querySelector('nav');
    if (nav && nav.nextSibling) {
        nav.parentNode.insertBefore(alert, nav.nextSibling);
    } else {
        alertContainer.insertBefore(alert, alertContainer.firstChild);
    }
    
    // Auto-hide after 5 seconds
    setTimeout(function() {
        if (alert.parentNode) {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }
    }, 5000);
}

// Table search functionality
function initializeTableSearch() {
    const searchInput = document.getElementById('table-search');
    const table = document.querySelector('.table');
    
    if (searchInput && table) {
        searchInput.addEventListener('input', function(e) {
            const searchTerm = e.target.value.toLowerCase();
            const rows = table.querySelectorAll('tbody tr');
            
            rows.forEach(function(row) {
                const text = row.textContent.toLowerCase();
                if (text.includes(searchTerm)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        });
    }
}

// Copy link functionality
function copyLink() {
    const linkInput = document.getElementById('downloadLink');
    if (!linkInput) return;
    
    linkInput.select();
    linkInput.setSelectionRange(0, 99999); // For mobile devices
    
    navigator.clipboard.writeText(linkInput.value).then(function() {
        showAlert('Download link copied to clipboard!', 'success');
    }).catch(function() {
        // Fallback for older browsers
        try {
            document.execCommand('copy');
            showAlert('Download link copied to clipboard!', 'success');
        } catch (err) {
            showAlert('Failed to copy link. Please copy manually.', 'warning');
        }
    });
}

// Download progress tracking
function trackDownloadProgress() {
    // This could be enhanced to show real-time download progress
    // For now, it's a placeholder for future enhancements
    const downloadLinks = document.querySelectorAll('a[href*="/download/"]');
    downloadLinks.forEach(function(link) {
        link.addEventListener('click', function() {
            // Could implement download tracking here
            console.log('Download initiated:', link.href);
        });
    });
}

// Confirm dangerous actions
function confirmAction(message) {
    return confirm(message || 'Are you sure you want to perform this action?');
}

// Update download count in real-time (if needed)
function updateDownloadCount(licenseId) {
    // This could fetch updated download count via AJAX
    // Implementation would depend on adding API endpoints
    console.log('Update download count for license:', licenseId);
}

// Form auto-save (for longer forms)
function initializeAutoSave() {
    const forms = document.querySelectorAll('form[data-autosave]');
    forms.forEach(function(form) {
        const inputs = form.querySelectorAll('input, textarea, select');
        inputs.forEach(function(input) {
            input.addEventListener('input', function() {
                saveFormData(form);
            });
        });
        
        // Load saved data on page load
        loadFormData(form);
    });
}

function saveFormData(form) {
    const formData = new FormData(form);
    const data = {};
    for (let [key, value] of formData.entries()) {
        data[key] = value;
    }
    localStorage.setItem('form_' + form.id, JSON.stringify(data));
}

function loadFormData(form) {
    const savedData = localStorage.getItem('form_' + form.id);
    if (savedData) {
        const data = JSON.parse(savedData);
        for (let [key, value] of Object.entries(data)) {
            const input = form.querySelector(`[name="${key}"]`);
            if (input && input.type !== 'file') {
                input.value = value;
            }
        }
    }
}

// Clear form data when form is successfully submitted
function clearSavedFormData(formId) {
    localStorage.removeItem('form_' + formId);
}

// Initialize all features
function init() {
    initializeAutoSave();
}

// Call init when DOM is loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
