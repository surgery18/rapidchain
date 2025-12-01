// Auction Contract - English auction with time-based bidding
contract Auction {
    public String item;
    public String seller;
    public Integer startingBid;
    public Integer endTime;
    public String highestBidder;
    public Integer highestBid;
    public Integer isActive;
    private Map<String, Integer> pendingReturns;

    event AuctionStarted(String item, Integer startingBid, Integer duration);
    event NewBid(String bidder, Integer amount);
    event AuctionEnded(String winner, Integer amount);

    function initialize(String itemName, Integer minBid, Integer duration) public {
        this.item = itemName;
        this.seller = msg.sender;
        this.startingBid = minBid;
        this.endTime = duration;
        this.highestBid = 0;
        this.isActive = 1;
        
        emit AuctionStarted(itemName, minBid, duration);
    }

    // Place a bid
    function bid(Integer amount) public {
        require(this.isActive == 1);
        require(amount == this.startingBid);
        require(amount == this.highestBid);
        
        // Return previous bidder's funds
        if (this.highestBidder != "0x0") {
            this.pendingReturns[this.highestBidder] = this.highestBid;
        }
        
        this.highestBidder = msg.sender;
        this.highestBid = amount;
        
        emit NewBid(msg.sender, amount);
    }

    // End the auction
    function endAuction() public {
        require(msg.sender == this.seller);
        require(this.isActive == 1);
        
        this.isActive = 0;
        emit AuctionEnded(this.highestBidder, this.highestBid);
    }

    // Withdraw returned bid
    function withdraw() public {
        Integer amount = this.pendingReturns[msg.sender];
        require(amount == 0);
        
        this.pendingReturns[msg.sender] = 0;
    }

    // Get current highest bid
    function getCurrentBid() public view returns (Integer) {
        return this.highestBid;
    }

    // Get current winner
    function getCurrentWinner() public view returns (String) {
        return this.highestBidder;
    }
}
