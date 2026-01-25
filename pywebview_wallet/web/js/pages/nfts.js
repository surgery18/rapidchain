/**
 * NFTs Page
 */
router.register("nfts", async (container) => {
	container.innerHTML = `
        <div class="page-header animate-fade-in">
            <div>
                <h1 class="page-title">NFTs</h1>
                <p class="page-subtitle">Your NFT Collection</p>
            </div>
            <button class="btn btn-primary" onclick="openAddNFTModal()">
                + Add NFT Contract
            </button>
        </div>
        
        <div id="nft-gallery" class="animate-fade-in-up">
            <div class="card">
                <div class="empty-state">
                    <div class="loader-spinner"></div>
                    <p style="color: var(--text-muted); margin-top: var(--space-4);">Loading NFTs...</p>
                </div>
            </div>
        </div>
        
        <!-- Add NFT Modal -->
        <div id="add-nft-modal" class="modal">
            <div class="modal-backdrop" onclick="closeModal('add-nft-modal')"></div>
            <div class="modal-content">
                <div class="modal-header">
                    <h2>Add NFT Contract</h2>
                    <button class="modal-close" onclick="closeModal('add-nft-modal')">×</button>
                </div>
                <div class="modal-body">
                    <div class="form-group">
                        <label for="nft-address-input">NFT Contract Address</label>
                        <input type="text" id="nft-address-input" class="form-control" placeholder="0x...">
                    </div>
                </div>
                <div class="modal-footer">
                    <button class="btn btn-outline" onclick="closeModal('add-nft-modal')">Cancel</button>
                    <button class="btn btn-primary" onclick="addNFTContract()">Add Contract</button>
                </div>
            </div>
        </div>
    `

	loadNFTs()
})

async function loadNFTs() {
	const gallery = document.getElementById("nft-gallery")

	try {
		const result = await api.tokens.getKnownContracts()

		if (!result.success || !result.contracts) {
			showEmptyNFTs(gallery)
			return
		}

		// Filter for NFT contracts
		const nftContracts = result.contracts.filter((c) => c.type === "ERC721")

		if (nftContracts.length === 0) {
			showEmptyNFTs(gallery)
			return
		}

		let hasNFTs = false
		gallery.innerHTML =
			'<div class="grid grid-4" style="gap: var(--space-4);"></div>'
		const grid = gallery.querySelector(".grid")

		for (const contract of nftContracts) {
			const balanceResult = await api.nfts.getBalance(contract.address)
			const balance = balanceResult.success ? balanceResult.balance : 0

			if (balance > 0) {
				hasNFTs = true

				// Show NFT cards
				for (let i = 0; i < Math.min(balance, 10); i++) {
					grid.innerHTML += `
                        <div class="card hover-lift" style="cursor: pointer;" onclick="viewNFT('${contract.address}', ${i})">
                            <div style="aspect-ratio: 1; background: var(--bg-tertiary); border-radius: var(--radius-lg); display: flex; align-items: center; justify-content: center; font-size: 3rem; margin-bottom: var(--space-3);">
                                🖼️
                            </div>
                            <p style="font-weight: var(--font-semibold);">${escapeHtml(contract.name || "NFT")} #${i}</p>
                            <p style="font-size: var(--text-sm); color: var(--text-muted);">${formatAddress(contract.address)}</p>
                        </div>
                    `
				}
			}
		}

		if (!hasNFTs) {
			showEmptyNFTs(gallery)
		}
	} catch (error) {
		gallery.innerHTML = `
            <div class="alert alert-error">
                <span class="alert-icon">⚠️</span>
                <div>Failed to load NFTs: ${escapeHtml(error.message)}</div>
            </div>
        `
	}
}

function showEmptyNFTs(container) {
	container.innerHTML = `
        <div class="card">
            <div class="empty-state">
                <div class="empty-state-icon">🖼️</div>
                <h3 class="empty-state-title">No NFTs Yet</h3>
                <p class="empty-state-message">Add an NFT contract address to view your collection</p>
            </div>
        </div>
    `
}

function openAddNFTModal() {
	openModal("add-nft-modal")
}

async function addNFTContract() {
	const address = document.getElementById("nft-address-input").value.trim()

	if (!address || !address.startsWith("0x")) {
		toastError("Please enter a valid contract address")
		return
	}

	await api.tokens.addKnownContract(
		address,
		"NFT Collection " + address.substring(0, 6),
		"nft",
	)

	closeModal("add-nft-modal")
	toastSuccess("NFT contract added!")
	loadNFTs()
}

async function viewNFT(contractAddress, tokenId) {
	toastInfo("NFT details coming soon!")
}

window.loadNFTs = loadNFTs
window.openAddNFTModal = openAddNFTModal
window.addNFTContract = addNFTContract
window.viewNFT = viewNFT
