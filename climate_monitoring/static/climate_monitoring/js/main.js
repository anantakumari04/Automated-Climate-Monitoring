// Smart Agriculture - Climate Monitoring System JavaScript

// Global variables
let refreshInterval;
let isRefreshing = false;

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

// Initialize application
function initializeApp() {
    // Initialize tooltips
    initializeTooltips();
    
    // Initialize auto-refresh if on dashboard
    if (window.location.pathname.includes('dashboard')) {
        initializeAutoRefresh();
    }
    
    // Initialize form enhancements
    initializeFormEnhancements();
    
    // Initialize animations
    initializeAnimations();
}

// Initialize Bootstrap tooltips
function initializeTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Initialize auto-refresh functionality
function initializeAutoRefresh() {
    // Refresh data every 5 minutes (300000 ms)
    refreshInterval = setInterval(function() {
        if (!isRefreshing) {
            refreshDashboardData();
        }
    }, 300000);
    
    // Add manual refresh button functionality
    const refreshBtn = document.querySelector('[onclick="refreshData()"]');
    if (refreshBtn) {
        refreshBtn.addEventListener('click', function(e) {
            e.preventDefault();
            refreshDashboardData();
        });
    }
}

// Refresh dashboard data
function refreshDashboardData() {
    if (isRefreshing) return;
    
    isRefreshing = true;
    const refreshBtn = document.querySelector('[onclick="refreshData()"]');
    
    if (refreshBtn) {
        const originalText = refreshBtn.innerHTML;
        refreshBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Refreshing...';
        refreshBtn.disabled = true;
    }
    
    // Fetch latest data
    fetch('/api/latest-data/')
        .then(response => response.json())
        .then(data => {
            updateDashboardCards(data);
            showNotification('Data refreshed successfully!', 'success');
        })
        .catch(error => {
            console.error('Error refreshing data:', error);
            showNotification('Failed to refresh data', 'error');
        })
        .finally(() => {
            isRefreshing = false;
            if (refreshBtn) {
                refreshBtn.innerHTML = '<i class="fas fa-sync-alt me-1"></i>Refresh';
                refreshBtn.disabled = false;
            }
        });
}

// Update dashboard cards with new data
function updateDashboardCards(data) {
    // Update temperature card
    const tempCard = document.querySelector('.climate-card .temperature');
    if (tempCard) {
        const tempValue = tempCard.querySelector('.climate-value');
        if (tempValue) {
            tempValue.textContent = data.temperature + '°C';
        }
    }
    
    // Update humidity card
    const humidityCard = document.querySelector('.climate-card .humidity');
    if (humidityCard) {
        const humidityValue = humidityCard.querySelector('.climate-value');
        if (humidityValue) {
            humidityValue.textContent = data.humidity + '%';
        }
    }
    
    // Update soil moisture card
    const soilCard = document.querySelector('.climate-card .soil');
    if (soilCard) {
        const soilValue = soilCard.querySelector('.climate-value');
        if (soilValue) {
            soilValue.textContent = data.soil_moisture + '%';
        }
    }
    
    // Update air quality card
    const airCard = document.querySelector('.climate-card .air');
    if (airCard) {
        const airValue = airCard.querySelector('.climate-value');
        if (airValue) {
            airValue.textContent = data.air_quality;
        }
    }
    
    // Add fade-in animation
    document.querySelectorAll('.climate-card').forEach(card => {
        card.classList.add('fade-in');
    });
}

// Initialize form enhancements
function initializeFormEnhancements() {
    // Add real-time validation
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        const inputs = form.querySelectorAll('input, select, textarea');
        inputs.forEach(input => {
            input.addEventListener('blur', function() {
                validateField(this);
            });
            
            input.addEventListener('input', function() {
                clearFieldError(this);
            });
        });
    });
    
    // Add form submission loading states
    forms.forEach(form => {
        form.addEventListener('submit', function() {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                const originalText = submitBtn.innerHTML;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
                submitBtn.disabled = true;
                
                // Re-enable after 5 seconds as fallback
                setTimeout(() => {
                    submitBtn.innerHTML = originalText;
                    submitBtn.disabled = false;
                }, 5000);
            }
        });
    });
}

// Validate individual field
function validateField(field) {
    const value = field.value.trim();
    const fieldName = field.name;
    let isValid = true;
    let errorMessage = '';
    
    // Required field validation
    if (field.hasAttribute('required') && !value) {
        isValid = false;
        errorMessage = 'This field is required';
    }
    
    // Specific field validations
    switch (fieldName) {
        case 'temperature':
            if (value && (isNaN(value) || value < -50 || value > 60)) {
                isValid = false;
                errorMessage = 'Temperature must be between -50°C and 60°C';
            }
            break;
        case 'humidity':
            if (value && (isNaN(value) || value < 0 || value > 100)) {
                isValid = false;
                errorMessage = 'Humidity must be between 0% and 100%';
            }
            break;
        case 'soil_moisture':
            if (value && (isNaN(value) || value < 0 || value > 100)) {
                isValid = false;
                errorMessage = 'Soil moisture must be between 0% and 100%';
            }
            break;
        case 'email':
            if (value && !isValidEmail(value)) {
                isValid = false;
                errorMessage = 'Please enter a valid email address';
            }
            break;
    }
    
    if (!isValid) {
        showFieldError(field, errorMessage);
    } else {
        clearFieldError(field);
    }
    
    return isValid;
}

