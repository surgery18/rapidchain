/**
 * RapidChain Wallet - Python API Wrapper
 * Clean interface to communicate with Python backend via PyWebView
 */

// Wait for PyWebView to be ready
let pywebviewReady = false

window.addEventListener("pywebviewready", () => {
	pywebviewReady = true
	console.log("PyWebView API ready")
	if (window.onPyWebViewReady) {
		window.onPyWebViewReady()
	}
})

/**
 * API wrapper object providing clean interface to Python methods
 */
const api = {
	/**
	 * Check if PyWebView is ready
	 */
	isReady() {
		return pywebviewReady && window.pywebview && window.pywebview.api
	},

	/**
	 * Wait for PyWebView to be ready
	 */
	async waitForReady() {
		if (this.isReady()) return

		return new Promise((resolve) => {
			const check = () => {
				if (this.isReady()) {
					resolve()
				} else {
					setTimeout(check, 100)
				}
			}
			check()
		})
	},

	// ==================== WALLET ====================
	wallet: {
		async checkExists() {
			await api.waitForReady()
			return await window.pywebview.api.check_wallet_exists()
		},

		async create() {
			await api.waitForReady()
			return await window.pywebview.api.create_wallet()
		},

		async restore(mnemonic) {
			await api.waitForReady()
			return await window.pywebview.api.restore_wallet(mnemonic)
		},

		async getInfo() {
			await api.waitForReady()
			return await window.pywebview.api.get_wallet_info()
		},

		async transfer(receiver, amount) {
			await api.waitForReady()
			return await window.pywebview.api.transfer(receiver, amount)
		},
	},

	// ==================== CONTRACTS ====================
	contracts: {
		async deploy(
			code,
			name,
			constructorArgs = null,
			asApp = null,
			appKey = null,
		) {
			await api.waitForReady()
			return await window.pywebview.api.deploy_contract(
				code,
				name,
				constructorArgs,
				asApp,
				appKey,
			)
		},

		async call(contract, method, args) {
			await api.waitForReady()
			return await window.pywebview.api.call_contract(
				contract,
				method,
				JSON.stringify(args),
			)
		},

		async exec(contract, method, args) {
			await api.waitForReady()
			return await window.pywebview.api.exec_contract(
				contract,
				method,
				JSON.stringify(args),
			)
		},

		async getAbi(address) {
			await api.waitForReady()
			return await window.pywebview.api.get_contract_abi(address)
		},

		async getDeployed() {
			await api.waitForReady()
			return await window.pywebview.api.get_deployed_contracts()
		},

		async save(name, address) {
			await api.waitForReady()
			return await window.pywebview.api.save_contract(name, address)
		},
	},

	// ==================== EXPLORER ====================
	explorer: {
		async getLatestBlock() {
			await api.waitForReady()
			return await window.pywebview.api.get_latest_block()
		},

		async getBlock(identifier) {
			await api.waitForReady()
			return await window.pywebview.api.get_block(identifier)
		},

		async getLatestBlocks(count = 10) {
			await api.waitForReady()
			return await window.pywebview.api.get_latest_blocks(count)
		},

		async getTransaction(txHash) {
			await api.waitForReady()
			return await window.pywebview.api.get_transaction(txHash)
		},

		async getAddress(address) {
			await api.waitForReady()
			return await window.pywebview.api.get_address(address)
		},

		async getMyTransactions(limit = 20) {
			await api.waitForReady()
			return await window.pywebview.api.get_my_transactions(limit)
		},
	},

	// ==================== TOKENS ====================
	tokens: {
		async getBalance(tokenAddress, owner = null) {
			await api.waitForReady()
			return await window.pywebview.api.get_token_balance(tokenAddress, owner)
		},

		async transfer(tokenAddress, receiver, amount) {
			await api.waitForReady()
			return await window.pywebview.api.transfer_token(
				tokenAddress,
				receiver,
				amount,
			)
		},

		async getKnownContracts() {
			await api.waitForReady()
			return await window.pywebview.api.get_known_contracts()
		},

		async addKnownContract(address, name, type = "other") {
			await api.waitForReady()
			return await window.pywebview.api.add_known_contract(address, name, type)
		},
	},

	// ==================== NFTs ====================
	nfts: {
		async getBalance(nftAddress, owner = null) {
			await api.waitForReady()
			return await window.pywebview.api.get_nft_balance(nftAddress, owner)
		},

		async getMetadata(nftAddress, tokenId) {
			await api.waitForReady()
			return await window.pywebview.api.get_nft_metadata(nftAddress, tokenId)
		},

		async transfer(nftAddress, receiver, tokenId) {
			await api.waitForReady()
			return await window.pywebview.api.transfer_nft(
				nftAddress,
				receiver,
				tokenId,
			)
		},
	},

	// ==================== DATA ====================
	data: {
		async store(key, value) {
			await api.waitForReady()
			return await window.pywebview.api.store_data(key, value)
		},

		async get(key, address = null) {
			await api.waitForReady()
			return await window.pywebview.api.get_data(key, address)
		},

		async getKeys() {
			await api.waitForReady()
			return await window.pywebview.api.get_data_keys()
		},
	},

	// ==================== ADMIN ====================
	admin: {
		async isUnlocked() {
			await api.waitForReady()
			return await window.pywebview.api.admin_is_unlocked()
		},

		async unlock(mnemonic) {
			await api.waitForReady()
			return await window.pywebview.api.admin_unlock(mnemonic)
		},

		async lock() {
			await api.waitForReady()
			return await window.pywebview.api.admin_lock()
		},

		async getSystemBalance() {
			await api.waitForReady()
			return await window.pywebview.api.admin_get_system_balance()
		},

		async fundWallet(target, amount) {
			await api.waitForReady()
			return await window.pywebview.api.admin_fund_wallet(target, amount)
		},
	},

	// ==================== DAPP CONNECTIONS ====================
	dapp: {
		async getPendingRequests() {
			await api.waitForReady()
			return await window.pywebview.api.get_pending_requests()
		},

		async approveConnection(requestId) {
			await api.waitForReady()
			return await window.pywebview.api.approve_connection(requestId)
		},

		async rejectConnection(requestId) {
			await api.waitForReady()
			return await window.pywebview.api.reject_connection(requestId)
		},

		async approveTransaction(requestId) {
			await api.waitForReady()
			return await window.pywebview.api.approve_transaction(requestId)
		},

		async rejectTransaction(requestId) {
			await api.waitForReady()
			return await window.pywebview.api.reject_transaction(requestId)
		},

		async getConnectedApps() {
			await api.waitForReady()
			return await window.pywebview.api.get_connected_apps()
		},

		async disconnectApp(origin) {
			await api.waitForReady()
			return await window.pywebview.api.disconnect_app(origin)
		},
	},
}

// Make api globally available
window.api = api
