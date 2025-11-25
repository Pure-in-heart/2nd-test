// ELIDZ Skills Portal - Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    initializeComponents();
    setupEventListeners();
    checkSession();
});

function initializeComponents() {
    // Initialize tooltips
    const tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    tooltips.forEach(tooltip => new bootstrap.Tooltip(tooltip));
    
    // Initialize popovers
    const popovers = document.querySelectorAll('[data-bs-toggle="popover"]');
    popovers.forEach(popover => new bootstrap.Popover(popover));
    
    // Initialize form validation
    initializeFormValidation();
}

function setupEventListeners() {
    // Password strength indicator
    const passwordInputs = document.querySelectorAll('input[type="password"]');
    passwordInputs.forEach(input => {
        input.addEventListener('input', function() {
            checkPasswordStrength(this.value);
        });
    });
    
    // File upload preview
    const fileInputs = document.querySelectorAll('input[type="file"]');
    fileInputs.forEach(input => {
        input.addEventListener('change', function() {
            previewFile(this);
        });
    });
    
    // Auto-save forms
    const autoSaveForms = document.querySelectorAll('form[data-autosave]');
    autoSaveForms.forEach(form => {
        form.addEventListener('input', debounce(() => {
            autoSaveForm(form);
        }, 1000));
    });
}

function checkSession() {
    // Check if user session is about to expire
    const sessionWarningTime = 5 * 60 * 1000; // 5 minutes
    setTimeout(() => {
        showSessionWarning();
    }, sessionWarningTime);
}

function showSessionWarning() {
    if (!document.querySelector('.session-warning')) {
        const warning = document.createElement('div');
        warning.className = 'alert alert-warning session-warning alert-dismissible fade show';
        warning.innerHTML = `
            <i class="fas fa-clock me-2"></i>
            Your session will expire in 5 minutes. 
            <a href="#" onclick="extendSession()" class="alert-link">Click here</a> to extend your session.
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `;
        document.querySelector('.container-fluid').prepend(warning);
    }
}

function extendSession() {
    // In a real application, this would make an API call to extend the session
    fetch('/extend-session', { method: 'POST' })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                const alert = document.querySelector('.session-warning');
                if (alert) {
                    alert.remove();
                }
                showToast('Session extended successfully!', 'success');
            }
        })
        .catch(error => {
            console.error('Error extending session:', error);
            showToast('Error extending session', 'error');
        });
}

function checkPasswordStrength(password) {
    const strengthIndicator = document.getElementById('password-strength');
    if (!strengthIndicator) return;
    
    let strength = 0;
    let feedback = [];
    
    // Length check
    if (password.length >= 8) strength++;
    else feedback.push('At least 8 characters');
    
    // Lowercase check
    if (/[a-z]/.test(password)) strength++;
    else feedback.push('Lowercase letters');
    
    // Uppercase check
    if (/[A-Z]/.test(password)) strength++;
    else feedback.push('Uppercase letters');
    
    // Number check
    if (/[0-9]/.test(password)) strength++;
    else feedback.push('Numbers');
    
    // Special character check
    if (/[^A-Za-z0-9]/.test(password)) strength++;
    else feedback.push('Special characters');
    
    // Update UI
    const strengthClasses = ['bg-danger', 'bg-warning', 'bg-info', 'bg-success', 'bg-success'];
    const strengthText = ['Very Weak', 'Weak', 'Good', 'Strong', 'Very Strong'];
    
    strengthIndicator.className = `progress-bar ${strengthClasses[strength]}`;
    strengthIndicator.style.width = `${(strength / 5) * 100}%`;
    strengthIndicator.textContent = strengthText[strength];
    
    // Update feedback
    const feedbackElement = document.getElementById('password-feedback');
    if (feedbackElement) {
        if (feedback.length > 0) {
            feedbackElement.innerHTML = `Needs: ${feedback.join(', ')}`;
            feedbackElement.className = 'form-text text-danger';
        } else {
            feedbackElement.innerHTML = 'Strong password!';
            feedbackElement.className = 'form-text text-success';
        }
    }
}

