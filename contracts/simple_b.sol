import "simple_a.sol";

Contract SimpleB {
  public SimpleA a;

  function initialize(SimpleA _a) public {
    a = _a;
  }

  function setA(String _a) public {
    a.setA(_a);
  }

  function getA() view public returns (String) {
    return a.getA();
  }
}
