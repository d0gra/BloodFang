pragma solidity ^0.4.15;

contract Bank {
    mapping(address => uint) balances;
    uint total;

    function deposit(uint value) {
        // expect: sol.old-compiler-add-overflow
        total += value;
    }

    function withdraw() {
        uint amount = balances[msg.sender];
        // expect: sol.call-value-reentrancy
        if (!msg.sender.call.value(amount)()) { throw; }
        balances[msg.sender] = 0;
    }

    function refund(address who, uint amount) {
        // expect: sol.unchecked-send
        who.send(amount);
    }
}
