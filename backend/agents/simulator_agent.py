"""
SimulatorAgent - Runs multiple matches per day, submits results onchain
48 teams, 12 matches per day, repeating schedule
"""
import os, json, time, sys
from web3 import Web3
from dotenv import load_dotenv

# Add parent dir to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from simulation import simulate_match, get_day_matches, PlayerStats, TEAMS

load_dotenv()

w3 = Web3(Web3.HTTPProvider(os.getenv("RPC_URL", "https://rpc.xlayer.tech")))
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
WALLET = Web3.to_checksum_address(os.getenv("WALLET_ADDRESS"))
CHAIN_ID = int(os.getenv("CHAIN_ID", 196))
ENGINE_ADDRESS = os.getenv("TOURNAMENT_ENGINE_ADDRESS", "")
CARD_ADDRESS = os.getenv("PLAYER_CARD_ADDRESS", "")

def load_abi(name):
    base = os.path.dirname(os.path.abspath(__file__))
    with open(f"{base}/../abis/{name}.json") as f:
        return json.load(f)

ENGINE_ABI = load_abi("TournamentEngine")
CARD_ABI = load_abi("PlayerCard")

# Build player database from register_players.py data
def build_player_db():
    from register_players import PLAYERS as PLAYER_LIST
    db = {}
    for pid, name, team, position, nationality in PLAYER_LIST:
        attack = TEAMS.get(team, {}).get("attack", 0.7)
        defense = TEAMS.get(team, {}).get("defense", 0.7)
        form = TEAMS.get(team, {}).get("form", 0.7)
        is_gk = position == "Goalkeeper"
        db[pid] = PlayerStats(
            player_id=pid, name=name, team=team,
            position=position,
            attack=0.3 if is_gk else attack + 0.05,
            defense=0.92 if is_gk else defense,
            form=form, stamina=0.85
        )
    return db

PLAYERS_DB = build_player_db()


def send_tx(fn, gas=500000):
    nonce = w3.eth.get_transaction_count(WALLET, "pending")
    tx = fn.build_transaction({
        "from": WALLET, "nonce": nonce,
        "gas": gas, "gasPrice": w3.eth.gas_price, "chainId": CHAIN_ID
    })
    signed = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=120)
    return tx_hash.hex(), receipt["status"] == 1


def run_day_simulation(day: int):
    """Run all matches for a given day."""
    matches = get_day_matches(day)
    print(f"\n=== Day {day}: {len(matches)} matches ===")

    engine = w3.eth.contract(
        address=Web3.to_checksum_address(ENGINE_ADDRESS), abi=ENGINE_ABI
    )
    card = w3.eth.contract(
        address=Web3.to_checksum_address(CARD_ADDRESS), abi=CARD_ABI
    )
    total_minted = card.functions.totalMinted().call()
    print(f"Total minted cards: {total_minted}")

    for home_team, away_team in matches:
        print(f"\n  {home_team} vs {away_team}")
        players = list(PLAYERS_DB.values())
        result = simulate_match(home_team, away_team, players)
        print(f"  Result: {result.home_goals} - {result.away_goals}")

        # Record match onchain
        tx, ok = send_tx(engine.functions.recordMatch(
            home_team, away_team,
            result.home_goals, result.away_goals,
            result.summary
        ))
        print(f"  Record: {tx[:16]}... | {'OK' if ok else 'FAILED'}")

        # Update minted token stats
        valid_deltas = [
            (d.token_id, d.goals, d.assists, d.flops,
             d.clean_sheets, d.yellows, d.reds, d.match_rating)
            for d in result.stat_deltas
            if d.token_id <= total_minted
        ]
        if valid_deltas:
            tx, ok = send_tx(engine.functions.batchUpdateStats(valid_deltas), gas=800000)
            print(f"  Stats ({len(valid_deltas)} tokens): {'OK' if ok else 'FAILED'}")

        time.sleep(2)  # avoid rate limiting

    # Generate daily commentary
    try:
        from narrator_agent import narrate_match
        last_home, last_away = matches[-1]
        last_result = simulate_match(last_home, last_away, list(PLAYERS_DB.values()))
        narrate_match({
            "home_team": last_home,
            "away_team": last_away,
            "home_goals": last_result.home_goals,
            "away_goals": last_result.away_goals,
            "stat_deltas": []
        }, day)
    except Exception as e:
        print(f"Commentary error: {e}")

    print(f"\nDay {day} complete.")


def run_forever(interval_seconds=43200):  # every 12 hours = 2 runs per day
    day = 1
    print("SimulatorAgent started. 12 matches per run, 2 runs per day...")
    while True:
        try:
            run_day_simulation(day)
            day += 1
        except Exception as e:
            print(f"Day error: {e}")
        print(f"Next run in {interval_seconds}s...")
        time.sleep(interval_seconds)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "once":
        day = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        run_day_simulation(day)
    else:
        run_forever()
