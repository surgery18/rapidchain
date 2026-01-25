/**
 * Contracts Page
 */
router.register("contracts", async (container) => {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">Contracts</h1>
                <p class="page-subtitle">Manage your deployed contracts</p>
            </div>
            <div style="display: flex; gap: var(--space-3);">
                <button class="btn btn-secondary" onclick="openModal('add-contract-modal')">
                    + Add Existing
                </button>
                <button class="btn btn-primary" onclick="router.navigate('deploy')">
                    🚀 Deploy New
                </button>
            </div>
        </div>
        
        <div class="card animate-fade-in-up" id="contracts-container">
            <div class="empty-state" style="padding: var(--space-8);">
                <div class="loader-spinner"></div>
                <p style="color: var(--text-muted); margin-top: var(--space-4);">Loading contracts...</p>
            </div>
        </div>

        <!-- Add Contract Modal -->
        <div id="add-contract-modal" class="modal">
            <div class="modal-backdrop" onclick="closeModal('add-contract-modal')"></div>
            <div class="modal-content">
                <div class="modal-header">
                    <h2>Add Existing Contract</h2>
                    <button class="modal-close" onclick="closeModal('add-contract-modal')">×</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label>Contract Name (Alias)</label>
                        <input type="text" id="add-contract-name" class="form-control" placeholder="MyContract">
                    </div>
                    <div class="form-group">
                        <label>Contract Address</label>
                        <input type="text" id="add-contract-address" class="form-control" placeholder="0x...">
                    </div>
                    <div style="display: flex; justify-content: flex-end; margin-top: var(--space-4);">
                        <button class="btn btn-primary" onclick="saveContract()">Save Contract</button>
                    </div>
                </div>
            </div>
        </div>
    `

	loadContracts()
})

/**
 * Contract Interaction Page
 */
router.register("contract-interaction", async (container, params) => {
	if (!params || !params.address) {
		router.navigate("contracts")
		return
	}

	const { address, name } = params

	// Initialize state
	currentContractAddress = address
	currentContractName = name
	currentAbi = []

	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div style="display: flex; align-items: center; gap: var(--space-3);">
                 <button class="btn btn-ghost" onclick="router.navigate('contracts')">
                    ← Back
                </button>
                <div>
                    <h1 class="page-title">${escapeHtml(name)}</h1>
                    <p class="page-subtitle" style="font-family: monospace;">${escapeHtml(address)}</p>
                </div>
            </div>
            <button class="btn btn-secondary" onclick="copyToClipboard('${address}')">
                📋 Copy Address
            </button>
        </div>
        
        <div class="card animate-fade-in-up" style="height: calc(100vh - 180px); padding: 0; display: flex; overflow: hidden;" id="interaction-container">
            <div class="empty-state" style="padding: var(--space-8); width: 100%;">
                <div class="loader-spinner"></div>
                <p style="color: var(--text-muted); margin-top: var(--space-4);">Loading contract ABI...</p>
            </div>
        </div>
    `

	loadContactAbi(address)
})

