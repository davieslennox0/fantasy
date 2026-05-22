"""
World Cup Arena 2026 - Full 48-Team Match Simulation Engine
Pure Python, no numpy required
"""
import random
import math
from dataclasses import dataclass
from typing import List, Dict, Tuple

@dataclass
class PlayerStats:
    player_id: int
    name: str
    team: str
    position: str
    attack: float
    defense: float
    form: float
    stamina: float

@dataclass
class StatDelta:
    token_id: int
    goals: int
    assists: int
    flops: int
    clean_sheets: int
    yellows: int
    reds: int
    match_rating: int

@dataclass
class MatchResult:
    home_team: str
    away_team: str
    home_goals: int
    away_goals: int
    summary: str
    stat_deltas: List[StatDelta]

# ── All 48 World Cup 2026 Teams ──────────────────────────────────────────────
TEAMS = {
    # Hosts
    "USA":             {"attack":0.74,"defense":0.72,"form":0.73},
    "Mexico":          {"attack":0.73,"defense":0.70,"form":0.72},
    "Canada":          {"attack":0.70,"defense":0.68,"form":0.69},
    # UEFA
    "England":         {"attack":0.83,"defense":0.80,"form":0.82},
    "France":          {"attack":0.90,"defense":0.82,"form":0.87},
    "Germany":         {"attack":0.82,"defense":0.81,"form":0.80},
    "Spain":           {"attack":0.84,"defense":0.80,"form":0.83},
    "Portugal":        {"attack":0.85,"defense":0.76,"form":0.82},
    "Netherlands":     {"attack":0.80,"defense":0.79,"form":0.79},
    "Belgium":         {"attack":0.78,"defense":0.76,"form":0.76},
    "Croatia":         {"attack":0.76,"defense":0.77,"form":0.76},
    "Switzerland":     {"attack":0.72,"defense":0.74,"form":0.73},
    "Austria":         {"attack":0.73,"defense":0.71,"form":0.72},
    "Norway":          {"attack":0.74,"defense":0.70,"form":0.72},
    "Scotland":        {"attack":0.68,"defense":0.67,"form":0.67},
    "Czechia":         {"attack":0.68,"defense":0.67,"form":0.68},
    "Turkey":          {"attack":0.72,"defense":0.69,"form":0.70},
    "Sweden":          {"attack":0.70,"defense":0.69,"form":0.70},
    "Bosnia":          {"attack":0.67,"defense":0.65,"form":0.66},
    # CONMEBOL
    "Argentina":       {"attack":0.87,"defense":0.78,"form":0.86},
    "Brazil":          {"attack":0.88,"defense":0.83,"form":0.85},
    "Colombia":        {"attack":0.78,"defense":0.74,"form":0.77},
    "Ecuador":         {"attack":0.72,"defense":0.70,"form":0.71},
    "Uruguay":         {"attack":0.76,"defense":0.75,"form":0.75},
    "Paraguay":        {"attack":0.68,"defense":0.67,"form":0.67},
    # CONCACAF
    "Panama":          {"attack":0.65,"defense":0.65,"form":0.65},
    "Curacao":         {"attack":0.62,"defense":0.61,"form":0.61},
    "Haiti":           {"attack":0.60,"defense":0.60,"form":0.60},
    # CAF
    "Morocco":         {"attack":0.78,"defense":0.78,"form":0.78},
    "Senegal":         {"attack":0.75,"defense":0.73,"form":0.74},
    "Nigeria":         {"attack":0.73,"defense":0.70,"form":0.71},
    "Egypt":           {"attack":0.72,"defense":0.71,"form":0.71},
    "Cameroon":        {"attack":0.70,"defense":0.68,"form":0.69},
    "South Africa":    {"attack":0.67,"defense":0.66,"form":0.66},
    "Tunisia":         {"attack":0.67,"defense":0.67,"form":0.67},
    "Algeria":         {"attack":0.68,"defense":0.67,"form":0.68},
    "Mali":            {"attack":0.66,"defense":0.65,"form":0.65},
    "Ivory Coast":     {"attack":0.70,"defense":0.67,"form":0.69},
    # AFC
    "Japan":           {"attack":0.78,"defense":0.76,"form":0.77},
    "South Korea":     {"attack":0.76,"defense":0.74,"form":0.75},
    "Iran":            {"attack":0.72,"defense":0.73,"form":0.72},
    "Saudi Arabia":    {"attack":0.70,"defense":0.68,"form":0.69},
    "Australia":       {"attack":0.70,"defense":0.69,"form":0.69},
    "Qatar":           {"attack":0.65,"defense":0.65,"form":0.65},
    "Jordan":          {"attack":0.64,"defense":0.65,"form":0.64},
    "Uzbekistan":      {"attack":0.67,"defense":0.66,"form":0.66},
    # OFC
    "New Zealand":     {"attack":0.63,"defense":0.62,"form":0.62},
}

TEAM_LIST = list(TEAMS.keys())

# ── Group Stage (12 groups of 4 teams) ───────────────────────────────────────
GROUPS = {
    "A": ["USA", "Morocco", "Argentina", "Norway"],
    "B": ["Mexico", "Senegal", "Germany", "Colombia"],
    "C": ["Canada", "Japan", "France", "Ecuador"],
    "D": ["England", "South Korea", "Brazil", "Panama"],
    "E": ["Spain", "Nigeria", "Portugal", "Uruguay"],
    "F": ["Netherlands", "Egypt", "Croatia", "Paraguay"],
    "G": ["Belgium", "Iran", "Australia", "Switzerland"],
    "H": ["Turkey", "Saudi Arabia", "Austria", "Ivory Coast"],
    "I": ["Sweden", "Cameroon", "Scotland", "Qatar"],
    "J": ["Bosnia", "Tunisia", "Algeria", "Jordan"],
    "K": ["Czechia", "South Africa", "Uzbekistan", "Curacao"],
    "L": ["New Zealand", "Mali", "Haiti", "Mexico"],
}

