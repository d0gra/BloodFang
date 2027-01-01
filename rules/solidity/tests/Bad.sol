// SPDX-License-Identifier: MIT
pragma solidity 0.7.6;

contract Vault is Multicall {
    mapping(address => uint256) balances;
    mapping(bytes => bool) usedSigs;

    // expect: sol.unprotected-selfdestruct
    function kill() public {
        selfdestruct(payable(msg.sender));
    }

    function run(address target, bytes calldata data) external {
        // expect: sol.delegatecall-to-param
        target.delegatecall(data);
        // expect: sol.call-with-caller-data
        target.call(data);
    }

    function pull(IERC20 token, address from, uint256 amount) external {
        // expect: sol.transferfrom-any-owner
        token.transferFrom(from, address(this), amount);
    }

    function take(uint256 amount) external {
        // expect: sol.old-compiler-arithmetic
        balances[msg.sender] -= amount;
    }

    function price() external view returns (uint256) {
        // expect: sol.spot-price-oracle
        (uint112 r0, uint112 r1, ) = pair.getReserves();
        return r1 / r0;
    }

    function mintNft(address to, uint256 id) external {
        // expect: sol.receiver-hook-reentrancy
        require(_checkOnERC721Received(msg.sender, to, id, ""));
        balances[to] += 1;
    }

    // expect: sol.unprotected-sensitive-function
    function transferOwnership(address newOwner) public {
        owner = newOwner;
    }

    function roll() external view returns (uint256) {
        // expect: sol.blockhash-of-current-block
        uint256 a = uint256(blockhash(block.number));
        // expect: sol.weak-randomness
        return uint256(keccak256(abi.encodePacked(block.timestamp, msg.sender)));
    }

    function id(string memory a, string memory b) public pure returns (bytes32) {
        // expect: sol.encodepacked-collision
        return keccak256(abi.encodePacked(a, b));
    }

    function deposit() external payable {
        // expect: sol.msg-value-in-batch
        balances[msg.sender] += msg.value;
    }

    function swap(uint256 amountIn) external {
        // expect: sol.swap-without-slippage
        router.swapExactTokensForTokens(amountIn, 0, path, address(this), block.timestamp);
    }

    function claim(bytes memory signature, bytes32 hash) external {
        address signer = ECDSA.recover(hash, signature);
        // expect: sol.signature-replay
        usedSigs[signature] = true;
    }

    function check(bytes32 h, uint8 v, bytes32 r, bytes32 s) external pure returns (address) {
        // expect: sol.ecrecover-zero-address
        return ecrecover(h, v, r, s);
    }

    // expect: sol.unverified-callback
    function uniswapV3SwapCallback(int256 a0, int256 a1, bytes calldata data) external {
        token.transfer(msg.sender, uint256(a0));
    }

    function transferFrom(address sender, address recipient, uint256 amount) public returns (bool) {
        // expect: sol.allowance-order
        _approve(sender, msg.sender, allowance(sender, recipient).sub(amount));
        return true;
    }

    function _update(address from, address to, uint256 value) internal {
        uint256 fromBalance = _balances[from];
        uint256 toBalance = _balances[to];
        _balances[from] = fromBalance - value;
        // expect: sol.self-transfer-balance
        _balances[to] = toBalance + value;
    }
}

contract MyProxy is TransparentUpgradeableProxy {
    // expect: sol.proxy-storage-collision
    address public admin;
}
