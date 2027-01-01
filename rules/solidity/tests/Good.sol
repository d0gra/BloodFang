// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract Vault is Ownable, ReentrancyGuard {
    mapping(address => uint256) balances;
    mapping(address => uint256) nonces;

    function kill() public onlyOwner {
        selfdestruct(payable(msg.sender));
    }

    function upgrade(bytes calldata data) external onlyOwner {
        implementation.delegatecall(data);
    }

    function pull(IERC20 token, uint256 amount) external {
        token.transferFrom(msg.sender, address(this), amount);
    }

    function take(uint256 amount) external {
        balances[msg.sender] -= amount;
    }

    function price() external view returns (uint256) {
        (, int256 answer, , , ) = feed.latestRoundData();
        return uint256(answer);
    }

    function transferOwnership(address newOwner) public onlyOwner {
        owner = newOwner;
    }

    function id(string memory a, string memory b) public pure returns (bytes32) {
        return keccak256(abi.encode(a, b));
    }

    function swap(uint256 amountIn, uint256 minOut) external {
        router.swapExactTokensForTokens(amountIn, minOut, path, address(this), block.timestamp);
    }

    function claim(bytes memory signature, bytes32 hash, uint256 nonce) external {
        address signer = ECDSA.recover(hash, signature);
        nonces[signer] = nonce + 1;
    }

    function uniswapV3SwapCallback(int256 a0, int256 a1, bytes calldata data) external {
        CallbackValidation.verifyCallback(factory, decodePool(data));
        token.transfer(msg.sender, uint256(a0));
    }

    function transferFrom(address sender, address recipient, uint256 amount) public returns (bool) {
        _approve(sender, msg.sender, allowance(sender, msg.sender) - amount);
        return true;
    }
}