async function loadContracts() {
	const containerEl = document.getElementById("contracts-container")

	try {
		const result = await api.contracts.getDeployed()

		if (!result.success || !result.contracts || result.contracts.length === 0) {
			containerEl.innerHTML = `
                <div class="empty-state">
                    <div class="empty-state-icon">📝</div>
                    <h3 class="empty-state-title">No Contracts Deployed</h3>
                    <p class="empty-state-message">Deploy your first smart contract to get started</p>
                    <button class="btn btn-primary" style="margin-top: var(--space-4);" onclick="router.navigate('deploy')">
                        🚀 Deploy Contract
                    </button>
                </div>
            `
			return
		}

		const contracts = result.contracts
		let html = '<div class="list">'

		contracts.forEach((c) => {
			// Updated to navigate to page
			// Note: We need to escape quotes in the onclick
			const safeName = escapeHtml(c.alias).replace(/'/g, "\\'")
			const safeAddr = c.address

			html += `
                <div class="list-item">
                    <div class="list-item-icon" style="background: linear-gradient(135deg, #722ed1 0%, #2f54eb 100%); color: white;">📝</div>
                    <div class="list-item-content">
                        <div class="list-item-title">${escapeHtml(c.alias)}</div>
                        <div class="list-item-subtitle">${escapeHtml(c.address)}</div>
                    </div>
                    <div class="list-item-meta" style="display: flex; gap: var(--space-2);">
                        <button class="btn btn-ghost btn-sm" onclick="copyToClipboard('${safeAddr}')">📋</button>
                        <button class="btn btn-secondary btn-sm" 
                                onclick="router.navigate('contract-interaction', { address: '${safeAddr}', name: '${safeName}' })">
                            Interact
                        </button>
                        <button class="btn btn-ghost btn-sm" onclick="router.navigate('explorer', { view: 'address', address: '${safeAddr}' })">View</button>
                    </div>
                </div>
            `
		})

		html += "</div>"
		containerEl.innerHTML = html
	} catch (error) {
		containerEl.innerHTML = `
            <div class="alert alert-error">
                <span class="alert-icon">⚠️</span>
                <div>Failed to load contracts: ${escapeHtml(error.message)}</div>
            </div>
        `
	}
}

async function saveContract() {
	const name = document.getElementById("add-contract-name").value.trim()
	const address = document.getElementById("add-contract-address").value.trim()

	if (!name || !address) {
		toastError("Name and address are required")
		return
	}

	try {
		const result = await api.contracts.save(name, address)
		if (result.success) {
			closeModal("add-contract-modal")
			toastSuccess("Contract saved!")
			loadContracts()
		} else {
			toastError(result.error)
		}
	} catch (e) {
		toastError(e.message)
	}
}

// Global state for current interaction session
let currentAbi = []
let currentContractAddress = ""
let currentContractName = ""

async function loadContactAbi(address) {
	const container = document.getElementById("interaction-container")

	try {
		const result = await api.contracts.getAbi(address)

		if (!result.success || !result.abi || result.abi.length === 0) {
			renderManualInteraction(container, address)
			return
		}

		currentAbi = result.abi
		renderSplitView(container)
	} catch (error) {
		container.innerHTML = `
            <div class="alert alert-error" style="margin: var(--space-6);">
                <span class="alert-icon">⚠️</span>
                <div>Error: ${escapeHtml(error.message)}</div>
            </div>
        `
	}
}

function renderManualInteraction(container, address) {
	container.style.display = "block"
	container.style.padding = "var(--space-6)"
	container.style.overflowY = "auto"

	container.innerHTML = `
        <div class="alert alert-warning" style="margin-bottom: var(--space-6);">
            <span class="alert-icon">⚠️</span>
            <div>Could not load contract ABI. The contract may not be verified.</div>
        </div>
        <div class="form-group">
            <label>Contract Address</label>
            <input type="text" class="form-control" value="${address}" readonly>
        </div>
        <div class="form-group">
            <label>Manual Method Call</label>
            <input type="text" id="manual-method" class="form-control" placeholder="methodName">
        </div>
        <div class="form-group">
            <label>Arguments (JSON Array)</label>
            <input type="text" id="manual-args" class="form-control" placeholder="[]">
        </div>
        <div style="display: flex; gap: var(--space-3);">
            <button class="btn btn-secondary" onclick="manualCall('${address}')">Call (Read)</button>
            <button class="btn btn-primary" onclick="manualExec('${address}')">Execute (Write)</button>
        </div>
    `
}

function renderSplitView(container) {
	container.style.display = "flex"
	container.style.flexDirection = "row"

	// Left: Function List
	const leftPanel = `
        <div style="width: 300px; border-right: 1px solid var(--border-color); display: flex; flex-direction: column; background: var(--bg-secondary);">
            <div style="padding: var(--space-4); border-bottom: 1px solid var(--border-color);">
                <div class="form-group" style="margin-bottom: 0;">
                    <input type="text" class="form-control" placeholder="Search functions..." onkeyup="filterFunctions(this.value)">
                </div>
            </div>
            <div style="flex: 1; overflow-y: auto; padding: var(--space-2);" id="func-list">
                ${currentAbi
									.filter(
										(f) =>
											f.type !== "constructor" &&
											f.type !== "event" &&
											!f.name.includes("__"),
									)
									.map((f, index) => {
										const isView = f.view
										const icon = isView ? "READ" : "EXEC"
										const badgeClass = isView ? "badge-info" : "badge-warning"
										return `
                            <div class="list-item func-item" onclick="selectFunction(${index})" id="func-item-${index}" style="cursor: pointer; padding: var(--space-3); border-radius: var(--radius-md);">
                                <div style="display: flex; align-items: center; gap: var(--space-2);">
                                    <span class="badge ${badgeClass}" style="font-size: 10px; width: 40px; justify-content: center;">${icon}</span>
                                    <span style="font-weight: 500; font-size: var(--text-sm);" class="func-name">${escapeHtml(f.name)}</span>
                                </div>
                            </div>
                        `
									})
									.join("")}
            </div>
        </div>
    `

	// Right: Details
	const rightPanel = `
        <div style="flex: 1; display: flex; flex-direction: column; background: var(--bg-primary);">
            <div id="func-details" style="padding: var(--space-6); flex: 1; overflow-y: auto;">
                <div class="empty-state">
                    <p style="color: var(--text-muted);">Select a function to interact</p>
                </div>
            </div>
        </div>
    `

	container.innerHTML = leftPanel + rightPanel
}

window.filterFunctions = function (query) {
	const term = query.toLowerCase()
	document.querySelectorAll(".func-item").forEach((item) => {
		const name = item.querySelector(".func-name").textContent.toLowerCase()
		if (name.includes(term)) {
			item.style.display = "block"
		} else {
			item.style.display = "none"
		}
	})
}

window.selectFunction = function (index) {
	// Highlight selected
	document
		.querySelectorAll(".func-item")
		.forEach((el) => (el.style.background = "transparent"))
	const selectedItem = document.getElementById(`func-item-${index}`)
	if (selectedItem) selectedItem.style.background = "var(--bg-tertiary)"

	const func = currentAbi.filter(
		(f) =>
			f.type !== "constructor" && f.type !== "event" && !f.name.includes("__"),
	)[index]
	const details = document.getElementById("func-details")

	if (!func) return

	const isView = func.view

	let paramsHtml = ""
	if (func.params && func.params.length > 0) {
		paramsHtml = func.params
			.map((p, i) => {
				// Parse "Type name"
				const parts = p.split(" ")
				const type = parts[0]
				const name = parts.slice(1).join(" ")
				return `
            <div class="form-group">
                <label>${name} <span style="color: var(--text-muted); font-weight: normal;">(${type})</span></label>
                <div style="display: flex; gap: var(--space-2);">
                    <input type="text" class="form-control func-arg" data-index="${i}" placeholder="${type}">
                    ${
											type === "address"
												? `<button class="btn btn-secondary btn-sm" onclick="fillMyAddress(this)">Me</button>`
												: ""
										}
                </div>
            </div>
        `
			})
			.join("")
	} else {
		paramsHtml = `<p style="color: var(--text-muted); font-style: italic;">No parameters required</p>`
	}

	details.innerHTML = `
        <div style="margin-bottom: var(--space-6);">
            <div style="display: flex; align-items: center; justify-content: space-between; margin-bottom: var(--space-4);">
                <h2 style="margin: 0;">${escapeHtml(func.name)}</h2>
                <span class="badge ${isView ? "badge-info" : "badge-warning"}">${isView ? "Read-Only" : "Transaction"}</span>
            </div>
            
            <div class="card" style="padding: var(--space-5);">
                <h4 style="margin-bottom: var(--space-4);">Parameters</h4>
                ${paramsHtml}
                
                <div style="margin-top: var(--space-5); display: flex; align-items: center; gap: var(--space-3);">
                    <button class="btn ${isView ? "btn-secondary" : "btn-primary"}" 
                            onclick="executeCurrentFunction('${func.name}', ${isView})">
                        ${isView ? "Call Function" : "Execute Transaction"}
                    </button>
                </div>
            </div>

            <div id="execution-result" style="margin-top: var(--space-5);"></div>
        </div>
    `
}

window.fillMyAddress = async function (btn) {
	try {
		const info = await api.wallet.getInfo()
		if (info.success) {
			const input = btn.previousElementSibling
			input.value = info.address
		}
	} catch (e) {
		console.error(e)
	}
}

window.executeCurrentFunction = async function (methodName, isView) {
	const inputs = document.querySelectorAll(".func-arg")
	let args = []

	// Collect args
	for (const input of inputs) {
		const val = input.value.trim()
		args.push(val)
	}

	const resultDiv = document.getElementById("execution-result")
	resultDiv.innerHTML =
		'<div class="loader-spinner" style="width: 20px; height: 20px;"></div>Processing...'

	try {
		let result
		if (isView) {
			result = await api.contracts.call(
				currentContractAddress,
				methodName,
				args,
			)
			if (result.success) {
				resultDiv.innerHTML = `
                    <div class="alert alert-success">
                        <strong>Result:</strong>
                        <pre style="margin-top: 10px; background: rgba(0,0,0,0.2); padding: 10px; border-radius: 4px; overflow-x: auto;">${JSON.stringify(result.result, null, 2)}</pre>
                    </div>
                `
			} else {
				throw new Error(result.error)
			}
		} else {
			showConfirmation(
				"Confirm Contract Execution",
				[
					{ label: "Contract", value: currentContractName || "Unknown" },
					{ label: "Address", value: formatAddress(currentContractAddress) },
					{ label: "Method", value: methodName },
					{ label: "Arguments", value: JSON.stringify(args) },
				],
				async () => {
					// We need to show loading inside the result div, but also keep the modal logic happy
					// The modal logic handles the button loading state.
					// We can update the result div to "Submitted" or "Pending"
					resultDiv.innerHTML =
						'<div class="loader-spinner" style="width: 20px; height: 20px;"></div>Signature pending...'

					try {
						const result = await api.contracts.exec(
							currentContractAddress,
							methodName,
							args,
						)

						if (result.success) {
							resultDiv.innerHTML = `
								<div class="alert alert-success">
									<strong>Transaction Sent!</strong>
									<div style="margin-top: 5px;">Hash: ${formatAddress(result.tx_hash)}</div>
								</div>
							`
						} else {
							resultDiv.innerHTML = `
								<div class="alert alert-error">
									<strong>Error:</strong> ${escapeHtml(result.error || result.message)}
								</div>
							`
							throw new Error(result.error || result.message)
						}
					} catch (e) {
						resultDiv.innerHTML = `
							<div class="alert alert-error">
								<strong>Error:</strong> ${escapeHtml(e.message)}
							</div>
						`
						throw e
					}
				},
			)
			// Return here to avoid falling through, although the original code had return logic
			return
		}
	} catch (e) {
		resultDiv.innerHTML = `
            <div class="alert alert-error">
                <strong>Error:</strong> ${escapeHtml(e.message)}
            </div>
        `
	}
}

// Manual execution function (was missing or needing implementation)
window.manualExec = async function (address) {
	const method = document.getElementById("manual-method").value.trim()
	const argsStr = document.getElementById("manual-args").value.trim()

	if (!method) {
		toastError("Method name required")
		return
	}

	let args = []
	try {
		args = argsStr ? JSON.parse(argsStr) : []
	} catch (e) {
		toastError("Invalid JSON args")
		return
	}

	showConfirmation(
		"Confirm Manual Execution",
		[
			{ label: "Contract", value: address },
			{ label: "Method", value: method },
			{ label: "Arguments", value: JSON.stringify(args) },
		],
		async () => {
			showLoading("Executing...")
			try {
				const result = await api.contracts.exec(address, method, args)
				hideLoading()

				if (result.success) {
					toastSuccess("Transaction sent: " + formatAddress(result.tx_hash))
				} else {
					toastError(result.error || "Failed")
				}
			} catch (e) {
				hideLoading()
				toastError(e.message)
			}
		},
	)
}

window.manualCall = async function (address) {
	const method = document.getElementById("manual-method").value.trim()
	const argsStr = document.getElementById("manual-args").value.trim()

	if (!method) {
		toastError("Method name required")
		return
	}

	let args = []
	try {
		args = argsStr ? JSON.parse(argsStr) : []
	} catch (e) {
		toastError("Invalid JSON args")
		return
	}

	showLoading("Calling...")
	try {
		const result = await api.contracts.call(address, method, args)
		hideLoading()

		if (result.success) {
			alert(JSON.stringify(result.result, null, 2))
		} else {
			toastError(result.error || "Failed")
		}
	} catch (e) {
		hideLoading()
		toastError(e.message)
	}
}
