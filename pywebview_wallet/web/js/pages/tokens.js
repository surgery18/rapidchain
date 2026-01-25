/**
 * Tokens Page
 */
router.register("tokens", async (container) => {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">Tokens</h1>
                <p class="page-subtitle">ERC20 Token Management</p>
            </div>
            <button class="btn btn-primary" onclick="openAddTokenModal()">
                + Add Token
            </button>
        </div>
        
        <div class="card animate-fade-in-up">
            <div id="tokens-list" class="list">
                <div class="empty-state" style="padding: var(--space-8);">
                    <div class="loader-spinner"></div>
                    <p style="color: var(--text-muted); margin-top: var(--space-4);">Loading tokens...</p>
                </div>
            </div>
        </div>
        
        <!-- Add Token Modal -->
        <div id="add-token-modal" class="modal">
            <div class="modal-backdrop" onclick="closeModal('add-token-modal')"></div>
            <div class="modal-content">
                <div class="modal-header">
                    <h2>Add Token</h2>
                    <button class="modal-close" onclick="closeModal('add-token-modal')">×</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label for="token-address-input">Token Contract Address</label>
                        <input type="text" id="token-address-input" class="form-control" placeholder="0x...">
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-outline" onclick="closeModal('add-token-modal')">Cancel</button>
                    <button class="btn btn-primary" onclick="addToken()">Add Token</button>
                </div>
            </div>
        </div>
        
        <!-- Send Token Modal -->
        <div id="send-token-modal" class="modal">
            <div class="modal-backdrop" onclick="closeModal('send-token-modal')"></div>
            <div class="modal-content">
                <div class="modal-header">
                    <h2>Send Token</h2>
                    <button class="modal-close" onclick="closeModal('send-token-modal')">×</button>
                </div>
                <div class="modal-body">
                    <input type="hidden" id="send-token-address">
                    <div class="form-group">
                        <label>Token</label>
                        <input type="text" id="send-token-name" class="form-control" disabled>
                    </div>
                    <div class="form-group">
                        <label for="send-receiver-input">Receiver Address</label>
                        <input type="text" id="send-receiver-input" class="form-control" placeholder="0x...">
                    </div>
                    <div class="form-group">
                        <label for="send-amount-input">Amount</label>
                        <input type="number" id="send-amount-input" class="form-control" placeholder="0.00" step="any">
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-outline" onclick="closeModal('send-token-modal')">Cancel</button>
                    <button class="btn btn-primary" onclick="transferToken()">Send</button>
                </div>
            </div>
        </div>
    `

	// Load known tokens
	loadTokens()
})

async function loadTokens() {
	const listContainer = document.getElementById("tokens-list")

	try {
		const result = await api.tokens.getKnownContracts()

		if (!result.success || !result.contracts || result.contracts.length === 0) {
			listContainer.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">🪙</div>
                    <h3 class="empty-state-title">No Tokens Added</h3>
                    <p class="empty-state-message">Add a token contract address to track your balances</p>
                </div>
            `
			return
		}

		// Filter for ERC20 tokens
		const tokens = result.contracts.filter((c) => c.type === "ERC20")

		if (tokens.length === 0) {
			listContainer.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">🪙</div>
                    <h3 class="empty-state-title">No Tokens Found</h3>
                    <p class="empty-state-message">Add a token contract to get started</p>
                </div>
            `
			return
		}

		// Display tokens with balances
		listContainer.innerHTML = ""
		for (const token of tokens) {
			const balanceResult = await api.tokens.getBalance(token.address)
			const balance = balanceResult.success ? balanceResult.balance : 0

			listContainer.innerHTML += `
                <div class="list-item">
                    <div class="list-item-icon" style="background: var(--accent-gradient); color: white;">🪙</div>
                    <div class="list-item-content">
                        <div class="list-item-title">${escapeHtml(token.name || "Unknown Token")}</div>
                        <div class="list-item-subtitle">${formatAddress(token.address)}</div>
                    </div>
                    <div class="list-item-meta">
                        <div class="list-item-value">${formatNumber(balance, 2)}</div>
                        <button class="btn btn-ghost btn-sm" onclick="openTokenTransfer('${token.address}', '${escapeHtml(token.name || "Token")}')">Send</button>
                    </div>
                </div>
            `
		}
	} catch (error) {
		listContainer.innerHTML = `
            <div class="alert alert-error">
                <span class="alert-icon">⚠️</span>
                <div>Failed to load tokens: ${escapeHtml(error.message)}</div>
            </div>
        `
	}
}

function openAddTokenModal() {
	openModal("add-token-modal")
}

async function addToken() {
	const address = document.getElementById("token-address-input").value.trim()

	if (!address || !address.startsWith("0x")) {
		toastError("Please enter a valid token address")
		return
	}

	// Try to get the token balance to verify it's valid
	const result = await api.tokens.getBalance(address)

	if (result.success) {
		// Save to known contracts
		await api.tokens.addKnownContract(
			address,
			"Token " + address.substring(0, 6) + "...",
			"token",
		)

		closeModal("add-token-modal")
		toastSuccess("Token added!")
		loadTokens()
	} else {
		toastError("Could not find token at this address")
	}
}

function openTokenTransfer(tokenAddress, tokenName) {
	document.getElementById("send-token-address").value = tokenAddress
	document.getElementById("send-token-name").value =
		tokenName || formatAddress(tokenAddress)
	document.getElementById("send-receiver-input").value = ""
	document.getElementById("send-amount-input").value = ""

	openModal("send-token-modal")
}

async function transferToken() {
	const tokenAddress = document.getElementById("send-token-address").value
	const receiver = document.getElementById("send-receiver-input").value.trim()
	const amount = document.getElementById("send-amount-input").value

	if (!receiver || !receiver.startsWith("0x")) {
		toastError("Invalid receiver address")
		return
	}

	if (!amount || amount <= 0) {
		toastError("Invalid amount")
		return
	}

	// Show loading state
	toastInfo("Sending token...")

	try {
		const result = await api.tokens.transfer(tokenAddress, receiver, amount)

		if (result.success) {
			closeModal("send-token-modal")
			toastSuccess("Token sent successfully!")
			loadTokens()
		} else {
			toastError("Transfer failed: " + (result.error || result.message))
		}
	} catch (e) {
		toastError("Transfer failed: " + e.message)
	}
}

window.loadTokens = loadTokens
window.openAddTokenModal = openAddTokenModal
window.addToken = addToken
window.openTokenTransfer = openTokenTransfer
window.transferToken = transferToken
