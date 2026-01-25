/**
 * Deploy Contract Page
 */
router.register("deploy", async (container) => {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">Deploy Contract</h1>
                <p class="page-subtitle">Deploy a smart contract to the blockchain</p>
            </div>
        </div>
        
        <div class="grid" style="grid-template-columns: 1fr 380px; gap: var(--space-6);">
            <!-- Code Editor -->
            <div class="card animate-fade-in-up">
                <div class="card-header">
                    <span class="card-title">📝 Contract Code</span>
                    <div>
                        <button class="btn btn-ghost btn-sm" onclick="loadSampleContract()">Load Sample</button>
                        <button class="btn btn-secondary btn-sm" onclick="loadContractFile()">📂 Load File</button>
                    </div>
                </div>
                <textarea id="contract-code" class="code-editor" style="min-height: 400px;" 
                    placeholder="// Paste your Solidity-like contract code here
contract MyContract {
    uint256 public value;
    
    constructor(uint256 initialValue) {
        value = initialValue;
    }
    
    function setValue(uint256 newValue) public {
        value = newValue;
    }
}"></textarea>
            </div>
            
            <!-- Deployment Options -->
            <div class="animate-fade-in-up stagger-2">
                <div class="card" style="margin-bottom: var(--space-4);">
                    <h3 style="margin-bottom: var(--space-5);">Deployment Options</h3>
                    
                    <div class="form-group">
                        <label for="contract-name">Contract Name (Alias) *</label>
                        <input type="text" id="contract-name" class="form-control" placeholder="e.g. MyToken">
                        <p style="color: var(--text-muted); font-size: var(--text-xs); margin-top: var(--space-1);">
                            A friendly name to identify this contract
                        </p>
                    </div>
                    
                    <div id="constructor-params" style="margin-bottom: var(--space-4);">
                        <!-- Constructor params will be detected and shown here -->
                    </div>
                    
                    <button class="btn btn-secondary btn-sm" style="margin-bottom: var(--space-5);" onclick="detectConstructorParams()">
                        🔍 Detect Parameters
                    </button>
                    
                    <hr style="border-color: var(--border-subtle); margin: var(--space-5) 0;">
                    
                    <div class="form-group">
                        <label>Deploy As</label>
                        <div style="display: flex; flex-direction: column; gap: var(--space-2);">
                            <label style="display: flex; align-items: center; gap: var(--space-2); cursor: pointer;">
                                <input type="radio" name="deploy-as" value="wallet" checked onchange="toggleAppOptions()">
                                <span>My Wallet</span>
                            </label>
                            <label style="display: flex; align-items: center; gap: var(--space-2); cursor: pointer;">
                                <input type="radio" name="deploy-as" value="app" onchange="toggleAppOptions()">
                                <span>Application</span>
                            </label>
                        </div>
                    </div>
                    
                    <div id="app-options" style="display: none;">
                        <div class="form-group">
                            <label for="app-id">App ID</label>
                            <input type="text" id="app-id" class="form-control" placeholder="e.g. game:chess">
                        </div>
                        <div class="form-group">
                            <label for="app-key">App Private Key (Mnemonic)</label>
                            <textarea id="app-key" class="form-control" rows="2" placeholder="Enter 12-word mnemonic..."></textarea>
                        </div>
                    </div>
                </div>
                
                <button class="btn btn-primary btn-lg" style="width: 100%;" onclick="deployContract()">
                    🚀 Deploy Contract
                </button>
            </div>
        </div>
        
        <!-- File Input (hidden) -->
        <input type="file" id="file-input" style="display: none;" accept=".sol,.txt" onchange="handleFileLoad(event)">
    `
})

function loadSampleContract() {
	const sample = `// Simple Token Contract
contract SimpleToken {
    string public name;
    string public symbol;
    uint256 public totalSupply;
    mapping(address => uint256) public balanceOf;
    
    event Transfer(address from, address to, uint256 amount);
    
    constructor(string _name, string _symbol, uint256 _initialSupply) {
        name = _name;
        symbol = _symbol;
        totalSupply = _initialSupply;
        balanceOf[msg.sender] = _initialSupply;
    }
    
    function transfer(address to, uint256 amount) public returns (bool) {
        require(balanceOf[msg.sender] >= amount, "Insufficient balance");
        balanceOf[msg.sender] -= amount;
        balanceOf[to] += amount;
        emit Transfer(msg.sender, to, amount);
        return true;
    }
}`

	document.getElementById("contract-code").value = sample
	toastInfo("Sample contract loaded")
	detectConstructorParams()
}

function loadContractFile() {
	document.getElementById("file-input").click()
}

function handleFileLoad(event) {
	const file = event.target.files[0]
	if (!file) return

	const reader = new FileReader()
	reader.onload = (e) => {
		document.getElementById("contract-code").value = e.target.result
		toastSuccess("File loaded: " + file.name)
		detectConstructorParams()
	}
	reader.readAsText(file)
}

function detectConstructorParams() {
	const code = document.getElementById("contract-code").value
	const paramsContainer = document.getElementById("constructor-params")

	// Simple regex to find constructor
	const match = code.match(/constructor\s*\((.*?)\)/s)

	if (!match || !match[1].trim()) {
		paramsContainer.innerHTML = `
            <div class="alert alert-info" style="padding: var(--space-3);">
                <span style="font-size: var(--text-sm);">No constructor parameters detected</span>
            </div>
        `
		return
	}

	const paramsStr = match[1].trim()
	const params = paramsStr
		.split(",")
		.map((p) => {
			const parts = p.trim().split(/\s+/)
			return {
				type: parts[0],
				name: parts[1] || parts[0],
			}
		})
		.filter((p) => p.type)

	if (params.length === 0) {
		paramsContainer.innerHTML = `
            <div class="alert alert-info" style="padding: var(--space-3);">
                <span style="font-size: var(--text-sm);">No constructor parameters detected</span>
            </div>
        `
		return
	}

	paramsContainer.innerHTML = `
        <div class="alert alert-success" style="padding: var(--space-3); margin-bottom: var(--space-4);">
            <span style="font-size: var(--text-sm);">Found ${params.length} constructor parameter(s)</span>
        </div>
        ${params
					.map(
						(p, i) => `
            <div class="form-group">
                <label>${p.name} (${p.type})</label>
                <input type="text" class="form-control constructor-param" data-index="${i}" placeholder="Enter ${p.name}">
            </div>
        `,
					)
					.join("")}
    `
}

function toggleAppOptions() {
	const deployAs = document.querySelector(
		'input[name="deploy-as"]:checked',
	).value
	const appOptions = document.getElementById("app-options")
	appOptions.style.display = deployAs === "app" ? "block" : "none"
}

async function deployContract() {
	const code = document.getElementById("contract-code").value.trim()
	const name = document.getElementById("contract-name").value.trim()

	if (!code) {
		toastError("Please enter contract code")
		return
	}

	if (!name) {
		toastError("Please enter a contract name")
		return
	}

	// Gather constructor args
	const paramInputs = document.querySelectorAll(".constructor-param")
	let constructorArgs = null

	if (paramInputs.length > 0) {
		constructorArgs = []
		for (const input of paramInputs) {
			const val = input.value.trim()
			// Try to parse as number or keep as string
			if (/^\d+$/.test(val)) {
				constructorArgs.push(parseInt(val))
			} else if (/^\d+\.\d+$/.test(val)) {
				constructorArgs.push(parseFloat(val))
			} else {
				constructorArgs.push(val)
			}
		}
		constructorArgs = JSON.stringify(constructorArgs)
	}

	// Check deploy mode
	const deployAs = document.querySelector(
		'input[name="deploy-as"]:checked',
	).value
	let asApp = null
	let appKey = null

	if (deployAs === "app") {
		asApp = document.getElementById("app-id").value.trim()
		appKey = document.getElementById("app-key").value.trim()

		if (!asApp) {
			toastError("Please enter an App ID")
			return
		}
	}

	// Prepare confirmation details
	const details = [
		{ label: "Contract Name", value: name },
		{ label: "Code Size", value: `${code.length} bytes` },
		{
			label: "Deploy As",
			value: deployAs === "app" ? `App (${asApp})` : "My Wallet",
		},
	]

	if (constructorArgs) {
		details.push({ label: "Constructor Args", value: constructorArgs })
	}

	showConfirmation("Confirm Deployment", details, async () => {
		showLoading("Compiling and deploying contract...")

		try {
			const result = await api.contracts.deploy(
				code,
				name,
				constructorArgs,
				asApp,
				appKey,
			)
			hideLoading()

			if (result.success) {
				toastSuccess("Contract deployed successfully!")

				// Show result
				const address = result.contract_address || "Pending (check node logs)"

				openModal("deploy-success-modal")

				// Create success modal dynamically
				const existingModal = document.getElementById("deploy-success-modal")
				if (existingModal) existingModal.remove()

				const modal = document.createElement("div")
				modal.id = "deploy-success-modal"
				modal.className = "modal active"
				modal.innerHTML = `
						<div class="modal-backdrop" onclick="closeModal('deploy-success-modal')"></div>
						<div class="modal-content">
							<div class="modal-header">
								<h2>🎉 Deployment Successful!</h2>
								<button class="modal-close" onclick="closeModal('deploy-success-modal')">×</button>
							</div>
							<div class="modal-body">
								<div class="alert alert-success">
									<span class="alert-icon">✓</span>
									<div>Your contract has been deployed to the blockchain!</div>
								</div>
								<div class="form-group">
									<label>Contract Name</label>
									<input type="text" class="form-control" value="${escapeHtml(name)}" readonly>
								</div>
								<div class="form-group">
									<label>Transaction Hash</label>
									<div class="address-display">
										<code>${result.tx_hash || "N/A"}</code>
										<button class="btn-icon-only" onclick="copyToClipboard('${result.tx_hash || ""}')">📋</button>
									</div>
								</div>
								${
									result.contract_address
										? `
									<div class="form-group">
										<label>Contract Address</label>
										<div class="address-display">
											<code>${result.contract_address}</code>
											<button class="btn-icon-only" onclick="copyToClipboard('${result.contract_address}')">📋</button>
										</div>
									</div>
								`
										: ""
								}
							</div>
							<div class="modal-footer">
								<button class="btn btn-outline" onclick="closeModal('deploy-success-modal'); router.navigate('contracts');">View Contracts</button>
								<button class="btn btn-primary" onclick="closeModal('deploy-success-modal')">Close</button>
							</div>
						</div>
					`
				document.body.appendChild(modal)
			} else {
				toastError(result.error || result.message || "Deployment failed")
			}
		} catch (error) {
			hideLoading()
			toastError("Deployment failed: " + error.message)
		}
	})
}

window.loadSampleContract = loadSampleContract
window.loadContractFile = loadContractFile
window.handleFileLoad = handleFileLoad
window.detectConstructorParams = detectConstructorParams
window.toggleAppOptions = toggleAppOptions
window.deployContract = deployContract
