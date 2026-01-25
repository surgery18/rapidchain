/**
 * Blockchain Explorer Page
 */

// Store current explorer state
let explorerState = {
	view: "home",
	params: {},
}

router.register("explorer", async (container, params = {}) => {
	const view = params.view || "home"
	explorerState = { view, params }

	switch (view) {
		case "block":
			await renderBlockDetail(container, params.hash || params.index)
			break
		case "transaction":
			await renderTransactionDetail(container, params.hash)
			break
		case "address":
			await renderAddressDetail(container, params.address)
			break
		default:
			await renderExplorerHome(container)
	}
})

async function renderExplorerHome(container) {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">Blockchain Explorer</h1>
                <p class="page-subtitle">Search and explore the blockchain</p>
            </div>
        </div>
        
        <!-- Search Bar -->
        <div class="card animate-fade-in-up" style="margin-bottom: var(--space-6);">
            <div style="display: flex; gap: var(--space-3);">
                <input type="text" id="explorer-search" class="form-control form-control-lg" 
                       placeholder="Search by address, transaction hash, or block number..."
                       onkeypress="if(event.key === 'Enter') explorerSearch()">
                <button class="btn btn-primary btn-lg" onclick="explorerSearch()">
                    🔍 Search
                </button>
            </div>
        </div>
        
        <!-- Latest Blocks & Transactions -->
        <div class="grid grid-2 animate-fade-in-up stagger-2">
            <!-- Latest Blocks -->
            <div class="card">
                <div class="card-header">
                    <span class="card-title">📦 Latest Blocks</span>
                </div>
                <div id="latest-blocks" class="list">
                    ${createSkeleton("card", 3)}
                </div>
            </div>
            
            <!-- Latest Transactions -->
            <div class="card">
                <div class="card-header">
                    <span class="card-title">📄 Latest Transactions</span>
                </div>
                <div id="latest-txs" class="list">
                    ${createSkeleton("card", 3)}
                </div>
            </div>
        </div>
    `

	// Load data
	loadExplorerData()
}

async function loadExplorerData() {
	try {
		const result = await api.explorer.getLatestBlocks(10)

		if (!result.success || !result.blocks) return

		const blocksContainer = document.getElementById("latest-blocks")
		const txsContainer = document.getElementById("latest-txs")

		// Render blocks
		blocksContainer.innerHTML =
			result.blocks
				.slice(0, 5)
				.map(
					(block) => `
            <div class="list-item" onclick="router.navigate('explorer', { view: 'block', index: ${block.index} })">
                <div class="list-item-icon" style="background: var(--accent-gradient); color: white; font-weight: bold;">
                    #${block.index}
                </div>
                <div class="list-item-content">
                    <div class="list-item-title">${formatAddress(block.hash, 8, 6)}</div>
                    <div class="list-item-subtitle">${block.tx_count} transactions • ${formatRelativeTime(block.timestamp)}</div>
                </div>
            </div>
        `,
				)
				.join("") ||
			'<p style="color: var(--text-muted); padding: var(--space-4);">No blocks found</p>'

		// Gather transactions
		let allTxs = []
		for (const block of result.blocks) {
			if (block.transactions) {
				for (const tx of block.transactions) {
					tx.block_index = block.index
					tx.timestamp = block.timestamp
					allTxs.push(tx)
				}
			}
		}

		txsContainer.innerHTML =
			allTxs
				.slice(0, 5)
				.map(
					(tx) => `
            <div class="list-item" onclick="router.navigate('explorer', { view: 'transaction', hash: '${tx.hash || ""}' })">
                <div class="list-item-icon">${getTransactionIcon(tx.type)}</div>
                <div class="list-item-content">
                    <div class="list-item-title">${escapeHtml(tx.type)}</div>
                    <div class="list-item-subtitle">Block #${tx.block_index} • ${formatRelativeTime(tx.timestamp)}</div>
                </div>
            </div>
        `,
				)
				.join("") ||
			'<p style="color: var(--text-muted); padding: var(--space-4);">No transactions found</p>'
	} catch (error) {
		console.error("Explorer load error:", error)
	}
}

async function explorerSearch() {
	const query = document.getElementById("explorer-search").value.trim()
	if (!query) {
		toastWarning("Please enter a search query")
		return
	}

	showLoading("Searching...")

	try {
		// Detect type
		if (query.startsWith("0x") && query.length === 42) {
			// Address
			hideLoading()
			router.navigate("explorer", { view: "address", address: query })
		} else if (/^\d+$/.test(query)) {
			// Block number
			hideLoading()
			router.navigate("explorer", { view: "block", index: query })
		} else {
			// Try as block hash
			const blockResult = await api.explorer.getBlock(query)
			if (blockResult.success && blockResult.block) {
				hideLoading()
				router.navigate("explorer", { view: "block", hash: query })
				return
			}

			// Try as transaction hash
			const txResult = await api.explorer.getTransaction(query)
			if (txResult.success && txResult.transaction) {
				hideLoading()
				router.navigate("explorer", { view: "transaction", hash: query })
				return
			}

			hideLoading()
			toastError("No results found")
		}
	} catch (error) {
		hideLoading()
		toastError("Search failed: " + error.message)
	}
}

async function renderBlockDetail(container, identifier) {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <button class="btn btn-ghost" onclick="router.navigate('explorer')" style="margin-bottom: var(--space-2);">
                    ← Back to Explorer
                </button>
                <h1 class="page-title">Block Details</h1>
            </div>
        </div>
        <div class="card animate-fade-in-up" id="block-details">
            <div class="empty-state" style="padding: var(--space-6);">
                <div class="loader-spinner"></div>
                <p style="color: var(--text-muted); margin-top: var(--space-4);">Loading block...</p>
            </div>
        </div>
    `

	try {
		const result = await api.explorer.getBlock(identifier)
		const detailsEl = document.getElementById("block-details")

		if (!result.success || !result.block) {
			detailsEl.innerHTML = `
                <div class="alert alert-error">
                    <span class="alert-icon">⚠️</span>
                    <div>Block not found</div>
                </div>
            `
			return
		}

		const block = result.block

		detailsEl.innerHTML = `
            <div style="margin-bottom: var(--space-6);">
                <span class="badge badge-success">Confirmed</span>
            </div>
            
            <div class="table-container" style="margin-bottom: var(--space-6);">
                <table class="table">
                    <tbody>
                        <tr>
                            <td style="color: var(--text-muted); width: 200px;">Block Height</td>
                            <td><strong>#${block.index}</strong></td>
                        </tr>
                        <tr>
                            <td style="color: var(--text-muted);">Hash</td>
                            <td><code style="font-size: var(--text-sm);">${block.hash}</code></td>
                        </tr>
                        <tr>
                            <td style="color: var(--text-muted);">Timestamp</td>
                            <td>${formatTimestamp(block.timestamp)}</td>
                        </tr>
                        <tr>
                            <td style="color: var(--text-muted);">Transactions</td>
                            <td>${block.tx_count} transaction(s)</td>
                        </tr>
                        <tr>
                            <td style="color: var(--text-muted);">Validator</td>
                            <td>
                                <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${block.validator}' })" 
                                   style="color: var(--accent-primary);">
                                    ${formatAddress(block.validator)}
                                </a>
                            </td>
                        </tr>
                        <tr>
                            <td style="color: var(--text-muted);">Parent Hash</td>
                            <td><code style="font-size: var(--text-xs);">${block.previous_hash}</code></td>
                        </tr>
                    </tbody>
                </table>
            </div>
            
            <h3 style="margin-bottom: var(--space-4);">Transactions</h3>
            <div class="list" id="block-transactions"></div>
        `

		const txList = document.getElementById("block-transactions")

		if (!block.transactions || block.transactions.length === 0) {
			txList.innerHTML =
				'<p style="color: var(--text-muted);">No transactions in this block</p>'
		} else {
			txList.innerHTML = block.transactions
				.map(
					(tx) => `
                <div class="list-item" onclick="router.navigate('explorer', { view: 'transaction', hash: '${tx.hash || ""}' })">
                    <div class="list-item-icon">${getTransactionIcon(tx.type)}</div>
                    <div class="list-item-content">
                        <div class="list-item-title">${escapeHtml(tx.type)}</div>
                        <div class="list-item-subtitle">From: ${formatAddress(tx.principal_id)}</div>
                    </div>
                </div>
            `,
				)
				.join("")
		}
	} catch (error) {
		document.getElementById("block-details").innerHTML = `
            <div class="alert alert-error">
                <span class="alert-icon">⚠️</span>
                <div>Error: ${escapeHtml(error.message)}</div>
            </div>
        `
	}
}

