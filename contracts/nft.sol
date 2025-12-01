// NFT Contract - ERC721-style Non-Fungible Token
contract NFT {
    private Map<Integer, String> tokenOwners;
    private Map<Integer, String> tokenURIs;
    private Map<String, Integer> ownerTokenCounts;
    private Map<Integer, String> tokenApprovals;
    private Integer nextTokenId;
    public String name;
    public String symbol;

    event Transfer(String from, String to, Integer tokenId);
    event Approval(String owner, String approved, Integer tokenId);
    event Mint(String to, Integer tokenId, String uri);

    function initialize(String nftName, String nftSymbol) public {
        this.name = nftName;
        this.symbol = nftSymbol;
        this.nextTokenId = 1;
    }

    // Mint new NFT
    function mint(String to, String uri) public {
        Integer tokenId = this.nextTokenId;
        this.tokenOwners[tokenId] = to;
        this.tokenURIs[tokenId] = uri;
        this.ownerTokenCounts[to] = this.ownerTokenCounts[to] + 1;
        this.nextTokenId = this.nextTokenId + 1;
        
        emit Mint(to, tokenId, uri);
        emit Transfer("0x0", to, tokenId);
    }

    // Transfer NFT
    function transferFrom(String from, String to, Integer tokenId) public {
        String owner = this.tokenOwners[tokenId];
        require(owner == from);
        require(msg.sender == owner);
        
        this.tokenOwners[tokenId] = to;
        this.ownerTokenCounts[from] = this.ownerTokenCounts[from] - 1;
        this.ownerTokenCounts[to] = this.ownerTokenCounts[to] + 1;
        this.tokenApprovals[tokenId] = "0x0";
        
        emit Transfer(from, to, tokenId);
    }

    // Approve someone to transfer your NFT
    function approve(String approved, Integer tokenId) public {
        String owner = this.tokenOwners[tokenId];
        require(msg.sender == owner);
        
        this.tokenApprovals[tokenId] = approved;
        emit Approval(owner, approved, tokenId);
    }

    // Get owner of token
    function ownerOf(Integer tokenId) public view returns (String) {
        return this.tokenOwners[tokenId];
    }

    // Get token URI (metadata)
    function tokenURI(Integer tokenId) public view returns (String) {
        return this.tokenURIs[tokenId];
    }

    // Get balance of owner
    function balanceOf(String owner) public view returns (Integer) {
        return this.ownerTokenCounts[owner];
    }
}
