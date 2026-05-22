// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

import "forge-std/Script.sol";
import "../src/PlayerCard.sol";
import "../src/Leaderboard.sol";
import "../src/TournamentEngine.sol";
import "../src/MintPass.sol";
import "../src/RewardDistributor.sol";

contract Deploy is Script {
    // X Layer Mainnet USDT0
    address constant USDT0 = 0x779Ded0c9e1022225f8E0630b35a9b54bE713736;

    function run() external {
        uint256 deployerKey = vm.envUint("PRIVATE_KEY");
        address deployer = vm.addr(deployerKey);

        vm.startBroadcast(deployerKey);

        // 1. Deploy PlayerCard
        PlayerCard playerCard = new PlayerCard();
        console.log("PlayerCard:", address(playerCard));

        // 2. Deploy Leaderboard
        Leaderboard leaderboard = new Leaderboard();
        console.log("Leaderboard:", address(leaderboard));

        // 3. Deploy TournamentEngine
        TournamentEngine engine = new TournamentEngine(
            address(playerCard),
            address(leaderboard)
        );
        console.log("TournamentEngine:", address(engine));

        // 4. Deploy MintPass
        MintPass mintPass = new MintPass(
            address(playerCard),
            address(leaderboard),
            USDT0,
            deployer  // treasury = deployer for now
        );
        console.log("MintPass:", address(mintPass));

        // 5. Deploy RewardDistributor
        RewardDistributor rewardDist = new RewardDistributor(
            USDT0,
            address(playerCard)
        );
        console.log("RewardDistributor:", address(rewardDist));

        // 6. Wire up permissions
        playerCard.setTournamentEngine(address(engine));
        leaderboard.setEngine(address(engine));

        // Also allow MintPass to mint
        playerCard.setTournamentEngine(address(mintPass));

        // 7. Register World Cup 2026 players
        _registerPlayers(playerCard);

        // 8. Set player max supply
        _setPlayerSupply(mintPass);

        // 9. Open minting
        mintPass.openMinting();

        vm.stopBroadcast();

        console.log("\n=== DEPLOYMENT COMPLETE ===");
        console.log("PlayerCard:          ", address(playerCard));
        console.log("Leaderboard:         ", address(leaderboard));
        console.log("TournamentEngine:    ", address(engine));
        console.log("MintPass:            ", address(mintPass));
        console.log("RewardDistributor:   ", address(rewardDist));
    }

    function _registerPlayers(PlayerCard playerCard) internal {
        // Group A — Brazil
        playerCard.registerPlayer(1, "Vinicius Jr", "Brazil", "Forward", "Brazil");
        playerCard.registerPlayer(2, "Rodrygo", "Brazil", "Forward", "Brazil");
        playerCard.registerPlayer(3, "Alisson", "Brazil", "Goalkeeper", "Brazil");
        playerCard.registerPlayer(4, "Marquinhos", "Brazil", "Defender", "Brazil");

        // Group A — Germany
        playerCard.registerPlayer(5, "Florian Wirtz", "Germany", "Midfielder", "Germany");
        playerCard.registerPlayer(6, "Kai Havertz", "Germany", "Forward", "Germany");
        playerCard.registerPlayer(7, "Manuel Neuer", "Germany", "Goalkeeper", "Germany");

        // Group B — France
        playerCard.registerPlayer(8, "Kylian Mbappe", "France", "Forward", "France");
        playerCard.registerPlayer(9, "Antoine Griezmann", "France", "Forward", "France");
        playerCard.registerPlayer(10, "Mike Maignan", "France", "Goalkeeper", "France");

        // Group B — Argentina
        playerCard.registerPlayer(11, "Lionel Messi", "Argentina", "Forward", "Argentina");
        playerCard.registerPlayer(12, "Julian Alvarez", "Argentina", "Forward", "Argentina");
        playerCard.registerPlayer(13, "Enzo Fernandez", "Argentina", "Midfielder", "Argentina");

        // Group C — England
        playerCard.registerPlayer(14, "Jude Bellingham", "England", "Midfielder", "England");
        playerCard.registerPlayer(15, "Harry Kane", "England", "Forward", "England");
        playerCard.registerPlayer(16, "Phil Foden", "England", "Midfielder", "England");

        // Group C — Spain
        playerCard.registerPlayer(17, "Pedri", "Spain", "Midfielder", "Spain");
        playerCard.registerPlayer(18, "Lamine Yamal", "Spain", "Forward", "Spain");
        playerCard.registerPlayer(19, "Alvaro Morata", "Spain", "Forward", "Spain");

        // Group D — Portugal
        playerCard.registerPlayer(20, "Cristiano Ronaldo", "Portugal", "Forward", "Portugal");
        playerCard.registerPlayer(21, "Bruno Fernandes", "Portugal", "Midfielder", "Portugal");
        playerCard.registerPlayer(22, "Rafael Leao", "Portugal", "Forward", "Portugal");

        // Group D — Netherlands
        playerCard.registerPlayer(23, "Virgil van Dijk", "Netherlands", "Defender", "Netherlands");
        playerCard.registerPlayer(24, "Xavi Simons", "Netherlands", "Midfielder", "Netherlands");
        playerCard.registerPlayer(25, "Cody Gakpo", "Netherlands", "Forward", "Netherlands");
    }

    function _setPlayerSupply(MintPass mintPass) internal {
        // Set max 40 cards per player
        for (uint256 i = 1; i <= 25; i++) {
            mintPass.setPlayerSupply(i, 40);
        }
    }
}