function previewFile(input) {
    if (input.files && input.files[0]) {
        const file = input.files[0];
        const previewId = input.id + '-preview';
        let preview = document.getElementById(previewId);
        
        if (!preview) {
            preview = document.createElement('div');
            preview.id = previewId;
            preview.className = 'file-preview mt-2';
            input.parentNode.appendChild(preview);
        }
        
        if (file.type.startsWith('image/')) {
            const reader = new FileReader();
            reader.onload = function(e) {
                preview.innerHTML = `<img src="${e.target.result}" class="img-thumbnail" style="max-height: 150px;">`;
            };
            reader.readAsDataURL(file);
        } else {
            preview.innerHTML = `
                <div class="alert alert-info">
                    <i class="fas fa-file me-2"></i>
                    ${file.name} (${(file.size / 1024 / 1024).toFixed(2)} MB)
                </div>
            `;
        }
    }
}

function autoSaveForm(form) {
    const formData = new FormData(form);
    const data = Object.fromEntries(formData);
    
    // Save to localStorage
    const formId = form.id || 'autosave-form';
    localStorage.setItem(`autosave_${formId}`, JSON.stringify(data));
    
    // Show save indicator
    showAutoSaveIndicator();
}

function loadAutoSavedData(formId) {
    const saved = localStorage.getItem(`autosave_${formId}`);
    if (saved) {
        const data = JSON.parse(saved);
        Object.keys(data).forEach(key => {
            const input = document.querySelector(`[name="${key}"]`);
            if (input && input.type !== 'password') {
                input.value = data[key];
            }
        });
        
        showToast('Auto-saved data restored', 'info');
    }
}

function clearAutoSavedData(formId) {
    localStorage.removeItem(`autosave_${formId}`);
}

function showAutoSaveIndicator() {
    let indicator = document.querySelector('.autosave-indicator');
    if (!indicator) {
        indicator = document.createElement('div');
        indicator.className = 'autosave-indicator position-fixed bottom-0 end-0 m-3';
        document.body.appendChild(indicator);
    }
    
    indicator.innerHTML = `
        <div class="alert alert-success alert-dismissible fade show">
            <i class="fas fa-save me-2"></i>Progress saved
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `;
    
    setTimeout(() => {
        const alert = indicator.querySelector('.alert');
        if (alert) {
            bootstrap.Alert.getInstance(alert).close();
        }
    }, 3000);
}

function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container');
    if (!toastContainer) {
        const container = document.createElement('div');
        container.id = 'toast-container';
        container.className = 'toast-container position-fixed top-0 end-0 p-3';
        document.body.appendChild(container);
    }
    
    const toastId = 'toast-' + Date.now();
    const toast = document.createElement('div');
    toast.id = toastId;
    toast.className = `toast align-items-center text-bg-${type} border-0`;
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">
                ${message}
            </div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    document.getElementById('toast-container').appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    toast.addEventListener('hidden.bs.toast', () => {
        toast.remove();
    });
}

function initializeFormValidation() {
    // Custom validation for file types
    const fileInputs = document.querySelectorAll('input[type="file"][accept]');
    fileInputs.forEach(input => {
        input.addEventListener('change', function() {
            const file = this.files[0];
            if (file) {
                const acceptedTypes = this.accept.split(',').map(type => type.trim());
                const fileExtension = '.' + file.name.split('.').pop().toLowerCase();
                
                if (!acceptedTypes.some(type => {
                    if (type.startsWith('.')) {
                        return type.toLowerCase() === fileExtension;
                    }
                    return file.type.match(type.replace('*', '.*'));
                })) {
                    this.setCustomValidity('Please select a valid file type.');
                    this.reportValidity();
                    this.value = '';
                } else {
                    this.setCustomValidity('');
                }
            }
        });
    });
}

// Utility functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showToast('Copied to clipboard!', 'success');
    }).catch(err => {
        console.error('Failed to copy: ', err);
        showToast('Failed to copy to clipboard', 'error');
    });
}

// Export functions for global use
window.copyToClipboard = copyToClipboard;
window.showToast = showToast;
window.formatFileSize = formatFileSize;