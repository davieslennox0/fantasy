// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC20/IERC20.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/ReentrancyGuard.sol";

interface IPlayerCard {
    function mint(address to, uint256 playerId) external returns (uint256);
}

interface ILeaderboard {
    function addToken(uint256 tokenId) external;
}

contract MintPass is Ownable, ReentrancyGuard {

    IPlayerCard public playerCard;
    ILeaderboard public leaderboard;
    IERC20 public usdt0;

    uint256 public mintPrice = 2 * 1e6;
    uint256 public maxPerWallet = 5;
    uint256 public maxSupply = 1000;
    uint256 public totalMinted;
    bool public mintingOpen = false;

    address public treasury;
    uint256 public prizePool;

    mapping(address => uint256) public mintedByWallet;
    mapping(uint256 => uint256) public supplyByPlayer;
    mapping(uint256 => uint256) public maxSupplyByPlayer;

    event Minted(address indexed minter, uint256 indexed tokenId, uint256 indexed playerId);
    event PrizePoolUpdated(uint256 newTotal);

    constructor(
        address _playerCard,
        address _leaderboard,
        address _usdt0,
        address _treasury
    ) Ownable(msg.sender) {
        playerCard = IPlayerCard(_playerCard);
        leaderboard = ILeaderboard(_leaderboard);
        usdt0 = IERC20(_usdt0);
        treasury = _treasury;
    }

    function setPlayerSupply(uint256 playerId, uint256 maxS) external onlyOwner {
        maxSupplyByPlayer[playerId] = maxS;
    }

    function openMinting() external onlyOwner { mintingOpen = true; }
    function closeMinting() external onlyOwner { mintingOpen = false; }
    function setMintPrice(uint256 newPrice) external onlyOwner { mintPrice = newPrice; }

    function mint(uint256 playerId) external nonReentrant returns (uint256) {
        require(mintingOpen, "Minting not open");
        require(totalMinted < maxSupply, "Max supply reached");
        require(mintedByWallet[msg.sender] < maxPerWallet, "Wallet limit reached");
        require(
            maxSupplyByPlayer[playerId] == 0 || supplyByPlayer[playerId] < maxSupplyByPlayer[playerId],
            "Player card sold out"
        );

        require(usdt0.transferFrom(msg.sender, address(this), mintPrice), "Payment failed");

        uint256 toPrize = (mintPrice * 60) / 100;
        uint256 toTreasury = (mintPrice * 30) / 100;
        prizePool += toPrize;
        usdt0.transfer(treasury, toTreasury);

        uint256 tokenId = playerCard.mint(msg.sender, playerId);
        leaderboard.addToken(tokenId);

        totalMinted++;
        mintedByWallet[msg.sender]++;
        supplyByPlayer[playerId]++;

        emit Minted(msg.sender, tokenId, playerId);
        emit PrizePoolUpdated(prizePool);
        return tokenId;
    }

    function withdrawPrizePool(address recipient, uint256 amount) external onlyOwner {
        require(amount <= prizePool, "Exceeds prize pool");
        prizePool -= amount;
        usdt0.transfer(recipient, amount);
    }

    function emergencyWithdraw() external onlyOwner {
        usdt0.transfer(owner(), usdt0.balanceOf(address(this)));
    }
}
