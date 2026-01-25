/**
 * Send Page
 */
router.register("send", async (container) => {
	// Get wallet info for balance display
	const walletInfo = await api.wallet.getInfo()
	const balance = walletInfo.success ? walletInfo.balance : 0

	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">Send Coins</h1>
                <p class="page-subtitle">Transfer COIN to another address</p>
            </div>
        </div>
        
        <div class="grid grid-2" style="gap: var(--space-8);">
            <!-- Send Form -->
            <div class="card animate-fade-in-up">
                <h3 style="margin-bottom: var(--space-6); font-size: var(--text-xl);">Transaction Details</h3>
                
                <form id="send-form" onsubmit="handleSend(event)">
                    <div class="form-group">
                        <label for="send-receiver">Recipient Address</label>
                        <input type="text" id="send-receiver" class="form-control form-control-lg" 
                               placeholder="0x..." required>
                    </div>
                    
                    <div class="form-group">
                        <label for="send-amount">Amount (COIN)</label>
                        <div class="input-group">
                            <input type="number" id="send-amount" class="form-control form-control-lg" 
                                   placeholder="0.00" step="0.0001" min="0" required>
                            <div class="input-group-append">
                                <button type="button" class="btn btn-ghost btn-sm" onclick="setMaxAmount(${balance})">MAX</button>
                            </div>
                        </div>
                        <p style="color: var(--text-muted); font-size: var(--text-sm); margin-top: var(--space-2);">
                            Available: ${formatNumber(balance, 4)} COIN
                        </p>
                    </div>
                    
                    <button type="submit" class="btn btn-primary btn-lg" style="width: 100%; margin-top: var(--space-4);">
                        Send Transaction
                    </button>
                </form>
            </div>
            
            <!-- Info Panel -->
            <div class="animate-fade-in-up stagger-2">
                <div class="card" style="margin-bottom: var(--space-4);">
                    <div style="display: flex; align-items: center; gap: var(--space-4);">
                        <div style="width: 48px; height: 48px; background: var(--accent-gradient); border-radius: var(--radius-lg); display: flex; align-items: center; justify-content: center; font-size: 1.5rem;">
                            💰
                        </div>
                        <div>
                            <p style="color: var(--text-muted); font-size: var(--text-sm);">Your Balance</p>
                            <p style="font-size: var(--text-2xl); font-weight: var(--font-bold);">${formatNumber(balance, 4)} COIN</p>
                        </div>
                    </div>
                </div>
                
                <div class="card" style="background: var(--bg-tertiary);">
                    <h4 style="margin-bottom: var(--space-4); color: var(--text-secondary);">💡 Tips</h4>
                    <ul style="color: var(--text-muted); font-size: var(--text-sm); line-height: 1.8; padding-left: var(--space-5);">
                        <li>Double-check the recipient address</li>
                        <li>Transactions are irreversible</li>
                        <li>Make sure you have enough balance</li>
                        <li>Transaction will be confirmed in the next block</li>
                    </ul>
                </div>
            </div>
        </div>
    `
})

/**
 * Set max amount in send form
 */
function setMaxAmount(balance) {
	document.getElementById("send-amount").value = balance
}

/**
 * Handle send form submission
 */
async function handleSend(event) {
	event.preventDefault()

	const receiver = document.getElementById("send-receiver").value.trim()
	const amount = parseFloat(document.getElementById("send-amount").value)

	// Validation
	if (!receiver) {
		toastError("Please enter a recipient address")
		return
	}

	if (!receiver.startsWith("0x") || receiver.length !== 42) {
		toastError("Invalid address format")
		return
	}

	if (!amount || amount <= 0) {
		toastError("Please enter a valid amount")
		return
	}

	showConfirmation(
		"Confirm Transfer",
		[
			{ label: "Recipient", value: formatAddress(receiver) },
			{ label: "Full Address", value: receiver },
			{ label: "Amount", value: `${amount} COIN` },
		],
		async () => {
			showLoading("Sending transaction...")

			try {
				const result = await api.wallet.transfer(receiver, amount)
				hideLoading()

				if (result.success) {
					toastSuccess(
						`Transaction sent! Hash: ${formatAddress(result.tx_hash)}`,
					)

					// Clear form
					document.getElementById("send-receiver").value = ""
					document.getElementById("send-amount").value = ""

					// Navigate to dashboard
					setTimeout(() => router.navigate("dashboard"), 1500)
				} else {
					toastError(result.message || result.error || "Transaction failed")
				}
			} catch (error) {
				hideLoading()
				toastError(error.message || "Transaction failed")
			}
		},
	)
}

// Make functions globally available
window.handleSend = handleSend
window.setMaxAmount = setMaxAmount
