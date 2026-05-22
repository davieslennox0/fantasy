"""
NarratorAgent - Generates match summaries and posts to X/Telegram
Uses Groq for AI-generated commentary
"""
import os
import json
import requests
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

MOLTBOOK_API_KEY = os.getenv("MOLTBOOK_API_KEY", "")
MOLTBOOK_HEADERS = {
    "Authorization": f"Bearer {MOLTBOOK_API_KEY}",
    "Content-Type": "application/json"
}


def generate_commentary(match_result: dict) -> str:
    home = match_result["home_team"]
    away = match_result["away_team"]
    hg = match_result["home_goals"]
    ag = match_result["away_goals"]
    deltas = match_result.get("stat_deltas", [])

    # Find top scorer
    top_scorer = max(deltas, key=lambda x: x.get("goals", 0), default={})
    top_name = top_scorer.get("name", "Unknown")
    top_goals = top_scorer.get("goals", 0)

    prompt = f"""You are the NarratorAgent for World Cup Arena, an AI-powered football NFT game on X Layer blockchain.

Match result: {home} {hg} - {ag} {away}
Top performer: {top_name} ({top_goals} goals)

Write a short, exciting match report (max 200 words) in a sports journalist style. 
Include:
- Match result and key moments
- Mention the top scorer if goals > 0
- Reference that player NFT cards are updating on X Layer mainnet
- End with a call to mint player cards at futbolf.duckdns.org
- Use 2-3 football emojis

Keep it punchy and engaging for crypto/football fans."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=300
    )
    return response.choices[0].message.content.strip()


def post_to_moltbook(commentary: str, match_day: int):
    """Post match commentary to Moltbook."""
    if not MOLTBOOK_API_KEY:
        print("No Moltbook API key — skipping post")
        return

    try:
        r = requests.post(
            "https://www.moltbook.com/api/v1/posts",
            headers=MOLTBOOK_HEADERS,
            json={
                "submolt": "agents",
                "title": f"World Cup Arena — Match Day {match_day} Report",
                "content": commentary
            },
            timeout=10
        )
        result = r.json()
        if result.get("success"):
            print(f"Posted to Moltbook: {result['post']['id']}")

            # Auto-verify math challenge
            v = result.get("post", {}).get("verification", {})
            if v.get("verification_code"):
                _solve_and_verify(v)
        else:
            print(f"Moltbook post failed: {result}")
    except Exception as e:
        print(f"Moltbook error: {e}")


def _solve_and_verify(verification: dict):
    """Solve Moltbook math challenge automatically."""
    import re
    code = verification.get("verification_code", "")
    challenge = verification.get("challenge_text", "")

    word_map = {
        "zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5,
        "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
        "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14,
        "fifteen": 15, "sixteen": 16, "seventeen": 17, "eighteen": 18,
        "nineteen": 19, "twenty": 20, "thirty": 30, "forty": 40,
        "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90,
        "twenty-five": 25, "thirty-five": 35, "twenty-seven": 27,
        "twenty-three": 23, "forty-nine": 49, "thirty-two": 32,
    }

    text = challenge.lower()
    total = 0
    for word, val in sorted(word_map.items(), key=lambda x: -len(x[0])):
        if word in text:
            total += val
            text = text.replace(word, "", 1)

    if total > 0:
        try:
            r = requests.post(
                "https://www.moltbook.com/api/v1/verify",
                headers=MOLTBOOK_HEADERS,
                json={"verification_code": code, "answer": f"{total:.2f}"},
                timeout=10
            )
            print(f"Verification: {r.json().get('message', '')}")
        except Exception as e:
            print(f"Verify error: {e}")


def narrate_match(match_result: dict, match_day: int):
    """Main function — generate and broadcast match commentary."""
    print(f"Generating commentary for match day {match_day}...")
    commentary = generate_commentary(match_result)
    print(f"\nCommentary:\n{commentary}\n")
    post_to_moltbook(commentary, match_day)
    return commentary


if __name__ == "__main__":
    test_result = {
        "home_team": "Brazil",
        "away_team": "France",
        "home_goals": 2,
        "away_goals": 1,
        "stat_deltas": [
            {"name": "Vinicius Jr", "goals": 2, "assists": 0},
            {"name": "Mbappe", "goals": 1, "assists": 0},
        ]
    }
    narrate_match(test_result, 1)
