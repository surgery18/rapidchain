/**
 * RapidChain Wallet - Router
 * Simple client-side routing for page navigation
 */

const router = {
	currentPage: null,
	pages: {},

	/**
	 * Register a page renderer
	 */
	register(pageName, renderFunction) {
		this.pages[pageName] = renderFunction
	},

	/**
	 * Navigate to a page
	 */
	async navigate(pageName, params = {}) {
		const content = document.getElementById("page-content")
		if (!content) return

		// Update sidebar active state
		document.querySelectorAll(".nav-item").forEach((item) => {
			if (item.dataset.page === pageName) {
				item.classList.add("active")
			} else {
				item.classList.remove("active")
			}
		})

		// Update current page
		this.currentPage = pageName

		// Clear content with fade out
		content.style.opacity = "0"
		await new Promise((r) => setTimeout(r, 150))

		// Render page
		if (this.pages[pageName]) {
			try {
				await this.pages[pageName](content, params)
			} catch (error) {
				console.error(`Error rendering page ${pageName}:`, error)
				content.innerHTML = `
                    <div class="empty-state">
                        <div class="empty-state-icon">⚠️</div>
                        <h3 class="empty-state-title">Error Loading Page</h3>
                        <p class="empty-state-message">${escapeHtml(error.message)}</p>
                    </div>
                `
			}
		} else {
			content.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">🚧</div>
                    <h3 class="empty-state-title">Page Not Found</h3>
                    <p class="empty-state-message">The page "${escapeHtml(pageName)}" is not available.</p>
                </div>
            `
		}

		// Fade in
		content.style.opacity = "1"
	},

	/**
	 * Initialize router with click handlers
	 */
	init() {
		// Handle nav item clicks
		document.querySelectorAll(".nav-item").forEach((item) => {
			item.addEventListener("click", (e) => {
				e.preventDefault()
				const page = item.dataset.page
				if (page) {
					this.navigate(page)
				}
			})
		})
	},
}

// Make router globally available
window.router = router
