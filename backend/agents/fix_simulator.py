with open("simulator_agent.py") as f:
    content = f.read()

old = '''    # 2. Batch update stats
    if result.stat_deltas:
        print(f"Updating {len(result.stat_deltas)} player stats...")
        deltas_tuple = [
            (d.token_id, d.goals, d.assists, d.flops,
             d.clean_sheets, d.yellows, d.reds, d.match_rating)
            for d in result.stat_deltas
        ]
        tx, ok = send_tx(engine.functions.batchUpdateStats(deltas_tuple), gas=800000)
        print(f"Stats tx: {tx} | {'OK' if ok else 'FAILED'}")'''

new = '''    # 2. Batch update stats — only for minted tokens
    if result.stat_deltas:
        card = w3.eth.contract(
            address=Web3.to_checksum_address(CARD_ADDRESS),
            abi=CARD_ABI
        )
        total_minted = card.functions.totalMinted().call()
        print(f"Total minted: {total_minted}")

        valid_deltas = [
            (d.token_id, d.goals, d.assists, d.flops,
             d.clean_sheets, d.yellows, d.reds, d.match_rating)
            for d in result.stat_deltas
            if d.token_id <= total_minted
        ]
        if valid_deltas:
            print(f"Updating {len(valid_deltas)} player stats...")
            tx, ok = send_tx(engine.functions.batchUpdateStats(valid_deltas), gas=800000)
            print(f"Stats tx: {tx} | {'OK' if ok else 'FAILED'}")
        else:
            print("No valid minted tokens to update")'''

content = content.replace(old, new)
with open("simulator_agent.py", "w") as f:
    f.write(content)
print("Done")
