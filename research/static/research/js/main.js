// Main JavaScript for TechMedFetch

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function(alert) {
        setTimeout(function() {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth'
                });
            }
        });
    });

    // Form validation feedback
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Search form enhancements
    const searchForm = document.getElementById('searchForm');
    if (searchForm) {
        // Add loading state to search button
        searchForm.addEventListener('submit', function() {
            const submitBtn = searchForm.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Searching...';
            }
        });

        // Date range validation
        const dateFromInput = document.querySelector('#id_date_from');
        const dateToInput = document.querySelector('#id_date_to');
        
        if (dateFromInput && dateToInput) {
            function validateDateRange() {
                const dateFrom = new Date(dateFromInput.value);
                const dateTo = new Date(dateToInput.value);
                
                if (dateFrom && dateTo && dateFrom > dateTo) {
                    dateToInput.setCustomValidity('End date must be after start date');
                } else {
                    dateToInput.setCustomValidity('');
                }
            }
            
            dateFromInput.addEventListener('change', validateDateRange);
            dateToInput.addEventListener('change', validateDateRange);
        }
    }

    // Paper card interactions
    const paperCards = document.querySelectorAll('.paper-card');
    paperCards.forEach(card => {
        // Add click-to-expand functionality
        const expandBtn = card.querySelector('[data-bs-toggle="collapse"]');
        if (expandBtn) {
            const target = expandBtn.getAttribute('data-bs-target');
            const collapseElement = document.querySelector(target);
            
            if (collapseElement) {
                collapseElement.addEventListener('shown.bs.collapse', function() {
                    expandBtn.innerHTML = '<i class="fas fa-eye-slash me-1"></i>Hide Abstract';
                });
                
                collapseElement.addEventListener('hidden.bs.collapse', function() {
                    expandBtn.innerHTML = '<i class="fas fa-eye me-1"></i>View Abstract';
                });
            }
        }
    });

    // Export functionality with progress indication
    const exportButtons = document.querySelectorAll('a[href*="/export/"]');
    exportButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const originalText = this.innerHTML;
            this.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Exporting...';
            
            setTimeout(() => {
                this.innerHTML = originalText;
            }, 3000);
        });
    });
});

// Utility functions
function showAlert(message, type = 'info') {
    const alertContainer = document.createElement('div');
    alertContainer.className = `alert alert-${type} alert-dismissible fade show`;
    alertContainer.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const main = document.querySelector('main');
    if (main) {
        main.insertBefore(alertContainer, main.firstChild);
        
        // Auto-hide after 5 seconds
        setTimeout(() => {
            if (alertContainer.parentNode) {
                const bsAlert = new bootstrap.Alert(alertContainer);
                bsAlert.close();
            }
        }, 5000);
    }
}

function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showAlert('Copied to clipboard!', 'success');
    }).catch(err => {
        showAlert('Failed to copy to clipboard', 'danger');
    });
}

// Performance monitoring
if ('performance' in window) {
    window.addEventListener('load', function() {
        setTimeout(function() {
            const perfData = performance.getEntriesByType('navigation')[0];
            if (perfData) {
                console.log('Page load time:', perfData.loadEventEnd - perfData.loadEventStart, 'ms');
            }
        }, 0);
    });
}
