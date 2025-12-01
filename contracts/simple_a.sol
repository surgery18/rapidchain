Contract SimpleA {
    public String a;
    
    function setA(String _a) public {
        a = _a;
    }

    function getA() view public returns (String) {
        return a;
    }
} 