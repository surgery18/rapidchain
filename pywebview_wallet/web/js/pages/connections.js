/**
 * Connections Page - Manage dApp connections and pending requests
 */

// Polling interval for pending requests
let connectionPagePollingInterval = null

router.register("connections", async (container, params = {}) => {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">🔗 dApp Connections</h1>
                <p class="page-subtitle">Manage connections from external applications</p>
            </div>
        </div>
        
        <!-- Pending Requests -->
        <div class="card animate-fade-in-up" style="margin-bottom: var(--space-6);">
            <div class="card-header">
                <span class="card-title">⏳ Pending Requests</span>
                <span class="badge badge-warning" id="pending-count">0</span>
            </div>
            <div id="pending-requests" class="list">
                <div class="empty-state" style="padding: var(--space-6);">
                    <p style="color: var(--text-muted);">No pending requests</p>
                </div>
            </div>
        </div>
        
        <!-- Connected Apps -->
        <div class="card animate-fade-in-up stagger-2">
            <div class="card-header">
                <span class="card-title">✅ Connected Apps</span>
                <div class="list-item-subtitle" style="text-align: right; font-size: 1.5rem;">
                <span class="card-title">🔗</span>
                </div>
            </div>
            <div id="connected-apps" class="list">
                <div class="empty-state" style="padding: var(--space-6);">
                    <p style="color: var(--text-muted);">No connected apps</p>
                </div>
            </div>
        </div>
        
        <!-- Info Box -->
        <div class="alert alert-info animate-fade-in-up stagger-3" style="margin-top: var(--space-6);">
            <span class="alert-icon">ℹ️</span>
            <div>
                <strong>Wallet Bridge Active</strong><br>
                External apps can connect via <code>http://127.0.0.1:8545</code>
            </div>
        </div>
    `

	// Load data
	loadPendingRequests()
	loadConnectedApps()

	// Start polling for pending requests
	startConnectionPagePolling()
})

async function loadPendingRequests() {
	try {
		const result = await api.dapp.getPendingRequests()
		const container = document.getElementById("pending-requests")
		const countBadge = document.getElementById("pending-count")

		if (!result.success || !result.requests || result.requests.length === 0) {
			container.innerHTML = `
                <div class="empty-state" style="padding: var(--space-6);">
                    <p style="color: var(--text-muted);">No pending requests</p>
                </div>
            `
			countBadge.textContent = "0"
			return
		}

		countBadge.textContent = result.requests.length

		container.innerHTML = result.requests
			.map((req) => {
				const isConnect = req.type === "CONNECT"
				const icon = isConnect ? "🔐" : "✍️"
				const typeLabel = isConnect
					? "Connection Request"
					: "Transaction Request"

				let details = ""
				if (isConnect) {
					details = `<strong>${escapeHtml(req.app_name || "Unknown App")}</strong> wants to connect`
				} else {
					const data = req.data || {}
					details = `
                    <strong>${escapeHtml(data.method || "Unknown")}</strong> on 
                    <code>${formatAddress(data.contract || "")}</code>
                `
				}

				return `
                <div class="list-item" style="background: var(--bg-tertiary); border: 1px solid var(--border-color);">
                    <div class="list-item-icon" style="background: var(--accent-gradient); font-size: 1.5rem;">
                        ${icon}
                    </div>
                    <div class="list-item-content" style="flex: 1;">
                        <div class="list-item-title">${typeLabel}</div>
                        <div class="list-item-subtitle">${details}</div>
                        <div style="font-size: var(--text-xs); color: var(--text-muted); margin-top: 4px;">
                            Origin: ${escapeHtml(req.origin || "unknown")}
                        </div>
                    </div>
                    <div style="display: flex; gap: var(--space-2);">
                        <button class="btn btn-success" onclick="approveRequest('${req.id}', '${req.type}')">
                            ✓ Approve
                        </button>
                        <button class="btn btn-danger" onclick="rejectRequest('${req.id}', '${req.type}')">
                            ✕ Reject
                        </button>
                    </div>
                </div>
            `
			})
			.join("")
	} catch (error) {
		console.error("Error loading pending requests:", error)
	}
}

async function loadConnectedApps() {
	try {
		const result = await api.dapp.getConnectedApps()
		const container = document.getElementById("connected-apps")

		if (!result.success || !result.apps || result.apps.length === 0) {
			container.innerHTML = `
                <div class="empty-state" style="padding: var(--space-6);">
                    <p style="color: var(--text-muted);">No connected apps</p>
                </div>
            `
			return
		}

		container.innerHTML = result.apps
			.map(
				(app) => `
            <div class="list-item">
                <div class="list-item-icon" style="background: var(--color-success-surface); color: var(--color-success);">
                    🔗
                </div>
                <div class="list-item-content" style="flex: 1;">
                    <div class="list-item-title">${escapeHtml(app.app_name)}</div>
                    <div class="list-item-subtitle">
                        Connected wallet: <code>${formatAddress(app.address)}</code>
                    </div>
                </div>
                <button class="btn btn-ghost btn-sm" onclick="disconnectApp('${escapeHtml(app.origin)}')">
                    Disconnect
                </button>
            </div>
        `,
			)
			.join("")
	} catch (error) {
		console.error("Error loading connected apps:", error)
	}
}

async function approveRequest(requestId, type) {
	showLoading("Approving...")
	try {
		let result
		if (type === "CONNECT") {
			result = await api.dapp.approveConnection(requestId)
		} else {
			result = await api.dapp.approveTransaction(requestId)
		}

		hideLoading()

		if (result.success) {
			toastSuccess(
				type === "CONNECT" ? "App connected!" : "Transaction submitted!",
			)
		} else {
			toastError(result.error || "Failed to approve")
		}

		loadPendingRequests()
		loadConnectedApps()
	} catch (error) {
		hideLoading()
		toastError("Error: " + error.message)
	}
}

async function rejectRequest(requestId, type) {
	try {
		let result
		if (type === "CONNECT") {
			result = await api.dapp.rejectConnection(requestId)
		} else {
			result = await api.dapp.rejectTransaction(requestId)
		}

		toastWarning("Request rejected")
		loadPendingRequests()
	} catch (error) {
		toastError("Error: " + error.message)
	}
}

async function disconnectApp(origin) {
	try {
		await api.dapp.disconnectApp(origin)
		toastSuccess("App disconnected")
		loadConnectedApps()
	} catch (error) {
		toastError("Error: " + error.message)
	}
}

function startConnectionPagePolling() {
	// Clear any existing interval
	if (connectionPagePollingInterval) {
		clearInterval(connectionPagePollingInterval)
	}

	// Poll every 2 seconds
	connectionPagePollingInterval = setInterval(() => {
		loadPendingRequests()
	}, 2000)
}

function stopConnectionPagePolling() {
	if (connectionPagePollingInterval) {
		clearInterval(connectionPagePollingInterval)
		connectionPagePollingInterval = null
	}
}

// Make functions global
window.approveRequest = approveRequest
window.rejectRequest = rejectRequest
window.disconnectApp = disconnectApp