async function renderTransactionDetail(container, txHash) {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <button class="btn btn-ghost" onclick="router.navigate('explorer')" style="margin-bottom: var(--space-2);">
                    ← Back to Explorer
                </button>
                <h1 class="page-title">Transaction Details</h1>
            </div>
        </div>
        <div class="card animate-fade-in-up" id="tx-details">
            <div class="empty-state" style="padding: var(--space-6);">
                <div class="loader-spinner"></div>
                <p style="color: var(--text-muted); margin-top: var(--space-4);">Loading transaction...</p>
            </div>
        </div>
    `

	try {
		const result = await api.explorer.getTransaction(txHash)
		const detailsEl = document.getElementById("tx-details")

		if (!result.success || !result.transaction) {
			detailsEl.innerHTML = `
                <div class="alert alert-error">
                    <span class="alert-icon">⚠️</span>
                    <div>Transaction not found. It might not be indexed yet, try searching for the block number directly.</div>
                </div>
            `
			return
		}

		const tx = result.transaction
		const statusClass =
			tx.status === "MINED" ? "badge-success" : "badge-warning"

		// Helper to format values
		const formatValue = (val) =>
			val ? val : '<span style="color: var(--text-muted);">0</span>'

		// Detect Transaction Type and Format Action
		let actionDisplay = ""
		if (tx.type === "TRANSFER") {
			actionDisplay = `
                <div class="tx-action-card">
                    <span class="badg badge-neutral">TRANSFER</span>
                    <div style="display: flex; align-items: center; gap: var(--space-2); margin-top: var(--space-2);">
                        <span style="color: var(--text-muted);">From</span> 
                        <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${tx.principal_id}' })" class="link-mono">${formatAddress(tx.principal_id)}</a>
                        <span style="color: var(--text-muted);">To</span>
                        <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${tx.payload.receiver}' })" class="link-mono">${formatAddress(tx.payload.receiver)}</a>
                    </div>
                    <div style="margin-top: var(--space-2); font-size: var(--text-xl); font-weight: bold;">
                        ${formatNumber(tx.payload.amount, 6)} COIN
                    </div>
                </div>
            `
		} else if (tx.type === "CALL") {
			actionDisplay = `
                <div class="tx-action-card">
                    <span class="badge badge-info status-badge">CONTRACT CALL</span>
                    <div style="display: flex; align-items: center; gap: var(--space-2); margin-top: var(--space-2);">
                        <span style="color: var(--text-muted);">Interacted With (To):</span> 
                        <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${tx.payload.contract}' })" class="link-mono">${formatAddress(tx.payload.contract)}</a>
                    </div>
                    <div style="margin-top: var(--space-2); font-family: var(--font-mono); background: var(--bg-tertiary); padding: var(--space-2); border-radius: var(--radius-sm); display: inline-block;">
                        Method: <strong>${tx.payload.method}</strong>
                    </div>
                </div>
            `
		} else if (tx.type === "DEPLOY") {
			// Calculate contract address if not present
			const contractAddr =
				tx.contract_address || tx.payload?.contract_address || null
			actionDisplay = `
                <div class="tx-action-card">
                    <span class="badge badge-warning status-badge">CONTRACT CREATION</span>
                    <div style="margin-top: var(--space-2);">
                        <span style="color: var(--text-muted);">Creator:</span> 
                        <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${tx.principal_id}' })" class="link-mono">${formatAddress(tx.principal_id)}</a>
                    </div>
                    ${
											contractAddr
												? `
                    <div style="margin-top: var(--space-2);">
                        <span style="color: var(--text-muted);">Contract Address:</span> 
                        <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${contractAddr}' })" class="link-mono" style="color: var(--color-success);">${contractAddr}</a>
                        <button class="btn-icon-only" onclick="copyToClipboard('${contractAddr}')" style="margin-left: var(--space-1);">📋</button>
                    </div>
                    `
												: `
                    <div style="margin-top: var(--space-2); font-size: var(--text-sm); color: var(--text-muted);">
                        Created a new smart contract
                    </div>
                    `
										}
                </div>
            `
		} else {
			actionDisplay = `
                <div class="tx-action-card">
                    <span class="badge badge-neutral">${tx.type}</span>
                    <div style="margin-top: var(--space-2);">
                        From: <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${tx.principal_id}' })" class="link-mono">${formatAddress(tx.principal_id)}</a>
                    </div>
                </div>
            `
		}

		detailsEl.innerHTML = `
            <!-- Top Summary -->
            <div style="margin-bottom: var(--space-6);">
                <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: var(--space-4);">
                    <h3 style="word-break: break-all; font-size: var(--text-lg);">Tx Hash: <span style="color: var(--text-muted);">${tx.hash}</span></h3>
                    <span class="badge ${statusClass}">${tx.status}</span>
                </div>
                 ${
										tx.error
											? `
                    <div class="alert alert-error" style="margin-top: var(--space-4);">
                        <span class="alert-icon">⚠️</span>
                        <div><strong>Error:</strong> ${escapeHtml(tx.error)}</div>
                    </div>
                `
											: ""
									}
            </div>

            <!-- Action Card -->
            ${actionDisplay}
            
            <!-- Details Tabs -->
            <div class="tabs" style="margin-top: var(--space-6); border-bottom: 1px solid var(--border-color);">
                <button class="tab-item active" onclick="switchTab(this, 'tab-overview')">Overview</button>
                <button class="tab-item" onclick="switchTab(this, 'tab-logs')">Logs (${tx.events ? tx.events.length : 0})</button>
                <button class="tab-item" onclick="switchTab(this, 'tab-data')">Input Data</button>
            </div>

            <!-- Tab Content: Overview -->
            <div id="tab-overview" class="tab-content active" style="padding-top: var(--space-4);">
                 <div class="table-container">
                    <table class="table">
                        <tbody>
                            <tr>
                                <td style="color: var(--text-muted); width: 200px;">Block Height</td>
                                <td>
                                    <a href="#" onclick="router.navigate('explorer', { view: 'block', index: ${tx.block_index} })" 
                                       style="color: var(--accent-primary);">
                                        #${tx.block_index}
                                    </a>
                                </td>
                            </tr>
                            <tr>
                                <td style="color: var(--text-muted);">Timestamp</td>
                                <td>${formatTimestamp(tx.timestamp)} (${formatRelativeTime(tx.timestamp)})</td>
                            </tr>
                            <tr>
                                <td style="color: var(--text-muted);">From</td>
                                <td>
                                    <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${tx.principal_id}' })" 
                                       style="color: var(--accent-primary);">
                                        ${tx.principal_id}
                                    </a>
                                </td>
                            </tr>
                            ${
															tx.type === "TRANSFER"
																? `
                            <tr>
                                <td style="color: var(--text-muted);">To</td>
                                <td>
                                    <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${tx.payload.receiver}' })" 
                                       style="color: var(--accent-primary);">
                                        ${tx.payload.receiver}
                                    </a>
                                </td>
                            </tr>
                            <tr>
                                <td style="color: var(--text-muted);">Value</td>
                                <td>${formatNumber(tx.payload.amount)} COIN</td>
                            </tr>
                            `
																: ""
														}
                             ${
																tx.type === "CALL"
																	? `
                             <tr>
                                <td style="color: var(--text-muted);">To (Contract)</td>
                                <td>
                                    <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${tx.payload.contract}' })" 
                                       style="color: var(--accent-primary);">
                                        ${tx.payload.contract}
                                    </a>
                                </td>
                            </tr>
                             `
																	: ""
															}
                        </tbody>
                    </table>
                </div>
            </div>

            <!-- Tab Content: Logs -->
            <div id="tab-logs" class="tab-content" style="padding-top: var(--space-4); display: none;">
                 ${
										tx.events && tx.events.length > 0
											? `
                    <div class="list">
                        ${tx.events
													.map(
														(e, i) => `
                        <div class="list-item" style="background: var(--bg-tertiary);">
                            <div style="background: var(--accent-surface); color: var(--accent-primary); width: 32px; height: 32px; display: flex; align-items: center; justify-content: center; border-radius: 50%; font-weight: bold; font-size: var(--text-sm);">
                                ${i}
                            </div>
                            <div class="list-item-content">
                                <div class="list-item-title" style="color: var(--accent-primary);">${escapeHtml(e.event_name)}</div>
                                <div class="list-item-subtitle" style="margin-bottom: var(--space-2);">Address: <a href="#" onclick="router.navigate('explorer', { view: 'address', address: '${e.contract_address}' })" class="link-mono">${formatAddress(e.contract_address)}</a></div>
                                
                                ${
																	e.args && Object.keys(e.args).length > 0
																		? `
                                <div style="background: var(--bg-primary); padding: var(--space-3); border-radius: var(--radius-sm); border: 1px solid var(--border-color);">
                                     ${Object.entries(e.args)
																				.map(
																					([k, v]) => `
                                        <div style="display: flex; gap: var(--space-2); margin-bottom: 4px; font-family: var(--font-mono); font-size: var(--text-xs);">
                                            <span style="color: var(--text-muted);">${k}:</span>
                                            <span style="word-break: break-all;">${v}</span>
                                        </div>
                                     `,
																				)
																				.join("")}
                                </div>
                                `
																		: '<span style="color: var(--text-muted); font-size: var(--text-xs);">No arguments</span>'
																}
                            </div>
                        </div>
                    `,
													)
													.join("")}
                    </div>
                `
											: '<div class="empty-state" style="padding: var(--space-6);"><p style="color: var(--text-muted);">No logs emitted</p></div>'
									}
            </div>
            
            <!-- Tab Content: Data -->
            <div id="tab-data" class="tab-content" style="padding-top: var(--space-4); display: none;">
                <div style="margin-bottom: var(--space-4);">
                    <h4 style="margin-bottom: var(--space-2);">Payload Data</h4>
                    <pre style="background: var(--bg-tertiary); padding: var(--space-4); border-radius: var(--radius-lg); overflow-x: auto; font-size: var(--text-sm); font-family: var(--font-mono);">${JSON.stringify(tx.payload, null, 2)}</pre>
                </div>
            </div>
        `

		// Add tab switching logic locally if not global
		// We'll attach it to the window or just inline logic
		window.switchTab = function (btn, tabId) {
			// Remove active class from all buttons and content
			btn.parentElement
				.querySelectorAll(".tab-item")
				.forEach((b) => b.classList.remove("active"))
			const container = btn.closest("#tx-details")
			container
				.querySelectorAll(".tab-content")
				.forEach((c) => (c.style.display = "none"))

			// Activate
			btn.classList.add("active")
			const target = container.querySelector("#" + tabId)
			if (target) target.style.display = "block"
		}
	} catch (error) {
		console.error(error)
		document.getElementById("tx-details").innerHTML = `
            <div class="alert alert-error">
                <span class="alert-icon">⚠️</span>
                <div>Error: ${escapeHtml(error.message)}</div>
            </div>
        `
	}
}

async function renderAddressDetail(container, address) {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <button class="btn btn-ghost" onclick="router.navigate('explorer')" style="margin-bottom: var(--space-2);">
                    ← Back to Explorer
                </button>
                <h1 class="page-title">Address Details</h1>
            </div>
        </div>
        <div class="card animate-fade-in-up" id="address-details">
            <div class="empty-state" style="padding: var(--space-6);">
                <div class="loader-spinner"></div>
                <p style="color: var(--text-muted); margin-top: var(--space-4);">Loading address...</p>
            </div>
        </div>
    `

	try {
		const result = await api.explorer.getAddress(address)
		const detailsEl = document.getElementById("address-details")

		if (!result.success) {
			detailsEl.innerHTML = `
                <div class="alert alert-error">
                    <span class="alert-icon">⚠️</span>
                    <div>Error loading address</div>
                </div>
            `
			return
		}

		const account = result.account
		const isContract = account.is_contract

		detailsEl.innerHTML = `
            <div style="display: flex; align-items: center; gap: var(--space-4); margin-bottom: var(--space-6);">
                <div style="width: 64px; height: 64px; background: var(--accent-gradient); border-radius: var(--radius-xl); display: flex; align-items: center; justify-content: center; font-size: 2rem;">
                    ${isContract ? "📝" : "👤"}
                </div>
                <div>
                    <div style="display: flex; align-items: center; gap: var(--space-2);">
                        <code style="font-size: var(--text-lg);">${address}</code>
                        <button class="btn-icon-only" onclick="copyToClipboard('${address}')">📋</button>
                    </div>
                    <span class="badge ${isContract ? "badge-info" : "badge-neutral"}" style="margin-top: var(--space-2);">
                        ${isContract ? "Contract" : "Wallet"}
                    </span>
                </div>
            </div>
            
            <div class="grid grid-2" style="margin-bottom: var(--space-6);">
                <div class="card" style="background: var(--bg-tertiary);">
                    <p style="color: var(--text-muted); font-size: var(--text-sm);">Balance</p>
                    <p style="font-size: var(--text-2xl); font-weight: var(--font-bold); color: var(--color-success);">
                        ${formatNumber(account.balance, 4)} COIN
                    </p>
                </div>
                <div class="card" style="background: var(--bg-tertiary);">
                    <p style="color: var(--text-muted); font-size: var(--text-sm);">Nonce</p>
                    <p style="font-size: var(--text-2xl); font-weight: var(--font-bold);">
                        ${account.nonce}
                    </p>
                </div>
            </div>
            
            ${
							isContract && account.data && account.data.code
								? `
                <h4 style="margin-bottom: var(--space-3);">Contract Bytecode</h4>
                <pre style="background: var(--bg-tertiary); padding: var(--space-4); border-radius: var(--radius-lg); overflow-x: auto; font-size: var(--text-xs); max-height: 200px;">${escapeHtml(account.data.code.substring(0, 500))}${account.data.code.length > 500 ? "..." : ""}</pre>
                
                ${
									account.data.storage
										? `
                    <h4 style="margin: var(--space-6) 0 var(--space-3) 0;">Contract Storage</h4>
                    <pre style="background: var(--bg-tertiary); padding: var(--space-4); border-radius: var(--radius-lg); overflow-x: auto; font-size: var(--text-xs); max-height: 300px;">${JSON.stringify(account.data.storage, null, 2)}</pre>
                `
										: ""
								}
            `
								: ""
						}
        `
	} catch (error) {
		document.getElementById("address-details").innerHTML = `
            <div class="alert alert-error">
                <span class="alert-icon">⚠️</span>
                <div>Error: ${escapeHtml(error.message)}</div>
            </div>
        `
	}
}

// Make functions globally available
window.explorerSearch = explorerSearch
window.loadExplorerData = loadExplorerData
