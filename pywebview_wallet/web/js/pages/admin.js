/**
 * Admin Panel Page
 */
router.register("admin", async (container) => {
	// Check if admin is unlocked
	const unlockStatus = await api.admin.isUnlocked()

	if (!unlockStatus.unlocked) {
		renderAdminLogin(container)
	} else {
		renderAdminPanel(container)
	}
})

function renderAdminLogin(container) {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">👑 Admin Panel</h1>
                <p class="page-subtitle">System administration functions</p>
            </div>
        </div>
        
        <div class="card animate-fade-in-up" style="max-width: 500px; margin: var(--space-8) auto;">
            <div style="text-align: center; margin-bottom: var(--space-6);">
                <div style="width: 80px; height: 80px; margin: 0 auto var(--space-4); background: var(--accent-gradient); border-radius: var(--radius-xl); display: flex; align-items: center; justify-content: center; font-size: 2.5rem;">
                    🔐
                </div>
                <h2>Admin Authentication</h2>
                <p style="color: var(--text-muted); margin-top: var(--space-2);">
                    Enter the System account mnemonic to unlock admin features
                </p>
            </div>
            
            <div class="form-group">
                <label for="admin-mnemonic">System Mnemonic</label>
                <textarea id="admin-mnemonic" class="form-control" rows="3" placeholder="Enter 12-word mnemonic phrase..."></textarea>
            </div>
            
            <div id="admin-login-error" class="alert alert-error" style="display: none;">
                <span class="alert-icon">⚠️</span>
                <div id="admin-login-error-msg"></div>
            </div>
            
            <button class="btn btn-primary btn-lg" style="width: 100%;" onclick="unlockAdmin()">
                Unlock Admin Panel
            </button>
        </div>
    `
}

async function unlockAdmin() {
	const mnemonic = document.getElementById("admin-mnemonic").value.trim()

	if (!mnemonic) {
		showAdminError("Please enter a mnemonic phrase")
		return
	}

	showLoading("Authenticating...")

	try {
		const result = await api.admin.unlock(mnemonic)
		hideLoading()

		if (result.success) {
			toastSuccess("Admin panel unlocked!")
			router.navigate("admin")
		} else {
			showAdminError(result.error || "Authentication failed")
		}
	} catch (error) {
		hideLoading()
		showAdminError(error.message)
	}
}

function showAdminError(message) {
	const errorEl = document.getElementById("admin-login-error")
	const msgEl = document.getElementById("admin-login-error-msg")

	if (errorEl && msgEl) {
		msgEl.textContent = message
		errorEl.style.display = "flex"
	}
}

async function renderAdminPanel(container) {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">👑 Admin Panel</h1>
                <p class="page-subtitle">System administration functions</p>
            </div>
            <button class="btn btn-outline" onclick="lockAdmin()">
                🔒 Lock Panel
            </button>
        </div>
        
        <!-- System Balance Card -->
        <div class="balance-card card animate-fade-in-up" style="margin-bottom: var(--space-6);">
            <p class="balance-label">System Account Balance</p>
            <h2 class="balance-amount" id="system-balance">Loading...</h2>
            <button class="btn btn-secondary btn-sm" onclick="refreshSystemBalance()" style="margin-top: var(--space-2);">
                🔄 Refresh
            </button>
        </div>
        
        <!-- Fund Wallet -->
        <div class="card animate-fade-in-up stagger-2">
            <h3 style="margin-bottom: var(--space-5);">💰 Fund Wallet</h3>
            <p style="color: var(--text-muted); margin-bottom: var(--space-5);">
                Transfer coins from the System account to any wallet address.
            </p>
            
            <div class="grid grid-2" style="gap: var(--space-4);">
                <div class="form-group" style="margin-bottom: 0;">
                    <label for="fund-target">Target Wallet Address</label>
                    <input type="text" id="fund-target" class="form-control form-control-lg" placeholder="0x...">
                </div>
                <div class="form-group" style="margin-bottom: 0;">
                    <label for="fund-amount">Amount (COIN)</label>
                    <input type="number" id="fund-amount" class="form-control form-control-lg" placeholder="0.00" step="0.01" min="0">
                </div>
            </div>
            
            <div id="fund-status" style="margin-top: var(--space-4);"></div>
            
            <button class="btn btn-primary btn-lg" style="margin-top: var(--space-5);" onclick="fundWallet()">
                💸 Fund Wallet
            </button>
        </div>
        
        <!-- Admin Actions -->
        <div class="card animate-fade-in-up stagger-3" style="margin-top: var(--space-6);">
            <h3 style="margin-bottom: var(--space-4);">⚙️ Quick Actions</h3>
            <div style="display: flex; gap: var(--space-3); flex-wrap: wrap;">
                <button class="btn btn-secondary" onclick="copySystemAddress()">
                    📋 Copy System Address
                </button>
                <button class="btn btn-secondary" onclick="router.navigate('explorer')">
                    🌍 Open Explorer
                </button>
            </div>
        </div>
    `

	// Load system balance
	refreshSystemBalance()
}

