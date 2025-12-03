contract AddressTest {
    // State variables using address type
    public address owner;
    public address contractAddr;
    public Map<address, Integer> balances;
    
    constructor() {
        owner = msg.sender;
    }
    
    // Test storing different principal types in address variables
    function testWalletAddress(address walletAddr) public {
        balances[walletAddr] = 100;
    }
    
    function testAppAddress(address appAddr) public {
        balances[appAddr] = 200;
    }
    
    function testUserAddress(address userAddr) public {
        balances[userAddr] = 300;
    }
    
    function testContractAddress(address contractAddr) public {
        contractAddr = contractAddr;
    }
    
    // Test returning address
    function getOwner() public returns (address) {
        return owner;
    }
    
    // Test using address as map key
    function getBalance(address addr) public returns (Integer) {
        return balances[addr];
    }
    
    // Test address comparison with msg.sender
    function isOwner() public returns (Integer) {
        if (msg.sender == owner) {
            return 1;
        }
        return 0;
    }
}
