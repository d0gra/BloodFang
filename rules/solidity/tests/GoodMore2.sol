pragma solidity ^0.8.20;

contract Wallet {
    address private owner;
    mapping(address => uint) private owed;

    constructor() {
        owner = msg.sender;
    }

    function withdraw() external {
        uint amount = owed[msg.sender];
        owed[msg.sender] = 0;
        payable(msg.sender).transfer(amount);
    }
}
