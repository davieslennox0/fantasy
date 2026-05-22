# World Cup Arena — Dynamic Player Card NFTs

> An autonomous AI football universe where player NFTs evolve daily before the World Cup even begins.

**Built for OKX Build X Hackathon X Cup Edition** · X Layer Mainnet · $14K USDT prizes

---

## What is World Cup Arena?

Users mint ERC-721 player cards for World Cup 2026 squads. Cards have live-updating metadata based on simulated match performance. A SimulatorAgent runs daily matches using real player stats — goals, assists, flops, clean sheets all update onchain. When teams get eliminated, their cards get frozen at final rank as collectible memorabilia.

## Tech Stack

| Layer | Tech |
|-------|------|
| Chain | X Layer Mainnet (Chain ID 196) |
| Contracts | Solidity 0.8.24, Foundry, OpenZeppelin ERC-721 |
| Simulation | Python, FastAPI, pure probabilistic model |
| AI Agent | Groq llama-3.1-8b-instant for match commentary |
| Frontend | Single-file HTML/CSS/JS, served via Caddy |
| Moltbook | NarratorAgent posts match reports autonomously |

## Setup

### 1. Install dependencies

```bash
pip install -r backend/requirements.txt --break-system-packages
```

### 2. Configure environment

```bash
cp backend/.env.example backend/.env
# Fill in: PRIVATE_KEY, WALLET_ADDRESS, GROQ_API_KEY
```

### 3. Install Foundry and deploy contracts

```bash
curl -L https://foundry.paradigm.xyz | bash
foundryup
cd contracts
forge install OpenZeppelin/openzeppelin-contracts
forge script script/Deploy.s.sol --rpc-url xlayer --broadcast --private-key $PRIVATE_KEY
```

### 4. Update .env with deployed addresses

Fill in:
- PLAYER_CARD_ADDRESS
- TOURNAMENT_ENGINE_ADDRESS
- LEADERBOARD_ADDRESS
- MINT_PASS_ADDRESS

### 5. Start the API

```bash
cd backend
uvicorn main:app --host 0.0.0.0 --port 8001
```

### 6. Run first simulation

```bash
cd backend
python3 agents/simulator_agent.py once
```

### 7. Set up daily simulation cron

```bash
(crontab -l; echo "0 12 * * * cd /root/fantasy/backend && python3 agents/simulator_agent.py once >> /root/fantasy/sim.log 2>&1") | crontab -
```

## Contracts

| Contract | Purpose |
|----------|---------|
| PlayerCard | ERC-721 with dynamic onchain SVG tokenURI |
| TournamentEngine | Match recording, batch stat updates, team elimination |
| Leaderboard | Sorted ranking by performance score |
| MintPass | Gated minting at 2 USDT0, prize pool split |
| RewardDistributor | Post-tournament prize claims |

## Players

25 World Cup 2026 stars across 8 teams:
Brazil · France · Argentina · England · Germany · Spain · Portugal · Netherlands

## Prize Pool

- 60% of mint fees → Prize Pool
- 30% of mint fees → Treasury
- 2.5% trading royalty → Prize Pool + original minter
- Top ranked cards at tournament end share prizes

---

Built by [@syke0x](https://github.com/davieslennox0) · OKX Build X Hackathon X Cup Edition
