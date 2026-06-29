/**
 * Face Attendance System - Main JavaScript
 * Handles dark mode, sidebar, toasts, modals, and AJAX helpers.
 */

document.addEventListener('DOMContentLoaded', () => {
    initDarkMode();
    initSidebar();
    initAlertDismiss();
});

/* ---- Dark Mode ---- */
function initDarkMode() {
    const toggle = document.getElementById('darkModeToggle');
    if (!toggle) return;

    // Load saved theme
    const saved = localStorage.getItem('theme') || 'light';
    document.documentElement.setAttribute('data-theme', saved);
    updateDarkModeIcon(saved);

    toggle.addEventListener('click', () => {
        const current = document.documentElement.getAttribute('data-theme');
        const next = current === 'dark' ? 'light' : 'dark';
        document.documentElement.setAttribute('data-theme', next);
        localStorage.setItem('theme', next);
        updateDarkModeIcon(next);
    });
}

function updateDarkModeIcon(theme) {
    const toggle = document.getElementById('darkModeToggle');
    if (!toggle) return;
    const icon = toggle.querySelector('i');
    icon.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-fill';
}

/* ---- Sidebar Toggle ---- */
function initSidebar() {
    const toggle = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('sidebar');
    if (!toggle || !sidebar) return;

    toggle.addEventListener('click', () => {
        sidebar.classList.toggle('show');
    });

    // Close on outside click (mobile)
    document.addEventListener('click', (e) => {
        if (window.innerWidth <= 992 &&
            !sidebar.contains(e.target) &&
            !toggle.contains(e.target)) {
            sidebar.classList.remove('show');
        }
    });
}

/* ---- Auto-dismiss Alerts ---- */
function initAlertDismiss() {
    document.querySelectorAll('.alert-toast').forEach(alert => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            if (bsAlert) bsAlert.close();
        }, 5000);
    });
}

/* ---- Toast Notification ---- */
function showToast(message, type = 'info') {
    const wrapper = document.querySelector('.content-wrapper');
    if (!wrapper) return;

    const icons = {
        success: 'check-circle',
        error: 'exclamation-circle',
        warning: 'exclamation-triangle',
        info: 'info-circle'
    };

    const alertClass = type === 'error' ? 'danger' : type;

    const div = document.createElement('div');
    div.className = `alert alert-${alertClass} alert-dismissible fade show alert-toast`;
    div.innerHTML = `
        <i class="bi bi-${icons[type] || 'info-circle'} me-2"></i>
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    wrapper.insertBefore(div, wrapper.firstChild);
    setTimeout(() => {
        const bsAlert = bootstrap.Alert.getOrCreateInstance(div);
        if (bsAlert) bsAlert.close();
    }, 5000);
}

/* ---- Confirm Delete ---- */
function confirmDelete(formId, name) {
    const modal = document.getElementById('deleteModal');
    if (modal) {
        const nameSpan = modal.querySelector('.delete-name');
        if (nameSpan) nameSpan.textContent = name;

        const confirmBtn = modal.querySelector('.confirm-delete-btn');
        if (confirmBtn) {
            confirmBtn.onclick = () => {
                document.getElementById(formId).submit();
            };
        }

        const bsModal = new bootstrap.Modal(modal);
        bsModal.show();
    } else {
        if (confirm(`Are you sure you want to delete "${name}"? This action cannot be undone.`)) {
            document.getElementById(formId).submit();
        }
    }
}

/* ---- Fetch Helper ---- */
async function fetchJSON(url) {
    try {
        const res = await fetch(url);
        if (!res.ok) throw new Error(`HTTP ${res.status}`);
        return await res.json();
    } catch (err) {
        console.error('Fetch error:', err);
        return null;
    }
}