// Show field error
function showFieldError(field, message) {
    clearFieldError(field);
    
    const errorDiv = document.createElement('div');
    errorDiv.className = 'field-error text-danger mt-1';
    errorDiv.textContent = message;
    
    field.parentNode.appendChild(errorDiv);
    field.classList.add('is-invalid');
}

// Clear field error
function clearFieldError(field) {
    const errorDiv = field.parentNode.querySelector('.field-error');
    if (errorDiv) {
        errorDiv.remove();
    }
    field.classList.remove('is-invalid');
}

// Validate email format
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

// Initialize animations
function initializeAnimations() {
    // Add fade-in animation to cards on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };
    
    const observer = new IntersectionObserver(function(entries) {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in');
            }
        });
    }, observerOptions);
    
    // Observe all cards
    document.querySelectorAll('.card, .climate-card, .feature-card').forEach(card => {
        observer.observe(card);
    });
}

// Show notification
function showNotification(message, type = 'info') {
    // Remove existing notifications
    const existingNotifications = document.querySelectorAll('.custom-notification');
    existingNotifications.forEach(notification => notification.remove());
    
    // Create notification element
    const notification = document.createElement('div');
    notification.className = `custom-notification alert alert-${type} alert-dismissible fade show`;
    notification.style.cssText = `
        position: fixed;
        top: 20px;
        right: 20px;
        z-index: 9999;
        min-width: 300px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    `;
    
    const iconClass = {
        'success': 'fas fa-check-circle',
        'error': 'fas fa-exclamation-triangle',
        'warning': 'fas fa-exclamation-circle',
        'info': 'fas fa-info-circle'
    }[type] || 'fas fa-info-circle';
    
    notification.innerHTML = `
        <i class="${iconClass} me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

// Utility function to format numbers
function formatNumber(num, decimals = 1) {
    return parseFloat(num).toFixed(decimals);
}

// Utility function to get status color
function getStatusColor(value, type) {
    switch (type) {
        case 'temperature':
            if (value > 35) return 'danger';
            if (value > 25) return 'warning';
            return 'success';
        case 'humidity':
            if (value > 80 || value < 20) return 'danger';
            if (value > 60 || value < 40) return 'warning';
            return 'success';
        case 'soil_moisture':
            if (value < 20 || value > 80) return 'danger';
            if (value < 40 || value > 60) return 'warning';
            return 'success';
        default:
            return 'secondary';
    }
}

// Utility function to debounce function calls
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

// Initialize data tables if present
function initializeDataTables() {
    const tables = document.querySelectorAll('.table');
    tables.forEach(table => {
        // Add sorting functionality
        const headers = table.querySelectorAll('thead th');
        headers.forEach((header, index) => {
            if (header.textContent.trim()) {
                header.style.cursor = 'pointer';
                header.addEventListener('click', function() {
                    sortTable(table, index);
                });
            }
        });
    });
}

// Sort table by column
function sortTable(table, columnIndex) {
    const tbody = table.querySelector('tbody');
    const rows = Array.from(tbody.querySelectorAll('tr'));
    
    const isAscending = table.getAttribute('data-sort-direction') !== 'asc';
    
    rows.sort((a, b) => {
        const aValue = a.cells[columnIndex].textContent.trim();
        const bValue = b.cells[columnIndex].textContent.trim();
        
        // Try to parse as numbers
        const aNum = parseFloat(aValue);
        const bNum = parseFloat(bValue);
        
        if (!isNaN(aNum) && !isNaN(bNum)) {
            return isAscending ? aNum - bNum : bNum - aNum;
        }
        
        // String comparison
        return isAscending ? aValue.localeCompare(bValue) : bValue.localeCompare(aValue);
    });
    
    // Clear tbody and re-append sorted rows
    tbody.innerHTML = '';
    rows.forEach(row => tbody.appendChild(row));
    
    // Update sort direction
    table.setAttribute('data-sort-direction', isAscending ? 'asc' : 'desc');
}

// Initialize search functionality
function initializeSearch() {
    const searchInputs = document.querySelectorAll('input[type="search"]');
    searchInputs.forEach(input => {
        const debouncedSearch = debounce(function() {
            performSearch(input.value, input.dataset.target);
        }, 300);
        
        input.addEventListener('input', debouncedSearch);
    });
}

// Perform search
function performSearch(query, targetSelector) {
    const target = document.querySelector(targetSelector);
    if (!target) return;
    
    const rows = target.querySelectorAll('tbody tr');
    const lowerQuery = query.toLowerCase();
    
    rows.forEach(row => {
        const text = row.textContent.toLowerCase();
        const isVisible = text.includes(lowerQuery);
        row.style.display = isVisible ? '' : 'none';
    });
}

// Export functions for global use
window.SmartAgriculture = {
    refreshDashboardData,
    showNotification,
    formatNumber,
    getStatusColor
};
