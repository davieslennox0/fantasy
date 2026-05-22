// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/token/ERC721/IERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

contract RewardDistributor is Ownable, ReentrancyGuard {

    IERC20 public usdt0;
    IERC721 public playerCard;

    bool public distributionOpen = false;
    uint256 public totalDistributed;

    mapping(uint256 => bool) public claimed;
    mapping(uint256 => uint256) public rewards;

    event RewardSet(uint256 indexed tokenId, uint256 amount);
    event RewardClaimed(uint256 indexed tokenId, address indexed claimer, uint256 amount);

    constructor(address _usdt0, address _playerCard) Ownable(msg.sender) {
        usdt0 = IERC20(_usdt0);
        playerCard = IERC721(_playerCard);
    }

    function setRewards(uint256[] calldata tokenIds, uint256[] calldata amounts) external onlyOwner {
        require(tokenIds.length == amounts.length, "Length mismatch");
        for (uint256 i = 0; i < tokenIds.length; i++) {
            rewards[tokenIds[i]] = amounts[i];
            emit RewardSet(tokenIds[i], amounts[i]);
        }
    }

    function openDistribution() external onlyOwner { distributionOpen = true; }

    function claim(uint256 tokenId) external nonReentrant {
        require(distributionOpen, "Not open");
        require(!claimed[tokenId], "Already claimed");
        require(playerCard.ownerOf(tokenId) == msg.sender, "Not owner");
        require(rewards[tokenId] > 0, "No reward");

        claimed[tokenId] = true;
        uint256 amount = rewards[tokenId];
        totalDistributed += amount;
        usdt0.transfer(msg.sender, amount);
        emit RewardClaimed(tokenId, msg.sender, amount);
    }

    function claimBatch(uint256[] calldata tokenIds) external nonReentrant {
        require(distributionOpen, "Not open");
        uint256 total = 0;
        for (uint256 i = 0; i < tokenIds.length; i++) {
            uint256 tid = tokenIds[i];
            if (!claimed[tid] && playerCard.ownerOf(tid) == msg.sender && rewards[tid] > 0) {
                claimed[tid] = true;
                total += rewards[tid];
            }
        }
        require(total > 0, "Nothing to claim");
        totalDistributed += total;
        usdt0.transfer(msg.sender, total);
    }

    function emergencyWithdraw() external onlyOwner {
        usdt0.transfer(owner(), usdt0.balanceOf(address(this)));
    }
}
