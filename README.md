# World Cup Arena — Dynamic Player Card NFTs

> An autonomous AI football universe where player NFTs evolve daily before the World Cup even begins.

**Built for OKX Build X Hackathon X Cup Edition** · X Layer Mainnet · $14K USDT prizes

---

## One-liner

"An autonomous AI football universe where player NFTs evolve daily before the World Cup even begins."

## What is World Cup Arena?

Users mint ERC-721 player cards for all 48 World Cup 2026 squads. Cards have live-updating metadata based on simulated match performance. A SimulatorAgent runs 12 matches twice daily — goals, assists, flops, clean sheets all update onchain. When teams get eliminated, their cards get frozen at final rank as collectible memorabilia.

The same contracts switch to live oracle-fed data when the real World Cup kicks off on June 11, 2026.

## Live Demo

- **Website:** https://futbolf.duckdns.org
- **API:** https://futbolf.duckdns.org/api
- **Chain:** X Layer Mainnet (Chain ID 196)
- **OKLink:** https://www.oklink.com/xlayer

## Contracts (X Layer Mainnet)

| Contract | Address | Purpose |
|----------|---------|---------|
| PlayerCard | 0xBe6F9d080b1Fa9C90046736394d2A87b7476bA33 | ERC-721 with dynamic onchain SVG tokenURI |
| TournamentEngine | 0xB2D6613F703D65F68d4798D893c319AdE00dd760 | Match recording, batch stat updates, team elimination |
| Leaderboard | 0x0079dAffABe73b14b5BEEB930d1b1FD9354cC6aC | Sorted ranking by performance score |
| MintPass | 0x448f43Ef1b3B9783713B0885e44cD34A4E1281AA | Gated minting at 2 USDT0, 60/30 prize/treasury split |
| RewardDistributor | 0x519F874131Baa62fFCa8E03caAB15c73C7022157 | Post-tournament prize claims |

## Teams & Players

**48 World Cup 2026 teams** across all confederations:

| Confederation | Teams |
|--------------|-------|
| UEFA (16) | England, France, Germany, Spain, Portugal, Netherlands, Belgium, Croatia, Switzerland, Austria, Norway, Scotland, Czechia, Turkey, Sweden, Bosnia |
| CONMEBOL (6) | Argentina, Brazil, Colombia, Ecuador, Uruguay, Paraguay |
| CONCACAF (6) | USA, Mexico, Canada, Panama, Curacao, Haiti |
| CAF (10) | Morocco, Senegal, Nigeria, Egypt, Cameroon, South Africa, Tunisia, Algeria, Mali, Ivory Coast |
| AFC (8) | Japan, South Korea, Iran, Saudi Arabia, Australia, Qatar, Jordan, Uzbekistan |
| OFC (1) | New Zealand |
| Hosts | USA, Mexico, Canada |

**235 players registered onchain** — top 5 per team including:
- Erling Haaland (Norway), Kylian Mbappe (France), Lionel Messi (Argentina)
- Jude Bellingham (England), Lamine Yamal (Spain), Florian Wirtz (Germany)
- Vinicius Jr (Brazil), Son Heung-min (South Korea), Mohamed Salah (Egypt)
- And 226 more...

## Architecture

```
SimulatorAgent (Python)
  → runs 12 matches × 2 per day
  → simulate_match() — pure Python probabilistic model
  → recordMatch() → TournamentEngine (onchain)
  → batchUpdateStats() → PlayerCard stats update (onchain)
  → NarratorAgent → Groq AI commentary

PlayerCard (ERC-721)
  → dynamic onchain SVG tokenURI
  → stats: goals, assists, flops, cleanSheets, rating, score
  → eliminateCard() freezes card at final rank

Leaderboard
  → score = goals×100 + assists×60 + cleanSheets×50 - flops×30 - reds×80
  → getTop(n) returns sorted ranking

MintPass
  → 2 USDT0 per card
  → 60% prize pool, 30% treasury
  → max 5 per wallet
```

## Match Schedule

