// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "@openzeppelin/contracts/token/ERC721/ERC721.sol";
import "@openzeppelin/contracts/access/Ownable.sol";
import "@openzeppelin/contracts/utils/Base64.sol";
import "@openzeppelin/contracts/utils/Strings.sol";

contract PlayerCard is ERC721, Ownable {
    using Strings for uint256;

    struct Stats {
        uint16 goals;
        uint16 assists;
        uint16 flops;
        uint16 cleanSheets;
        uint16 yellowCards;
        uint16 redCards;
        uint32 score;
        uint16 matchRating;
        bool isAlive;
        uint32 finalRank;
    }

    struct Player {
        uint256 playerId;
        string name;
        string team;
        string position;
        string nationality;
    }

    uint256 public totalMinted;
    address public tournamentEngine;

    mapping(uint256 => Stats) public stats;
    mapping(uint256 => Player) public players;
    mapping(uint256 => uint256) public tokenToPlayer;

    event StatUpdated(uint256 indexed tokenId, uint32 newScore);
    event CardEliminated(uint256 indexed tokenId, uint32 finalRank);

    modifier onlyEngine() {
        require(msg.sender == tournamentEngine || msg.sender == owner(), "Not authorized");
        _;
    }

    constructor() ERC721("World Cup Arena", "WCA") Ownable(msg.sender) {}

    function setTournamentEngine(address _engine) external onlyOwner {
        tournamentEngine = _engine;
    }

    function registerPlayer(
        uint256 playerId,
        string calldata name,
        string calldata team,
        string calldata position,
        string calldata nationality
    ) external onlyOwner {
        players[playerId] = Player(playerId, name, team, position, nationality);
    }

    function mint(address to, uint256 playerId) external onlyEngine returns (uint256) {
        totalMinted++;
        uint256 tokenId = totalMinted;
        _safeMint(to, tokenId);
        tokenToPlayer[tokenId] = playerId;
        stats[tokenId] = Stats(0, 0, 0, 0, 0, 0, 1000, 65, true, 0);
        return tokenId;
    }

    function updateStats(
        uint256 tokenId,
        uint16 goals,
        uint16 assists,
        uint16 flops,
        uint16 cleanSheets,
        uint16 yellows,
        uint16 reds,
        uint16 matchRating
    ) external onlyEngine {
        require(stats[tokenId].isAlive, "Card eliminated");
        Stats storage s = stats[tokenId];
        s.goals += goals;
        s.assists += assists;
        s.flops += flops;
        s.cleanSheets += cleanSheets;
        s.yellowCards += yellows;
        s.redCards += reds;
        s.matchRating = matchRating;

        uint32 positive = 1000 + uint32(s.goals)*100 + uint32(s.assists)*60 + uint32(s.cleanSheets)*50;
        uint32 negative = uint32(s.flops)*30 + uint32(s.redCards)*80 + uint32(s.yellowCards)*10;
        s.score = positive > negative ? positive - negative : 100;

        emit StatUpdated(tokenId, s.score);
    }

    function eliminateCard(uint256 tokenId, uint32 finalRank) external onlyEngine {
        stats[tokenId].isAlive = false;
        stats[tokenId].finalRank = finalRank;
        emit CardEliminated(tokenId, finalRank);
    }

    function tokenURI(uint256 tokenId) public view override returns (string memory) {
        require(_ownerOf(tokenId) != address(0), "Token does not exist");
        Stats memory s = stats[tokenId];
        Player memory p = players[tokenToPlayer[tokenId]];

        string memory status = s.isAlive ? "ACTIVE" : "ELIMINATED";
        string memory cardColor = s.isAlive ? "#F5A623" : "#666666";
        string memory scoreColor = s.isAlive ? "#2DA44E" : "#888888";

        string memory svg = string(abi.encodePacked(
            '<svg xmlns="http://www.w3.org/2000/svg" width="400" height="560">',
            '<rect width="400" height="560" rx="20" fill="#0D1117"/>',
            '<rect x="10" y="10" width="380" height="540" rx="16" fill="none" stroke="',
            cardColor, '" stroke-width="2"/>',
            '<text x="200" y="55" font-family="monospace" font-size="18" font-weight="bold" fill="',
            cardColor, '" text-anchor="middle">WORLD CUP ARENA</text>',
            '<text x="200" y="95" font-family="monospace" font-size="24" font-weight="bold" fill="#fff" text-anchor="middle">',
            p.name, '</text>',
            '<text x="200" y="120" font-family="monospace" font-size="13" fill="#8B949E" text-anchor="middle">',
            p.position, ' | ', p.team, '</text>',
            '<rect x="40" y="135" width="320" height="1" fill="', cardColor, '"/>',
            '<text x="200" y="185" font-family="monospace" font-size="52" font-weight="bold" fill="',
            scoreColor, '" text-anchor="middle">', (uint256(s.score)).toString(), '</text>',
            '<text x="200" y="210" font-family="monospace" font-size="11" fill="#8B949E" text-anchor="middle">PERFORMANCE SCORE</text>',
            '<text x="70" y="255" font-family="monospace" font-size="12" fill="', cardColor, '">GOALS</text>',
            '<text x="70" y="278" font-family="monospace" font-size="22" font-weight="bold" fill="#fff">', uint256(s.goals).toString(), '</text>',
            '<text x="180" y="255" font-family="monospace" font-size="12" fill="', cardColor, '">ASSISTS</text>',
            '<text x="180" y="278" font-family="monospace" font-size="22" font-weight="bold" fill="#fff">', uint256(s.assists).toString(), '</text>',
            '<text x="300" y="255" font-family="monospace" font-size="12" fill="', cardColor, '">CLEAN</text>',
            '<text x="300" y="278" font-family="monospace" font-size="22" font-weight="bold" fill="#fff">', uint256(s.cleanSheets).toString(), '</text>',
            '<text x="70" y="320" font-family="monospace" font-size="12" fill="#DC3545">FLOPS</text>',
            '<text x="70" y="343" font-family="monospace" font-size="22" font-weight="bold" fill="#fff">', uint256(s.flops).toString(), '</text>',
            '<text x="180" y="320" font-family="monospace" font-size="12" fill="#FFC107">YELLOWS</text>',
            '<text x="180" y="343" font-family="monospace" font-size="22" font-weight="bold" fill="#fff">', uint256(s.yellowCards).toString(), '</text>',
            '<text x="300" y="320" font-family="monospace" font-size="12" fill="#DC3545">REDS</text>',
            '<text x="300" y="343" font-family="monospace" font-size="22" font-weight="bold" fill="#fff">', uint256(s.redCards).toString(), '</text>',
            '<rect x="40" y="365" width="320" height="1" fill="#21262D"/>',
            '<text x="70" y="400" font-family="monospace" font-size="12" fill="#8B949E">NATION</text>',
            '<text x="70" y="420" font-family="monospace" font-size="15" font-weight="bold" fill="#fff">', p.nationality, '</text>',
            '<text x="260" y="400" font-family="monospace" font-size="12" fill="#8B949E">RATING</text>',
            '<text x="260" y="420" font-family="monospace" font-size="15" font-weight="bold" fill="#fff">',
            (uint256(s.matchRating)/10).toString(), '.', (uint256(s.matchRating)%10).toString(), '</text>',
            '<rect x="120" y="450" width="160" height="38" rx="8" fill="', cardColor, '"/>',
            '<text x="200" y="475" font-family="monospace" font-size="14" font-weight="bold" fill="',
            s.isAlive ? '#000' : '#888', '" text-anchor="middle">', status, '</text>',
            '<text x="200" y="535" font-family="monospace" font-size="10" fill="#444" text-anchor="middle">',
            'Token #', tokenId.toString(), ' | X Layer Mainnet</text>',
            '</svg>'
        ));

        string memory json = Base64.encode(bytes(string(abi.encodePacked(
            '{"name":"', p.name, ' #', tokenId.toString(), '",',
            '"description":"World Cup Arena dynamic player card. Score evolves with every match simulation.",',
            '"image":"data:image/svg+xml;base64,', Base64.encode(bytes(svg)), '",',
            '"attributes":[',
            '{"trait_type":"Player","value":"', p.name, '"},',
            '{"trait_type":"Team","value":"', p.team, '"},',
            '{"trait_type":"Position","value":"', p.position, '"},',
            '{"trait_type":"Nationality","value":"', p.nationality, '"},',
            '{"trait_type":"Score","value":', (uint256(s.score)).toString(), '},',
            '{"trait_type":"Goals","value":', uint256(s.goals).toString(), '},',
            '{"trait_type":"Assists","value":', uint256(s.assists).toString(), '},',
            '{"trait_type":"Status","value":"', status, '"}',
            ']}'
        ))));

        return string(abi.encodePacked("data:application/json;base64,", json));
    }
}
