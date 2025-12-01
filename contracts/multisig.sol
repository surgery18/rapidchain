// Multisig Wallet - Requires multiple approvals for transactions
contract MultisigWallet {
    private Map<String, Integer> balances;
    private Map<Integer, String> proposals;
    private Map<Integer, Integer> proposalAmounts;
    private Map<Integer, String> proposalRecipients;
    private Map<Integer, Integer> approvalCounts;
    private Map<Integer, Map<String, Integer>> hasApproved;
    private Integer nextProposalId;
    private Integer requiredApprovals;
    private Integer ownerCount;
    public Map<String, Integer> isOwner;

    event Deposit(String from, Integer amount);
    event ProposalCreated(Integer proposalId, String to, Integer amount);
    event ProposalApproved(Integer proposalId, String approver);
    event ProposalExecuted(Integer proposalId, String to, Integer amount);

    function initialize(Integer required) public {
        this.requiredApprovals = required;
        this.nextProposalId = 1;
        this.ownerCount = 0;
    }

    // Add an owner
    function addOwner(String owner) public {
        require(this.isOwner[owner] == 0);
        this.isOwner[owner] = 1;
        this.ownerCount = this.ownerCount + 1;
    }

    // Deposit funds
    function deposit() public payable {
        this.balances[msg.sender] = this.balances[msg.sender] + msg.value;
        emit Deposit(msg.sender, msg.value);
    }

    // Create withdrawal proposal
    function propose(String to, Integer amount) public {
        require(this.isOwner[msg.sender] == 1);
        
        Integer proposalId = this.nextProposalId;
        this.proposals[proposalId] = "pending";
        this.proposalRecipients[proposalId] = to;
        this.proposalAmounts[proposalId] = amount;
        this.approvalCounts[proposalId] = 0;
        this.nextProposalId = this.nextProposalId + 1;
        
        emit ProposalCreated(proposalId, to, amount);
    }

    // Approve a proposal
    function approve(Integer proposalId) public {
        require(this.isOwner[msg.sender] == 1);
        require(this.hasApproved[proposalId][msg.sender] == 0);
        
        this.hasApproved[proposalId][msg.sender] = 1;
        this.approvalCounts[proposalId] = this.approvalCounts[proposalId] + 1;
        
        emit ProposalApproved(proposalId, msg.sender);
    }

    // Execute approved proposal
    function execute(Integer proposalId) public {
        require(this.isOwner[msg.sender] == 1);
        require(this.approvalCounts[proposalId] == this.requiredApprovals);
        
        String to = this.proposalRecipients[proposalId];
        Integer amount = this.proposalAmounts[proposalId];
        
        this.balances[to] = this.balances[to] + amount;
        this.proposals[proposalId] = "executed";
        
        emit ProposalExecuted(proposalId, to, amount);
    }

    // Get wallet balance
    function getBalance() public view returns (Integer) {
        return this.balances[msg.sender];
    }
}
