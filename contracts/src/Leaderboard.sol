// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/access/Ownable.sol";

contract Leaderboard is Ownable {

    struct Entry {
        uint256 tokenId;
        uint32 score;
        bool isAlive;
        uint32 finalRank;
        uint256 lastUpdated;
    }

    address public tournamentEngine;
    uint256 public totalEntries;

    mapping(uint256 => Entry) public entries;
    mapping(uint256 => uint256) public tokenToIndex;
    uint256[] public tokenIds;

    event ScoreUpdated(uint256 indexed tokenId, uint32 newScore);
    event TokenEliminated(uint256 indexed tokenId, uint32 finalRank);

    modifier onlyEngine() {
        require(msg.sender == tournamentEngine || msg.sender == owner(), "Not authorized");
        _;
    }

    constructor() Ownable(msg.sender) {}

    function setEngine(address _engine) external onlyOwner {
        tournamentEngine = _engine;
    }

    function addToken(uint256 tokenId) external onlyEngine {
        require(entries[tokenId].tokenId == 0, "Already registered");
        entries[tokenId] = Entry(tokenId, 1000, true, 0, block.timestamp);
        tokenToIndex[tokenId] = tokenIds.length;
        tokenIds.push(tokenId);
        totalEntries++;
    }

    function updateScore(uint256 tokenId, uint32 score) external onlyEngine {
        require(entries[tokenId].isAlive, "Not alive");
        entries[tokenId].score = score;
        entries[tokenId].lastUpdated = block.timestamp;
        emit ScoreUpdated(tokenId, score);
    }

    function eliminateToken(uint256 tokenId, uint32 finalRank) external onlyEngine {
        entries[tokenId].isAlive = false;
        entries[tokenId].finalRank = finalRank;
        emit TokenEliminated(tokenId, finalRank);
    }

    function getTop(uint256 n) external view returns (Entry[] memory) {
        uint256 count = n < tokenIds.length ? n : tokenIds.length;
        Entry[] memory all = new Entry[](tokenIds.length);
        for (uint256 i = 0; i < tokenIds.length; i++) {
            all[i] = entries[tokenIds[i]];
        }
        // Bubble sort top n
        for (uint256 i = 0; i < count; i++) {
            for (uint256 j = i + 1; j < all.length; j++) {
                if (all[j].score > all[i].score) {
                    Entry memory tmp = all[i];
                    all[i] = all[j];
                    all[j] = tmp;
                }
            }
        }
        Entry[] memory result = new Entry[](count);
        for (uint256 i = 0; i < count; i++) {
            result[i] = all[i];
        }
        return result;
    }

    function getRank(uint256 tokenId) external view returns (uint256) {
        uint32 myScore = entries[tokenId].score;
        uint256 rank = 1;
        for (uint256 i = 0; i < tokenIds.length; i++) {
            if (entries[tokenIds[i]].score > myScore && tokenIds[i] != tokenId) {
                rank++;
            }
        }
        return rank;
    }

    function getAll() external view returns (Entry[] memory) {
        Entry[] memory result = new Entry[](tokenIds.length);
        for (uint256 i = 0; i < tokenIds.length; i++) {
            result[i] = entries[tokenIds[i]];
        }
        return result;
    }
}
