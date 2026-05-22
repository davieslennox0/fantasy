// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/access/Ownable.sol";
import "./PlayerCard.sol";
import "./Leaderboard.sol";

contract TournamentEngine is Ownable {

    enum Mode { SIMULATION, LIVE }

    PlayerCard public playerCard;
    Leaderboard public leaderboard;
    Mode public mode;

    uint256 public matchDay;
    uint256 public lastMatchTime;
    uint256 public constant WORLD_CUP_KICKOFF = 1750896000;

    struct MatchResult {
        uint256 matchDay;
        string homeTeam;
        string awayTeam;
        uint8 homeGoals;
        uint8 awayGoals;
        uint256 timestamp;
        string summary;
    }

    struct StatDelta {
        uint256 tokenId;
        uint16 goals;
        uint16 assists;
        uint16 flops;
        uint16 cleanSheets;
        uint16 yellows;
        uint16 reds;
        uint16 matchRating;
    }

    MatchResult[] public matchHistory;
    mapping(string => bool) public eliminatedTeams;

    event MatchSimulated(uint256 indexed matchDay, string homeTeam, string awayTeam, uint8 homeGoals, uint8 awayGoals);
    event TeamEliminated(string team, uint256 matchDay);
    event ModeSwitch(Mode newMode);
    event StatsUpdatedBatch(uint256 matchDay, uint256 tokenCount);

    constructor(address _playerCard, address _leaderboard) Ownable(msg.sender) {
        playerCard = PlayerCard(_playerCard);
        leaderboard = Leaderboard(_leaderboard);
        mode = Mode.SIMULATION;
    }

    function switchToLiveMode() external onlyOwner {
        require(block.timestamp >= WORLD_CUP_KICKOFF, "World Cup not started");
        mode = Mode.LIVE;
        emit ModeSwitch(Mode.LIVE);
    }

    function forceSimulationMode() external onlyOwner {
        mode = Mode.SIMULATION;
        emit ModeSwitch(Mode.SIMULATION);
    }

    function recordMatch(
        string calldata homeTeam,
        string calldata awayTeam,
        uint8 homeGoals,
        uint8 awayGoals,
        string calldata summary
    ) external onlyOwner {
        matchDay++;
        lastMatchTime = block.timestamp;
        matchHistory.push(MatchResult({
            matchDay: matchDay,
            homeTeam: homeTeam,
            awayTeam: awayTeam,
            homeGoals: homeGoals,
            awayGoals: awayGoals,
            timestamp: block.timestamp,
            summary: summary
        }));
        emit MatchSimulated(matchDay, homeTeam, awayTeam, homeGoals, awayGoals);
    }

    function batchUpdateStats(StatDelta[] calldata deltas) external onlyOwner {
        for (uint256 i = 0; i < deltas.length; i++) {
            StatDelta calldata d = deltas[i];
            playerCard.updateStats(
                d.tokenId, d.goals, d.assists, d.flops,
                d.cleanSheets, d.yellows, d.reds, d.matchRating
            );
        }
        emit StatsUpdatedBatch(matchDay, deltas.length);
    }

    function batchUpdateLeaderboard(uint256[] calldata tokenIds, uint32[] calldata scores) external onlyOwner {
        require(tokenIds.length == scores.length, "Length mismatch");
        for (uint256 i = 0; i < tokenIds.length; i++) {
            leaderboard.updateScore(tokenIds[i], scores[i]);
        }
    }

    function eliminateTeam(
        string calldata team,
        uint256[] calldata tokenIds,
        uint32[] calldata finalRanks
    ) external onlyOwner {
        require(!eliminatedTeams[team], "Already eliminated");
        eliminatedTeams[team] = true;
        for (uint256 i = 0; i < tokenIds.length; i++) {
            playerCard.eliminateCard(tokenIds[i], finalRanks[i]);
            leaderboard.eliminateToken(tokenIds[i], finalRanks[i]);
        }
        emit TeamEliminated(team, matchDay);
    }

    function getMatchHistory() external view returns (MatchResult[] memory) {
        return matchHistory;
    }

    function getLatestMatch() external view returns (MatchResult memory) {
        require(matchHistory.length > 0, "No matches yet");
        return matchHistory[matchHistory.length - 1];
    }

    function totalMatches() external view returns (uint256) {
        return matchHistory.length;
    }
}
