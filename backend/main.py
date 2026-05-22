"""
World Cup Arena - FastAPI Backend
Serves simulation data, leaderboard, and player stats
"""
import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(
    title="World Cup Arena API",
    description="AI-powered football NFT simulation on X Layer",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

w3 = Web3(Web3.HTTPProvider(os.getenv("RPC_URL", "https://rpc.xlayer.tech")))

PLAYER_CARD_ADDRESS = os.getenv("PLAYER_CARD_ADDRESS", "")
TOURNAMENT_ENGINE_ADDRESS = os.getenv("TOURNAMENT_ENGINE_ADDRESS", "")
LEADERBOARD_ADDRESS = os.getenv("LEADERBOARD_ADDRESS", "")
MINT_PASS_ADDRESS = os.getenv("MINT_PASS_ADDRESS", "")

def load_abi(name):
    try:
        with open(f"abis/{name}.json") as f:
            return json.load(f)
    except:
        return []

PLAYERS_DB = {
    1: {"name": "Vinicius Jr", "team": "Brazil", "position": "Forward", "nationality": "Brazil"},
    2: {"name": "Rodrygo", "team": "Brazil", "position": "Forward", "nationality": "Brazil"},
    3: {"name": "Alisson", "team": "Brazil", "position": "Goalkeeper", "nationality": "Brazil"},
    4: {"name": "Marquinhos", "team": "Brazil", "position": "Defender", "nationality": "Brazil"},
    5: {"name": "Florian Wirtz", "team": "Germany", "position": "Midfielder", "nationality": "Germany"},
    6: {"name": "Kai Havertz", "team": "Germany", "position": "Forward", "nationality": "Germany"},
    7: {"name": "Manuel Neuer", "team": "Germany", "position": "Goalkeeper", "nationality": "Germany"},
    8: {"name": "Kylian Mbappe", "team": "France", "position": "Forward", "nationality": "France"},
    9: {"name": "Antoine Griezmann", "team": "France", "position": "Forward", "nationality": "France"},
    10: {"name": "Mike Maignan", "team": "France", "position": "Goalkeeper", "nationality": "France"},
    11: {"name": "Lionel Messi", "team": "Argentina", "position": "Forward", "nationality": "Argentina"},
    12: {"name": "Julian Alvarez", "team": "Argentina", "position": "Forward", "nationality": "Argentina"},
    13: {"name": "Enzo Fernandez", "team": "Argentina", "position": "Midfielder", "nationality": "Argentina"},
    14: {"name": "Jude Bellingham", "team": "England", "position": "Midfielder", "nationality": "England"},
    15: {"name": "Harry Kane", "team": "England", "position": "Forward", "nationality": "England"},
    16: {"name": "Phil Foden", "team": "England", "position": "Midfielder", "nationality": "England"},
    17: {"name": "Pedri", "team": "Spain", "position": "Midfielder", "nationality": "Spain"},
    18: {"name": "Lamine Yamal", "team": "Spain", "position": "Forward", "nationality": "Spain"},
    19: {"name": "Alvaro Morata", "team": "Spain", "position": "Forward", "nationality": "Spain"},
    20: {"name": "Cristiano Ronaldo", "team": "Portugal", "position": "Forward", "nationality": "Portugal"},
    21: {"name": "Bruno Fernandes", "team": "Portugal", "position": "Midfielder", "nationality": "Portugal"},
    22: {"name": "Rafael Leao", "team": "Portugal", "position": "Forward", "nationality": "Portugal"},
    23: {"name": "Virgil van Dijk", "team": "Netherlands", "position": "Defender", "nationality": "Netherlands"},
    24: {"name": "Xavi Simons", "team": "Netherlands", "position": "Midfielder", "nationality": "Netherlands"},
    25: {"name": "Cody Gakpo", "team": "Netherlands", "position": "Forward", "nationality": "Netherlands"},
}

@app.get("/")
def root():
    return {
        "name": "World Cup Arena",
        "tagline": "AI-powered football NFT simulation on X Layer",
        "chain": "X Layer Mainnet (Chain ID 196)",
        "contracts": {
            "PlayerCard": PLAYER_CARD_ADDRESS,
            "TournamentEngine": TOURNAMENT_ENGINE_ADDRESS,
            "Leaderboard": LEADERBOARD_ADDRESS,
            "MintPass": MINT_PASS_ADDRESS,
        }
    }

@app.get("/players")
def get_players():
    return {"players": PLAYERS_DB}

@app.get("/players/{player_id}")
def get_player(player_id: int):
    if player_id not in PLAYERS_DB:
        raise HTTPException(status_code=404, detail="Player not found")
    return PLAYERS_DB[player_id]

@app.get("/leaderboard")
def get_leaderboard():
    if not LEADERBOARD_ADDRESS:
        return {"leaderboard": [], "message": "Contracts not deployed yet"}
    try:
        lb = w3.eth.contract(
            address=Web3.to_checksum_address(LEADERBOARD_ADDRESS),
            abi=load_abi("Leaderboard")
        )
        entries = lb.functions.getTop(20).call()
        result = []
        for e in entries:
            token_id, score, is_alive, final_rank, last_updated = e
            result.append({
                "tokenId": token_id,
                "score": score,
                "isAlive": is_alive,
                "finalRank": final_rank,
                "lastUpdated": last_updated
            })
        return {"leaderboard": result}
    except Exception as e:
        return {"leaderboard": [], "error": str(e)}

@app.get("/token/{token_id}/stats")
def get_token_stats(token_id: int):
    if not PLAYER_CARD_ADDRESS:
        return {"message": "Contracts not deployed yet"}
    try:
        card = w3.eth.contract(
            address=Web3.to_checksum_address(PLAYER_CARD_ADDRESS),
            abi=load_abi("PlayerCard")
        )
        stats = card.functions.stats(token_id).call()
        player_id = card.functions.tokenToPlayer(token_id).call()
        player = PLAYERS_DB.get(player_id, {})
        return {
            "tokenId": token_id,
            "player": player,
            "stats": {
                "goals": stats[0],
                "assists": stats[1],
                "flops": stats[2],
                "cleanSheets": stats[3],
                "yellowCards": stats[4],
                "redCards": stats[5],
                "score": stats[6],
                "matchRating": stats[7] / 10,
                "isAlive": stats[8],
                "finalRank": stats[9]
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/matches")
def get_matches():
    if not TOURNAMENT_ENGINE_ADDRESS:
        return {"matches": [], "message": "Contracts not deployed yet"}
    try:
        engine = w3.eth.contract(
            address=Web3.to_checksum_address(TOURNAMENT_ENGINE_ADDRESS),
            abi=load_abi("TournamentEngine")
        )
        history = engine.functions.getMatchHistory().call()
        result = []
        for m in history:
            match_day, home, away, hg, ag, ts, summary = m
            result.append({
                "matchDay": match_day,
                "homeTeam": home,
                "awayTeam": away,
                "homeGoals": hg,
                "awayGoals": ag,
                "timestamp": ts,
                "summary": summary
            })
        return {"matches": result}
    except Exception as e:
        return {"matches": [], "error": str(e)}

@app.get("/mint/info")
def mint_info():
    return {
        "mintAddress": MINT_PASS_ADDRESS,
        "price": "2 USDT0",
        "chain": "X Layer Mainnet",
        "chainId": 196,
        "usdt0": "0x779Ded0c9e1022225f8E0630b35a9b54bE713736",
        "maxPerWallet": 5,
        "players": list(PLAYERS_DB.keys())
    }

@app.get("/simulate/preview")
def simulate_preview():
    from simulation import simulate_match, get_match_schedule, PlayerStats
    players = [
        PlayerStats(1, "Vinicius Jr", "Brazil", "Forward", 0.90, 0.55, 0.85, 0.88),
        PlayerStats(3, "Alisson", "Brazil", "Goalkeeper", 0.30, 0.92, 0.88, 0.90),
        PlayerStats(8, "Kylian Mbappe", "France", "Forward", 0.95, 0.55, 0.90, 0.92),
        PlayerStats(10, "Mike Maignan", "France", "Goalkeeper", 0.28, 0.88, 0.85, 0.87),
    ]
    result = simulate_match("Brazil", "France", players)
    return {
        "homeTeam": result.home_team,
        "awayTeam": result.away_team,
        "homeGoals": result.home_goals,
        "awayGoals": result.away_goals,
        "summary": result.summary,
        "statDeltas": [
            {"tokenId": d.token_id, "goals": d.goals, "assists": d.assists,
             "flops": d.flops, "matchRating": d.match_rating / 10}
            for d in result.stat_deltas
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8001, reload=False)
