// Demo contract showing app, user, and wallet principal access controls
contract DemoPrincipals {
    // Storage
    public Integer appActionCount = 0;
    public Integer userActionCount = 0;
    public Integer walletActionCount = 0;
    public Map<address, Integer> balances;

    // Events
    event AppAction(address caller);
    event UserAction(address caller);
    event WalletAction(address caller);

    // Only callable by the APP that deployed this contract
    function appMint(address target, Integer amount) app {
        this.balances[target] += amount;
        this.appActionCount += 1;
        emit AppAction(msg.sender);
    }

    // Only callable by USERs (virtual identities managed by an app)
    function userClaim() user {
        this.balances[msg.sender] += 10;
        this.userActionCount += 1;
        emit UserAction(msg.sender);
    }

    // Only callable by WALLET holders (traditional crypto wallets)
    function walletTransfer(address to, Integer amount) wallet {
        require(this.balances[msg.sender] >= amount, "Insufficient balance");
        this.balances[msg.sender] -= amount;
        this.balances[to] += amount;
        this.walletActionCount += 1;
        emit WalletAction(msg.sender);
    }

    // Anyone can check balances (view function)
    function balanceOf(address owner) public view returns (Integer) {
        return this.balances[owner];
    }

    // View individual action counts
    function getAppActionCount() public view returns (Integer) {
        return this.appActionCount;
    }

    function getUserActionCount() public view returns (Integer) {
        return this.userActionCount;
    }

    function getWalletActionCount() public view returns (Integer) {
        return this.walletActionCount;
    }
}