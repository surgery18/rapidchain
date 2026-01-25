/**
 * Dashboard Page
 */
router.register("dashboard", async (container) => {
	// 1. Render Full UI Immediately with Skeleton/Loading States
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">Dashboard</h1>
                <p class="page-subtitle">Welcome back to RapidChain</p>
            </div>
            <button class="btn btn-secondary" onclick="router.navigate('dashboard')">
                🔄 Refresh
            </button>
        </div>
        
        <!-- Balance Card -->
        <div class="balance-card card animate-fade-in-up" style="margin-bottom: var(--space-6);">
            <p class="balance-label">Total Balance</p>
            <h2 class="balance-amount" id="dashboard-balance">
                <span class="skeleton skeleton-text" style="width: 150px; display: inline-block;"></span>
            </h2>
            <div class="balance-address" id="dashboard-address-container" style="opacity: 0.7;">
                 <span class="skeleton skeleton-text" style="width: 300px; height: 20px; display: inline-block;"></span>
            </div>
        </div>
        
        <!-- Quick Actions -->
        <div class="quick-actions animate-fade-in-up stagger-2">
            <button class="action-btn primary" onclick="router.navigate('send')">
                <span>💸</span> Send Coins
            </button>
            <button class="action-btn" onclick="router.navigate('deploy')">
                <span>🚀</span> Deploy Contract
            </button>
            <button class="action-btn" onclick="router.navigate('explorer')">
                <span>🌍</span> Explorer
            </button>
            <button class="action-btn" onclick="router.navigate('contracts')">
                <span>📝</span> Contracts
            </button>
        </div>
        
        <!-- Stats Grid -->
        <div class="grid grid-3 animate-fade-in-up stagger-3" style="margin-top: var(--space-8);">
            <div class="card">
                <div class="card-header">
                    <span class="card-title">Transactions</span>
                    <span style="font-size: 1.5rem;">📊</span>
                </div>
                <p style="font-size: var(--text-3xl); font-weight: var(--font-bold);" id="dashboard-nonce">...</p>
                <p style="color: var(--text-muted); font-size: var(--text-sm);">Total sent</p>
            </div>
            <div class="card">
                <div class="card-header">
                    <span class="card-title">Network</span>
                    <span style="font-size: 1.5rem;">⚡</span>
                </div>
                <p style="font-size: var(--text-3xl); font-weight: var(--font-bold); color: var(--color-success);">Online</p>
                <p style="color: var(--text-muted); font-size: var(--text-sm);">Node connected</p>
            </div>
            <div class="card" id="latest-block-card">
                <div class="card-header">
                    <span class="card-title">Latest Block</span>
                    <span style="font-size: 1.5rem;">📦</span>
                </div>
                <p style="font-size: var(--text-3xl); font-weight: var(--font-bold);" id="latest-block-num">...</p>
                <p style="color: var(--text-muted); font-size: var(--text-sm);">Block height</p>
            </div>
        </div>
        
        <!-- Recent Activity -->
        <div class="card animate-fade-in-up stagger-4" style="margin-top: var(--space-6);">
            <div class="card-header">
                <span class="card-title">Recent Activity</span>
                <a href="#" class="btn btn-ghost btn-sm" onclick="router.navigate('transactions')">View All →</a>
            </div>
            <div id="recent-activity" class="list">
                <div class="empty-state" style="padding: var(--space-8);">
                    <div class="loader-spinner"></div>
                    <p style="color: var(--text-muted); margin-top: var(--space-4);">Loading transactions...</p>
                </div>
            </div>
        </div>
    `

	// 2. Fetch Data PARALLEL (Non-blocking)

	// A. Wallet Info
	api.wallet.getInfo().then((result) => {
		if (result.success) {
			const { address, balance, nonce } = result

			// Balance
			const balEl = document.getElementById("dashboard-balance")
			if (balEl)
				balEl.innerHTML = `${formatNumber(balance, 4)} <span style="font-size: 0.5em; opacity: 0.7;">COIN</span>`

			// Address
			const addrContainer = document.getElementById(
				"dashboard-address-container",
			)
			if (addrContainer) {
				addrContainer.style.opacity = "1"
				addrContainer.innerHTML = `
                    <span>${formatAddress(address)}</span>
                    <span onclick="copyToClipboard('${address}')" style="cursor: pointer;">📋</span>
                `
			}

			// Nonce
			const nonceEl = document.getElementById("dashboard-nonce")
			if (nonceEl) nonceEl.textContent = nonce
		} else {
			toastError("Failed to load wallet info")
		}
	})

	// B. Latest Block
	api.explorer.getLatestBlock().then((result) => {
		if (result.success && result.block) {
			const blockNumEl = document.getElementById("latest-block-num")
			if (blockNumEl) blockNumEl.textContent = `#${result.block.index}`

			// Update sidebar
			const heightEl = document.getElementById("block-height")
			if (heightEl) {
				heightEl.textContent = `Block: #${result.block.index}`
			}
		}
	})

	// C. Recent Transactions (Use scan_depth to limit load)
	// Reduce scan depth for dashboard to 10 blocks for speed
	api.explorer.getMyTransactions(5, 10).then((result) => {
		const activityContainer = document.getElementById("recent-activity")
		if (!activityContainer) return

		if (
			!result.success ||
			!result.transactions ||
			result.transactions.length === 0
		) {
			activityContainer.innerHTML = `
                <div class="empty-state" style="padding: var(--space-6);">
                    <p style="color: var(--text-muted);">No recent transactions</p>
                </div>
            `
			return
		}

		activityContainer.innerHTML = result.transactions
			.map(
				(tx) => `
            <div class="list-item" onclick="router.navigate('explorer', { view: 'transaction', hash: '${tx.hash || ""}' })">
                <div class="list-item-icon">${tx.type === "TRANSFER" ? "💸" : tx.type === "CONTRACT_DEPLOY" ? "🚀" : "📄"}</div>
                <div class="list-item-content">
                    <div class="list-item-title">${escapeHtml(tx.type)}</div>
                    <div class="list-item-subtitle">${formatRelativeTime(tx.timestamp)}</div>
                </div>
                <div class="list-item-meta">
                    <div class="badge badge-success">Confirmed</div>
                </div>
            </div>
        `,
			)
			.join("")
	})
})
