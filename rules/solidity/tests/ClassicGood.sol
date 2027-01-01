pragma solidity ^0.8.20;

contract Bank {
    mapping(address => uint) balances;
    uint total;

    function deposit(uint value) external {
        total += value;
    }

    function refund(address payable who, uint amount) external {
        balances[who] -= amount;
        require(who.send(amount), "send failed");
    }
}
