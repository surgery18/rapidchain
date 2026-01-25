/**
 * Data Storage Page
 */
router.register("data", async (container) => {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">Data Storage</h1>
                <p class="page-subtitle">Store and retrieve on-chain data</p>
            </div>
        </div>
        
        <div class="grid grid-2 animate-fade-in-up">
            <!-- Store Data -->
            <div class="card">
                <h3 style="margin-bottom: var(--space-5);">💾 Store Data</h3>
                
                <div class="form-group">
                    <label for="store-key">Key</label>
                    <input type="text" id="store-key" class="form-control" placeholder="Enter a unique key">
                </div>
                
                <div class="form-group">
                    <label for="store-value">Value</label>
                    <textarea id="store-value" class="form-control" rows="4" placeholder="Enter data to store"></textarea>
                </div>
                
                <button class="btn btn-primary" onclick="storeData()">
                    Store on Blockchain
                </button>
            </div>
            
            <!-- Retrieve Data -->
            <div class="card">
                <h3 style="margin-bottom: var(--space-5);">📥 Retrieve Data</h3>
                
                <div class="form-group">
                    <label for="get-key">Key</label>
                    <div style="display: flex; gap: var(--space-2);">
                        <input type="text" id="get-key" class="form-control" placeholder="Enter key to retrieve">
                        <select id="key-history" class="form-control" style="width: 150px;" onchange="selectHistoryKey()">
                            <option value="">History</option>
                        </select>
                    </div>
                </div>
                
                <div class="form-group">
                    <label for="get-address">Address (optional)</label>
                    <input type="text" id="get-address" class="form-control" placeholder="Leave empty for your address">
                </div>
                
                <button class="btn btn-secondary" onclick="getData()" style="margin-bottom: var(--space-4);">
                    Retrieve Data
                </button>
                
                <div id="data-result" style="display: none;">
                    <label>Result</label>
                    <div class="card" style="background: var(--bg-tertiary); padding: var(--space-4);">
                        <pre id="data-result-value" style="margin: 0; font-family: var(--font-mono); font-size: var(--text-sm); white-space: pre-wrap; word-break: break-all;"></pre>
                    </div>
                </div>
            </div>
        </div>
        
        <!-- Stored Keys -->
        <div class="card animate-fade-in-up stagger-2" style="margin-top: var(--space-6);">
            <div class="card-header">
                <span class="card-title">🔑 Your Stored Keys</span>
                <button class="btn btn-ghost btn-sm" onclick="loadDataKeys()">Refresh</button>
            </div>
            <div id="stored-keys" class="list">
                <p style="color: var(--text-muted); padding: var(--space-4);">Loading...</p>
            </div>
        </div>
    `

	loadDataKeys()
})

async function loadDataKeys() {
	const keysContainer = document.getElementById("stored-keys")
	const historySelect = document.getElementById("key-history")

	try {
		const result = await api.data.getKeys()

		if (!result.success || !result.keys || result.keys.length === 0) {
			keysContainer.innerHTML = `
                <div class="empty-state" style="padding: var(--space-4);">
                    <p style="color: var(--text-muted);">No data keys stored yet</p>
                </div>
            `
			return
		}

		// Update history dropdown
		historySelect.innerHTML =
			'<option value="">History</option>' +
			result.keys
				.map(
					(key) =>
						`<option value="${escapeHtml(key)}">${escapeHtml(key)}</option>`,
				)
				.join("")

		// Show keys list
		keysContainer.innerHTML = result.keys
			.map(
				(key) => `
            <div class="list-item">
                <div class="list-item-icon">🔑</div>
                <div class="list-item-content">
                    <div class="list-item-title">${escapeHtml(key)}</div>
                </div>
                <div class="list-item-meta">
                    <button class="btn btn-ghost btn-sm" onclick="quickRetrieve('${escapeHtml(key)}')">Retrieve</button>
                </div>
            </div>
        `,
			)
			.join("")
	} catch (error) {
		keysContainer.innerHTML = `
            <div class="alert alert-error" style="margin: var(--space-4);">
                <span class="alert-icon">⚠️</span>
                <div>${escapeHtml(error.message)}</div>
            </div>
        `
	}
}

function selectHistoryKey() {
	const value = document.getElementById("key-history").value
	if (value) {
		document.getElementById("get-key").value = value
	}
}

function quickRetrieve(key) {
	document.getElementById("get-key").value = key
	getData()
}

async function storeData() {
	const key = document.getElementById("store-key").value.trim()
	const value = document.getElementById("store-value").value.trim()

	if (!key) {
		toastError("Please enter a key")
		return
	}

	if (!value) {
		toastError("Please enter a value")
		return
	}

	showConfirmation(
		"Confirm Data Storage",
		[
			{ label: "Key", value: key },
			{ label: "Value Size", value: `${value.length} bytes` },
			{
				label: "Value Preview",
				value: value.length > 50 ? value.substring(0, 50) + "..." : value,
			},
		],
		async () => {
			showLoading("Storing data on blockchain...")

			try {
				const result = await api.data.store(key, value)
				hideLoading()

				if (result.success) {
					toastSuccess("Data stored successfully!")
					document.getElementById("store-key").value = ""
					document.getElementById("store-value").value = ""
					loadDataKeys()
				} else {
					toastError(result.error || result.message || "Failed to store data")
				}
			} catch (error) {
				hideLoading()
				toastError("Error: " + error.message)
			}
		},
	)
}

async function getData() {
	const key = document.getElementById("get-key").value.trim()
	const address = document.getElementById("get-address").value.trim() || null

	if (!key) {
		toastError("Please enter a key")
		return
	}

	const resultContainer = document.getElementById("data-result")
	const resultValue = document.getElementById("data-result-value")

	resultContainer.style.display = "block"
	resultValue.textContent = "Loading..."

	try {
		const result = await api.data.get(key, address)

		if (result.success) {
			if (result.value !== null && result.value !== undefined) {
				resultValue.textContent = result.value
				toastSuccess("Data retrieved!")
			} else {
				resultValue.textContent = "(No data found for this key)"
			}
		} else {
			resultValue.textContent = "Error: " + (result.error || "Unknown error")
		}
	} catch (error) {
		resultValue.textContent = "Error: " + error.message
	}
}

window.loadDataKeys = loadDataKeys
window.selectHistoryKey = selectHistoryKey
window.quickRetrieve = quickRetrieve
window.storeData = storeData
window.getData = getData
