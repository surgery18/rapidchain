// Contract to verify type aliases and casing for primitives
contract TypeAlias {
    public string name;
    public integer count;

    function set(str _name, int _count) public {
        name = _name;
        count = _count;
    }

    function getName() view public returns (String) {
        return name;
    }

    function getCount() view public returns (Integer) {
        return count;
    }
}