async function refreshSystemBalance() {
	const balanceEl = document.getElementById("system-balance")
	if (!balanceEl) return

	balanceEl.textContent = "Loading..."

	try {
		const result = await api.admin.getSystemBalance()

		if (result.success) {
			balanceEl.innerHTML = `${formatNumber(result.balance, 2)} <span style="font-size: 0.5em; opacity: 0.7;">COIN</span>`
		} else {
			balanceEl.textContent = "Error loading balance"
		}
	} catch (error) {
		balanceEl.textContent = "Error: " + error.message
	}
}

async function fundWallet() {
	const target = document.getElementById("fund-target").value.trim()
	const amount = parseFloat(document.getElementById("fund-amount").value)
	const statusEl = document.getElementById("fund-status")

	if (!target) {
		showFundStatus("Please enter a target address", "error")
		return
	}

	if (!target.startsWith("0x") || target.length !== 42) {
		showFundStatus("Invalid address format", "error")
		return
	}

	if (!amount || amount <= 0) {
		showFundStatus("Please enter a valid amount", "error")
		return
	}

	showConfirmation(
		"Confirm System Funding",
		[
			{ label: "Recipient", value: formatAddress(target) },
			{ label: "Amount", value: `${amount} COIN` },
			{ label: "Action", value: "System Transfer" },
		],
		async () => {
			showFundStatus("Sending transaction...", "info")

			try {
				const result = await api.admin.fundWallet(target, amount)

				if (result.success) {
					showFundStatus(
						`Successfully funded ${formatNumber(amount, 2)} COIN to ${formatAddress(target)}`,
						"success",
					)
					document.getElementById("fund-target").value = ""
					document.getElementById("fund-amount").value = ""
					toastSuccess("Wallet funded successfully!")
					refreshSystemBalance()
				} else {
					showFundStatus(
						result.error || result.message || "Funding failed",
						"error",
					)
				}
			} catch (error) {
				showFundStatus("Error: " + error.message, "error")
			}
		},
	)
}

function showFundStatus(message, type) {
	const statusEl = document.getElementById("fund-status")
	if (!statusEl) return

	const colors = {
		success: "var(--color-success)",
		error: "var(--color-error)",
		info: "var(--text-muted)",
	}

	statusEl.innerHTML = `<p style="color: ${colors[type] || colors.info};">${escapeHtml(message)}</p>`
}

async function lockAdmin() {
	await api.admin.lock()
	toastInfo("Admin panel locked")
	router.navigate("admin")
}

async function copySystemAddress() {
	// The system address is the genesis address - typically a known constant
	// For now, show a message
	toastInfo("System address: Check your admin key for the derived address")
}

window.unlockAdmin = unlockAdmin
window.lockAdmin = lockAdmin
window.refreshSystemBalance = refreshSystemBalance
window.fundWallet = fundWallet
window.showFundStatus = showFundStatus
window.copySystemAddress = copySystemAddress
