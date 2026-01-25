/**
 * RapidChain Wallet - Main Application
 * Initializes the app and handles global state
 */

// Global app state
const app = {
	initialized: false,
	walletLoaded: false,
}

/**
 * Initialize the application
 */
async function initApp() {
	console.log("Initializing RapidChain Wallet...")

	// Wait for PyWebView API
	await api.waitForReady()
	console.log("PyWebView API connected")

	// Check if wallet exists
	try {
		const walletExists = await api.wallet.checkExists()

		if (walletExists) {
			// Show main interface
			app.walletLoaded = true
			showMainScreen()
		} else {
			// Show welcome screen
			showWelcomeScreen()
		}
	} catch (e) {
		console.error(e)
	} finally {
		app.initialized = true
		hideLoading()
	}

	// Start background tasks
	startBackgroundTasks()
}

/**
 * Show welcome/onboarding screen
 */
function showWelcomeScreen() {
	document.getElementById("welcome-screen").style.display = "flex"
	document.getElementById("main-screen").style.display = "none"
}

/**
 * Show main app interface
 */
function showMainScreen() {
	document.getElementById("welcome-screen").style.display = "none"
	document.getElementById("main-screen").style.display = "flex"

	// Initialize router
	router.init()

	// Navigate to dashboard
	router.navigate("dashboard")

	// Start checking for connection requests
	startRequestPolling()
}

/**
 * Show create wallet flow
 */
async function showCreateWallet() {
	showLoading("Creating wallet...")

	try {
		const result = await api.wallet.create()
		hideLoading()

		if (result.success) {
			// Display mnemonic
			const mnemonicDisplay = document.getElementById("mnemonic-display")
			const words = result.mnemonic.split(" ")

			mnemonicDisplay.innerHTML = words
				.map(
					(word, i) => `
                <div class="mnemonic-word">
                    <span class="word-num">${i + 1}</span>
                    <span>${word}</span>
                </div>
            `,
				)
				.join("")

			// Show address
			document.querySelector("#new-address-display code").textContent =
				result.address

			openModal("create-modal")
		} else {
			toastError(result.error || "Failed to create wallet")
		}
	} catch (error) {
		hideLoading()
		toastError("Error creating wallet: " + error.message)
	}
}

/**
 * Confirm wallet creation and proceed
 */
function confirmWalletCreated() {
	closeModal("create-modal")
	app.walletLoaded = true
	showMainScreen()
	toastSuccess("Wallet created successfully!")
}

/**
 * Show restore wallet dialog
 */
function showRestoreWallet() {
	document.getElementById("restore-mnemonic").value = ""
	openModal("restore-modal")
}

/**
 * Restore wallet from mnemonic
 */
async function restoreWallet() {
	const mnemonic = document.getElementById("restore-mnemonic").value.trim()

	if (!mnemonic) {
		toastError("Please enter your recovery phrase")
		return
	}

	const words = mnemonic.split(/\s+/)
	if (words.length !== 12) {
		toastError("Recovery phrase must be 12 words")
		return
	}

	showLoading("Restoring wallet...")

	try {
		const result = await api.wallet.restore(mnemonic)
		hideLoading()

		if (result.success) {
			closeModal("restore-modal")
			app.walletLoaded = true
			showMainScreen()
			toastSuccess("Wallet restored successfully!")
		} else {
			toastError(result.error || "Failed to restore wallet")
		}
	} catch (error) {
		hideLoading()
		toastError("Error restoring wallet: " + error.message)
	}
}

/**
 * Copy wallet address to clipboard
 */
function copyAddress() {
	const code = document.querySelector("#new-address-display code")
	if (code) {
		copyToClipboard(code.textContent)
	}
}

/**
 * Background tasks (balance refresh, etc.)
 */
function startBackgroundTasks() {
	// Update block height periodically
	setInterval(async () => {
		try {
			const result = await api.explorer.getLatestBlock()
			if (result.success && result.block) {
				const heightEl = document.getElementById("block-height")
				if (heightEl) {
					heightEl.textContent = `Block: #${result.block.index}`
				}
			}
		} catch (e) {
			// Ignore errors in background task
		}
	}, 10000) // Every 10 seconds
}