- **Group Stage:** 12 groups of 4 teams, 72 total matches
- **Knockout:** Round of 32, QF, SF, Final
- **Simulation:** 12 matches per run, 2 runs per day (8 AM + 8 PM UTC)
- **Live mode:** Switches to oracle-fed real data at World Cup kickoff (June 11, 2026)

## Score Formula

```
score = 1000 + (goals × 100) + (assists × 60) + (cleanSheets × 50)
              - (flops × 30) - (redCards × 80) - (yellowCards × 10)
```

## Tokenomics

| Source | Split |
|--------|-------|
| Mint fee (2 USDT0) | 60% prize pool, 30% treasury, 10% retained |
| Trading royalty (2.5%) | 50% prize pool, 50% original minter |
| Tournament end | Top ranked cards claim prize pool via RewardDistributor |

## Tech Stack

| Layer | Tech |
|-------|------|
| Chain | X Layer Mainnet (Chain ID 196) |
| Contracts | Solidity 0.8.24, Foundry, OpenZeppelin ERC-721 |
| Metadata | Onchain SVG generated in tokenURI |
| Simulation | Python, FastAPI, pure probabilistic model (no numpy) |
| AI Agent | Groq llama-3.1-8b-instant for match commentary |
| Scheduler | Linux cron — 8 AM + 8 PM UTC daily |
| Frontend | Single-file HTML/CSS/JS served via Caddy |
| Social | NarratorAgent posts match reports to Moltbook |

## Setup

### 1. Install dependencies

```bash
pip install -r backend/requirements.txt --break-system-packages
```

### 2. Configure environment

```bash
cp backend/.env.example backend/.env
# Fill in: PRIVATE_KEY, WALLET_ADDRESS, GROQ_API_KEY
# Add contract addresses after deployment
```

### 3. Install Foundry and deploy contracts

```bash
curl -L https://foundry.paradigm.xyz | bash && foundryup
cd contracts
forge install OpenZeppelin/openzeppelin-contracts
forge install foundry-rs/forge-std
forge build
forge script script/Deploy.s.sol --rpc-url https://rpc.xlayer.tech --broadcast --private-key $PRIVATE_KEY
```

### 4. Register all 235 players onchain

```bash
cd backend
PYTHONPATH=/root/fantasy/fantasy/backend python3 register_players.py
```

### 5. Start the API

```bash
uvicorn main:app --host 0.0.0.0 --port 8001
```

### 6. Run first simulation

```bash
PYTHONPATH=/root/fantasy/fantasy/backend python3 agents/simulator_agent.py once 1
```

### 7. Set up twice-daily cron

```bash
(crontab -l; echo "0 8 * * * PYTHONPATH=/root/fantasy/fantasy/backend python3 /root/fantasy/fantasy/backend/agents/simulator_agent.py once >> /root/fantasy/sim.log 2>&1") | crontab -
(crontab -l; echo "0 20 * * * PYTHONPATH=/root/fantasy/fantasy/backend python3 /root/fantasy/fantasy/backend/agents/simulator_agent.py once >> /root/fantasy/sim.log 2>&1") | crontab -
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Contract info and status |
| GET | `/players` | All 235 registered players |
| GET | `/players/{id}` | Single player info |
| GET | `/leaderboard` | Top 20 ranked cards |
| GET | `/token/{id}/stats` | Live onchain stats for a token |
| GET | `/matches` | Full match history from chain |
| GET | `/mint/info` | Mint contract details |
| GET | `/simulate/preview` | Run a preview simulation |

## Why It Wins

- **Dynamic NFTs** — first sports cards that truly evolve match-to-match onchain
- **Simulation bridge** — pre-season builds real engagement before the real World Cup starts June 11
- **48 teams** — the entire World Cup 2026 field, 235 players, all registered onchain
- **Death mechanic** — scarcity increases naturally as teams get eliminated
- **Rich onchain data** — every stat, every match = verifiable tx (AI judge friendly)
- **Autonomous agents** — SimulatorAgent + NarratorAgent run without human intervention
- **Same contracts, real data** — switchToLiveMode() flips to oracle feeds at kickoff

---

Built by [@syke0x](https://github.com/davieslennox0) · OKX Build X Hackathon X Cup Edition · May 2026
