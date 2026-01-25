/**
 * RapidChain Wallet - UI Components
 * Toast notifications, modals, loading states
 */

// ==================== TOAST NOTIFICATIONS ====================

/**
 * Show a toast notification
 * @param {string} message - Message to display
 * @param {string} type - Type: 'success', 'error', 'warning', 'info'
 * @param {number} duration - Duration in ms (default 4000)
 */
function showToast(message, type = "info", duration = 4000) {
	const container = document.getElementById("toast-container")

	const icons = {
		success: "✓",
		error: "✕",
		warning: "⚠",
		info: "ℹ",
	}

	const toast = document.createElement("div")
	toast.className = `toast toast-${type}`
	toast.innerHTML = `
        <span class="toast-icon">${icons[type]}</span>
        <div class="toast-content">
            <div class="toast-message">${message}</div>
        </div>
        <button class="toast-close" onclick="this.parentElement.remove()">×</button>
    `

	container.appendChild(toast)

	// Auto remove
	setTimeout(() => {
		toast.classList.add("exit")
		setTimeout(() => toast.remove(), 300)
	}, duration)
}

// Convenience methods
function toastSuccess(message) {
	showToast(message, "success")
}
function toastError(message) {
	showToast(message, "error", 6000)
}
function toastWarning(message) {
	showToast(message, "warning")
}
function toastInfo(message) {
	showToast(message, "info")
}

// ==================== MODALS ====================

/**
 * Open a modal by ID
 */
function openModal(modalId) {
	const modal = document.getElementById(modalId)
	if (modal) {
		modal.classList.add("active")
		document.body.style.overflow = "hidden"
	}
}

/**
 * Close a modal by ID
 */
function closeModal(modalId) {
	const modal = document.getElementById(modalId)
	if (modal) {
		modal.classList.remove("active")
		document.body.style.overflow = ""
	}
}

/**
 * Close all open modals
 */
function closeAllModals() {
	document.querySelectorAll(".modal.active").forEach((modal) => {
		modal.classList.remove("active")
	})
	document.body.style.overflow = ""
}

// ==================== LOADING OVERLAY ====================

/**
 * Show loading overlay with optional message
 */
function showLoading(message = "Loading...") {
	const overlay = document.getElementById("loading-overlay")
	const text = overlay.querySelector(".loader-text")
	if (text) text.textContent = message
	overlay.classList.add("active")
}

/**
 * Hide loading overlay
 */
function hideLoading() {
	const overlay = document.getElementById("loading-overlay")
	overlay.classList.remove("active")
}

// ==================== UTILITY FUNCTIONS ====================

/**
 * Copy text to clipboard
 */
async function copyToClipboard(text) {
	try {
		await navigator.clipboard.writeText(text)
		toastSuccess("Copied to clipboard!")
	} catch (err) {
		// Fallback for older browsers
		const textarea = document.createElement("textarea")
		textarea.value = text
		document.body.appendChild(textarea)
		textarea.select()
		document.execCommand("copy")
		document.body.removeChild(textarea)
		toastSuccess("Copied to clipboard!")
	}
}

/**
 * Format address for display (truncate middle)
 */
function formatAddress(address, startChars = 8, endChars = 6) {
	if (!address || address.length < startChars + endChars) return address
	return `${address.slice(0, startChars)}...${address.slice(-endChars)}`
}

/**
 * Format number with commas
 */
function formatNumber(num, decimals = 2) {
	if (num === undefined || num === null) return "0"
	return Number(num).toLocaleString(undefined, {
		minimumFractionDigits: decimals,
		maximumFractionDigits: decimals,
	})
}

/**
 * Format timestamp to readable date
 */
function formatTimestamp(timestamp) {
	if (!timestamp) return ""
	const date = new Date(timestamp * 1000)
	return date.toLocaleString()
}

/**
 * Format relative time (e.g., "2 minutes ago")
 */
function formatRelativeTime(timestamp) {
	if (!timestamp) return ""
	const now = Date.now() / 1000
	const diff = now - timestamp

	if (diff < 60) return "Just now"
	if (diff < 3600) return `${Math.floor(diff / 60)} min ago`
	if (diff < 86400) return `${Math.floor(diff / 3600)} hours ago`
	return `${Math.floor(diff / 86400)} days ago`
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
	const div = document.createElement("div")
	div.textContent = text
	return div.innerHTML
}

