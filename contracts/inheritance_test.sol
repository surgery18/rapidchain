contract Parent {
    public Integer parentValue;

    constructor(Integer v) {
        parentValue = v;
    }

    function getParentValue() public virtual returns (Integer) {
        return parentValue;
    }
    
    function getName() public virtual returns (String) {
        return "Parent";
    }
}

contract Child is Parent {
    public Integer childValue;

    constructor(Integer p, Integer c) Parent(p) {
        childValue = c;
    }

    function getChildValue() public returns (Integer) {
        return childValue;
    }

    function getTotal() public returns (Integer) {
        return super.getParentValue() + childValue;
    }
    
    function getName() public virtual override returns (String) {
        return "Child";
    }
    
    function getParentNameViaSuper() public returns (String) {
        return super.getName();
    }
}
