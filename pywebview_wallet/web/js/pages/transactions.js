/**
 * Transactions Page
 */
router.register("transactions", async (container) => {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">Transactions</h1>
                <p class="page-subtitle">Your transaction history</p>
            </div>
            <button class="btn btn-secondary" onclick="router.navigate('transactions')">
                🔄 Refresh
            </button>
        </div>
        
        <div class="card animate-fade-in-up">
            <div id="transactions-list" class="list">
                <div class="empty-state" style="padding: var(--space-8);">
                    <div class="loader-spinner"></div>
                    <p style="color: var(--text-muted); margin-top: var(--space-4);">Loading transactions...</p>
                </div>
            </div>
        </div>
    `

	// Load transactions
	const result = await api.explorer.getMyTransactions(50)
	const listContainer = document.getElementById("transactions-list")

	if (
		!result.success ||
		!result.transactions ||
		result.transactions.length === 0
	) {
		listContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-state-icon">📭</div>
                <h3 class="empty-state-title">No Transactions Yet</h3>
                <p class="empty-state-message">Your transaction history will appear here</p>
                <button class="btn btn-primary" style="margin-top: var(--space-4);" onclick="router.navigate('send')">
                    Send Your First Transaction
                </button>
            </div>
        `
		return
	}

	listContainer.innerHTML = result.transactions
		.map(
			(tx, idx) => `
        <div class="list-item animate-fade-in-up stagger-${Math.min(idx + 1, 8)}" 
             onclick="router.navigate('explorer', { view: 'transaction', hash: '${tx.hash || ""}' })">
            <div class="list-item-icon">
                ${getTransactionIcon(tx.type)}
            </div>
            <div class="list-item-content">
                <div class="list-item-title">${escapeHtml(tx.type)}</div>
                <div class="list-item-subtitle">
                    Block #${tx.block_index} • ${formatTimestamp(tx.timestamp)}
                </div>
            </div>
            <div class="list-item-meta">
                <span class="badge badge-success">Confirmed</span>
            </div>
        </div>
    `,
		)
		.join("")
})

/**
 * Get icon for transaction type
 */
function getTransactionIcon(type) {
	const icons = {
		TRANSFER: "💸",
		CONTRACT_DEPLOY: "🚀",
		CONTRACT_CALL: "📝",
		DATA: "💾",
		ADMIN: "👑",
	}
	return icons[type] || "📄"
}

window.getTransactionIcon = getTransactionIcon
