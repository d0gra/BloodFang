pragma solidity ^0.4.15;

contract Rubixi {
    address private creator;
    address[] private investors;

    // expect: sol.wrong-constructor-name
    function DynamicPyramid() {
        creator = msg.sender;
    }

    function payAll() public {
        // expect: sol.unbounded-loop
        for (uint i = 0; i < investors.length; i++) {
            investors[i].transfer(1 ether);
        }
    }
}
