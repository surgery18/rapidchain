// ERC-20 Token Contract Example
contract ERC20Token {
    // Storage with visibility
    private Map<String, Integer> balances;  // Maps user addresses to their balances
    private Map<string, Map<String, Integer>> allowances; // Nested maps to handle allowances
    public Integer totalSupply;
    public String name;
    public str symbol;
    public int decimals;

    // Events for transactions
    event Transfer(String from, String to, Integer amount);
    event Approval(String owner, String spender, Integer tokens);

    /* Initialize the token contract with
       name, symbol, total supply, and decimal units */
    function initialize(String tokenName, String tokenSymbol, Integer initialSupply, Integer decimalUnits) public wallet {
        this.name = tokenName;  // Set the token name
        this.symbol = tokenSymbol;  // Set the token symbol
        this.decimals = decimalUnits;  // Set the decimal units
        this.totalSupply = initialSupply;  // Set the initial supply
        this.balances[msg.sender] = initialSupply; // Assign initial tokens to the creator
    }

    // Transfer function with amount checks
    function transfer(String to, Integer amount) public wallet {
        require(this.balances[msg.sender] >= amount && amount > 0, "Insufficient balance or invalid amount");
        this.balances[msg.sender] -= amount;  // Subtract from sender
        this.balances[to] += amount;  // Add to receiver
        emit Transfer(msg.sender, to, amount); // Emit a transfer event
    }

    // Transfer from a function to handle delegated transfer
    function transferFrom(String from, String to, Integer amount) public wallet {
        require(this.balances[from] >= amount && this.allowances[from][msg.sender] >= amount, "Insufficient balance or allowance");
        this.balances[from] -= amount;  // Subtract from the source
        this.allowances[from][msg.sender] -= amount;  // Reduce the allowance
        this.balances[to] += amount;  // Add to the destination
        emit Transfer(from, to, amount);  // Emit a transfer event
    }

    // Approve another user to spend on your behalf
    function approve(String spender, Integer amount) public wallet {
        this.allowances[msg.sender][spender] = amount;  // Set the allowance
        emit Approval(msg.sender, spender, amount);  // Emit an approval event
    }

    // View function to check balance
    function balanceOf(string owner) public view returns (Integer) {
        return this.balances[owner];  // Return the balance of the owner
    }

    // View function to check allowances
    function allowance(String owner, String spender) public view returns (Integer) {
        return this.allowances[owner][spender];  // Return the allowance from owner to spender
    }

    // View function to check total supply
    function getTotalSupply() public view returns (Integer) {
        return this.totalSupply;  // Return the total supply of tokens
    }

    // Special methods to handle direct token purchases
    function receive() public payable {
        emit Received(msg.sender, msg.value);  // Emit event for direct ETH reception
    }

    function fallback() public payable wallet {
        revert("Fallback not supported");  // Revert unsupported fallbacks
    }
}