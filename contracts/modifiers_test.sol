contract ModifiersTest {
    
    function internalFunc() internal pure returns (Integer) {
        return 1;
    }

    function externalFunc() external pure returns (Integer) {
        return 2;
    }

    function pureFunc() public pure returns (Integer) {
        return 3;
    }
}