# Group stage: each team plays 3 matches (round robin within group = 6 matches per group)
# 12 groups × 6 matches = 72 group stage matches
GROUP_MATCHES = []
for group, teams in GROUPS.items():
    for i in range(len(teams)):
        for j in range(i+1, len(teams)):
            GROUP_MATCHES.append((teams[i], teams[j], f"Group {group}"))

# Knockout stage (simplified - using top teams)
KNOCKOUT_MATCHES = [
    # Round of 32 (16 matches)
    ("Argentina","Norway"),("Morocco","Colombia"),("Brazil","Panama"),("England","South Korea"),
    ("France","Ecuador"),("Spain","Portugal"),("Germany","Senegal"),("Netherlands","Uruguay"),
    ("Japan","Belgium"),("Iran","Switzerland"),("Turkey","Austria"),("Cameroon","Sweden"),
    ("Algeria","Czechia"),("South Africa","Uzbekistan"),("Italy","Croatia"),("USA","Mali"),
    # Quarter finals
    ("Argentina","Morocco"),("Brazil","England"),("France","Spain"),("Germany","Netherlands"),
    ("Japan","Turkey"),("Algeria","South Africa"),("Argentina","Brazil"),("France","Germany"),
    # Semi finals
    ("Brazil","France"),("Argentina","Germany"),
    # Final
    ("Brazil","Argentina"),
]

ALL_MATCHES = [(h, a) for h, a, *_ in GROUP_MATCHES] + KNOCKOUT_MATCHES

# Compressed: 24 matches per day (all 48 teams play once per day in group stage)
DAILY_SCHEDULE = []
# Day 1: Groups A-F first round (12 matches)
# Day 2: Groups G-L first round (12 matches)
# Day 3: Groups A-F second round
# etc.

def get_day_matches(day: int) -> List[Tuple[str, str]]:
    """Get matches for a given simulation day. 24 matches per 2 days."""
    idx = (day - 1) % len(ALL_MATCHES)
    # Return 12 matches per day
    start = idx * 12 % len(ALL_MATCHES)
    matches = []
    for i in range(12):
        match_idx = (start + i) % len(ALL_MATCHES)
        matches.append(ALL_MATCHES[match_idx])
    return matches


def simulate_goals(team_attack: float, opp_defense: float) -> int:
    expected = max(0.3, (team_attack * 2.5) - (opp_defense * 1.5) + random.gauss(0, 0.3))
    goals = 0
    p = math.exp(-expected)
    cumulative = p
    r = random.random()
    while r > cumulative and goals < 8:
        goals += 1
        p *= expected / goals
        cumulative += p
    return goals


def simulate_player_match(player: PlayerStats, team_goals: int, opp_goals: int) -> StatDelta:
    is_gk = player.position == "Goalkeeper"
    goals = assists = flops = clean_sheets = yellows = reds = 0

    if is_gk:
        clean_sheets = 1 if opp_goals == 0 else 0
        rating_base = 65 - (opp_goals * 8) + (10 if clean_sheets else 0)
    else:
        goal_prob = player.attack * 0.35 * (team_goals / max(1, team_goals + 0.5))
        for _ in range(max(1, team_goals)):
            if random.random() < goal_prob:
                goals += 1
            elif random.random() < 0.4:
                assists += 1
        if random.random() < (1 - player.form) * 0.3:
            flops += 1
        if random.random() < 0.08:
            yellows += 1
        if random.random() < 0.01:
            reds += 1
        rating_base = 60 + int(player.form * 20) + goals * 8 + assists * 5 - flops * 10 - reds * 15

    rating = max(40, min(99, rating_base + random.randint(-5, 5)))
    return StatDelta(
        token_id=player.player_id,
        goals=goals, assists=assists, flops=flops,
        clean_sheets=clean_sheets, yellows=yellows, reds=reds,
        match_rating=rating
    )


def simulate_match(home_team: str, away_team: str, players: List[PlayerStats]) -> MatchResult:
    home = TEAMS.get(home_team, {"attack":0.7,"defense":0.7,"form":0.7})
    away = TEAMS.get(away_team, {"attack":0.7,"defense":0.7,"form":0.7})

    home_goals = simulate_goals(home["attack"] * 1.05, away["defense"])
    away_goals = simulate_goals(away["attack"], home["defense"])

    stat_deltas = []
    for player in players:
        if player.team not in [home_team, away_team]:
            continue
        team_goals = home_goals if player.team == home_team else away_goals
        opp_goals = away_goals if player.team == home_team else home_goals
        delta = simulate_player_match(player, team_goals, opp_goals)
        stat_deltas.append(delta)
        player.form = min(1.0, max(0.3, player.form + random.gauss(0, 0.05)))

    result = "Draw" if home_goals == away_goals else (
        f"{home_team} win" if home_goals > away_goals else f"{away_team} win"
    )
    summary = f"{home_team} {home_goals} - {away_goals} {away_team}. {result}. World Cup Arena simulation on X Layer."

    return MatchResult(
        home_team=home_team, away_team=away_team,
        home_goals=home_goals, away_goals=away_goals,
        summary=summary, stat_deltas=stat_deltas
    )


if __name__ == "__main__":
    print(f"Total teams: {len(TEAMS)}")
    print(f"Group stage matches: {len(GROUP_MATCHES)}")
    print(f"Total matches: {len(ALL_MATCHES)}")
    print(f"Day 1 matches: {len(get_day_matches(1))}")