/**
 * Debounce function
 */
function debounce(func, wait) {
	let timeout
	return function executedFunction(...args) {
		const later = () => {
			clearTimeout(timeout)
			func(...args)
		}
		clearTimeout(timeout)
		timeout = setTimeout(later, wait)
	}
}

/**
 * Create element from HTML string
 */
function createElementFromHTML(htmlString) {
	const div = document.createElement("div")
	div.innerHTML = htmlString.trim()
	return div.firstChild
}

// ==================== SKELETON LOADING ====================

/**
 * Create skeleton loading placeholder
 */
function createSkeleton(type = "text", count = 1) {
	let html = ""
	for (let i = 0; i < count; i++) {
		switch (type) {
			case "title":
				html += '<div class="skeleton skeleton-title"></div>'
				break
			case "text":
				html += '<div class="skeleton skeleton-text"></div>'
				break
			case "avatar":
				html += '<div class="skeleton skeleton-avatar"></div>'
				break
			case "card":
				html += `
                    <div class="card">
                        <div class="skeleton skeleton-title"></div>
                        <div class="skeleton skeleton-text"></div>
                        <div class="skeleton skeleton-text" style="width: 70%"></div>
                    </div>
                `
				break
			default:
				html += '<div class="skeleton skeleton-text"></div>'
		}
	}
	return html
}

// ==================== CONFIRMATION MODAL ====================

/**
 * Show confirmation modal
 * @param {string} title - Modal title
 * @param {Array|string} details - Content to display (array of {label, value} or HTML string)
 * @param {Function} onConfirm - Callback function when confirmed
 */
function showConfirmation(title, details, onConfirm) {
	const modal = document.getElementById("confirmation-modal")
	const titleEl = document.getElementById("confirm-title")
	const detailsEl = document.getElementById("confirm-details")
	const confirmBtn = document.getElementById("confirm-btn")

	// Set title
	titleEl.textContent = title

	// Render details
	if (Array.isArray(details)) {
		detailsEl.innerHTML = details
			.map(
				(item) => `
            <div class="form-group" style="margin-bottom: var(--space-3);">
                <label style="font-size: var(--text-sm); color: var(--text-secondary);">${item.label}</label>
                <div style="font-family: var(--font-mono); background: var(--bg-tertiary); padding: var(--space-2); border-radius: var(--radius-sm); word-break: break-all;">
                    ${item.value}
                </div>
            </div>
        `,
			)
			.join("")
	} else {
		detailsEl.innerHTML = details
	}

	// Set confirm action
	confirmBtn.onclick = async () => {
		// Show loading state on button
		const originalText = confirmBtn.textContent
		confirmBtn.textContent = "Signing..."
		confirmBtn.disabled = true

		try {
			await onConfirm()
			closeConfirmation()
		} catch (error) {
			console.error(error)
		} finally {
			// Reset button
			confirmBtn.textContent = originalText
			confirmBtn.disabled = false
		}
	}

	// Show modal
	modal.classList.add("active")
	document.body.style.overflow = "hidden"
}

/**
 * Close confirmation modal
 */
function closeConfirmation() {
	const modal = document.getElementById("confirmation-modal")
	modal.classList.remove("active")
	document.body.style.overflow = ""
}

// Make functions globally available
window.showConfirmation = showConfirmation
window.closeConfirmation = closeConfirmation

// Make functions globally available
window.showToast = showToast
window.toastSuccess = toastSuccess
window.toastError = toastError
window.toastWarning = toastWarning
window.toastInfo = toastInfo
window.openModal = openModal
window.closeModal = closeModal
window.closeAllModals = closeAllModals
window.showLoading = showLoading
window.hideLoading = hideLoading
window.copyToClipboard = copyToClipboard
window.formatAddress = formatAddress
window.formatNumber = formatNumber
window.formatTimestamp = formatTimestamp
window.formatRelativeTime = formatRelativeTime
window.escapeHtml = escapeHtml
window.debounce = debounce
window.createElementFromHTML = createElementFromHTML
window.createSkeleton = createSkeleton