// PyWebView ready callback
window.onPyWebViewReady = initApp

// Fallback if pywebviewready already fired
if (window.pywebview && window.pywebview.api) {
	initApp()
}

// Make functions globally available
window.showCreateWallet = showCreateWallet
window.confirmWalletCreated = confirmWalletCreated
window.showRestoreWallet = showRestoreWallet
window.restoreWallet = restoreWallet
window.copyAddress = copyAddress
window.showWelcomeScreen = showWelcomeScreen
window.showMainScreen = showMainScreen

// ==================== GLOBAL REQUEST POLLING ====================

let requestPollingInterval = null
let currentPendingRequest = null

function startRequestPolling() {
	if (requestPollingInterval) clearInterval(requestPollingInterval)

	requestPollingInterval = setInterval(async () => {
		// Only poll if wallet is loaded and we are NOT on connections page
		if (
			!app.walletLoaded ||
			router.currentPage === "connections" ||
			document
				.getElementById("connection-request-modal")
				.classList.contains("active")
		) {
			return
		}

		try {
			const result = await api.dapp.getPendingRequests()
			if (result.success && result.requests && result.requests.length > 0) {
				// We have pending requests and we are not on the connections page
				// Show the first one
				showConnectionRequestModal(result.requests[0])
			}
		} catch (error) {
			console.error("Error polling requests:", error)
		}
	}, 2000)
}

function showConnectionRequestModal(request) {
	currentPendingRequest = request

	const modal = document.getElementById("connection-request-modal")
	const title = document.getElementById("conn-req-title")
	const typeBadge = document.getElementById("conn-req-type")
	const appName = document.getElementById("conn-req-app-name")
	const origin = document.getElementById("conn-req-origin")
	const details = document.getElementById("conn-req-details")

	// Set content
	appName.textContent = request.app_name || "Unknown App"
	origin.textContent = request.origin || "Unknown Origin"

	if (request.type === "CONNECT") {
		title.textContent = "Connect Wallet"
		typeBadge.textContent = "CONNECTION"
		typeBadge.className = "badge badge-primary"
		details.innerHTML = `
            <p>This application is requesting permission to view your account address and balance.</p>
        `
	} else {
		title.textContent = "Sign Transaction"
		typeBadge.textContent = "TRANSACTION"
		typeBadge.className = "badge badge-warning"
		const data = request.data || {}
		details.innerHTML = `
            <div class="form-group">
                <label>Contract</label>
                <code>${formatAddress(data.contract || "")}</code>
            </div>
            <div class="form-group">
                <label>Method</label>
                <div style="font-family: var(--font-mono);">${data.method || "Unknown"}</div>
            </div>
        `
	}

	modal.classList.add("active")
	document.body.style.overflow = "hidden"
}

async function approveCurrentRequest() {
	if (!currentPendingRequest) return

	const req = currentPendingRequest
	closeModal("connection-request-modal")

	showLoading("Approving...")
	try {
		let result
		if (req.type === "CONNECT") {
			result = await api.dapp.approveConnection(req.id)
		} else {
			result = await api.dapp.approveTransaction(req.id)
		}

		hideLoading()

		if (result.success) {
			toastSuccess(
				req.type === "CONNECT"
					? "Connected successfully"
					: "Transaction submitted",
			)
		} else {
			toastError(result.error || "Failed to approve")
		}
	} catch (error) {
		hideLoading()
		toastError("Error: " + error.message)
	}
	currentPendingRequest = null
}

async function rejectCurrentRequest() {
	if (!currentPendingRequest) return

	const req = currentPendingRequest
	closeModal("connection-request-modal")

	try {
		let result
		if (req.type === "CONNECT") {
			result = await api.dapp.rejectConnection(req.id)
		} else {
			result = await api.dapp.rejectTransaction(req.id)
		}
		toastWarning("Request rejected")
	} catch (error) {
		console.error(error)
	}
	currentPendingRequest = null
}

// Start polling when main screen is shown
// Monkey patch removed - using direct call in showMainScreen
window.approveCurrentRequest = approveCurrentRequest
window.rejectCurrentRequest = rejectCurrentRequest
