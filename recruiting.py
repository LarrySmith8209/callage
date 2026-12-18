from dataclasses import dataclass, field
import random


@dataclass
class Recruit:
    name: str
    pos: str  # Position ("SS", "CF", etc.) or Pitcher role ("SP1", "RP", etc.)
    is_pitcher: bool
    rating: int  # Current ability (45-85)
    potential: int  # Ceiling (60-99)
    stars: int  # 2 to 5 stars
    nil_demand: int  # Annual NIL cost in $K (e.g., 25 = $25,000)
    origin: str  # "High School" or "Transfer Portal"
    interest: dict[str, int] = field(default_factory=dict)  # team_name -> 0-100 score


@dataclass
class ProgramResources:
    team_name: str
    prestige: int
    recruiting_points: int = 1000  # Offseason scouting & pitching hours
    nil_budget: int = 350  # Total annual NIL pool in $K (e.g., $350K)
    scholarship_slots: int = 34  # Modern NCAA D1 34-man roster cap


FIRST_NAMES = [
    "Jaxon", "Cade", "Bryce", "Tanner", "Cole",
    "Mason", "Gavin", "Rhett", "Chase", "Kade",
]
LAST_NAMES = [
    "Miller", "Vaughn", "Brooks", "Mercer", "Callahan",
    "Hayes", "Barker", "Sutton", "Dalton", "Reed",
]


def generate_hs_recruiting_class(size: int = 450) -> list[Recruit]:
    """Generates a national High School recruiting class ranked 2 to 5 stars."""
    positions = ["CF", "SS", "1B", "DH", "3B", "RF", "LF", "C", "2B"]
    pitcher_roles = ["SP1", "SP2", "SP3", "MID_SP", "RP", "CL"]
    recruits: list[Recruit] = []

    for _ in range(size):
        is_pitcher = random.random() < 0.42
        pos = random.choice(pitcher_roles) if is_pitcher else random.choice(positions)
        roll = random.random()

        if roll < 0.06:  # 5-Star Blue Chip
            stars, rating, pot, nil = 5, random.randint(74, 82), random.randint(90, 99), random.randint(50, 110)
        elif roll < 0.25:  # 4-Star National Recruit
            stars, rating, pot, nil = 4, random.randint(66, 74), random.randint(82, 92), random.randint(20, 50)
        elif roll < 0.65:  # 3-Star D1 Starter
            stars, rating, pot, nil = 3, random.randint(58, 66), random.randint(72, 84), random.randint(5, 20)
        else:  # 2-Star Developmental
            stars, rating, pot, nil = 2, random.randint(50, 58), random.randint(64, 76), 0

        full_name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        recruits.append(Recruit(full_name, pos, is_pitcher, rating, pot, stars, nil, "High School"))

    return sorted(recruits, key=lambda r: (r.stars, r.rating), reverse=True)


def pitch_recruit(
    program: ProgramResources,
    recruit: Recruit,
    points_spent: int,
    nil_offer: int,
) -> str:
    """Spends recruiting points + NIL money to boost a recruit's interest."""
    if points_spent > program.recruiting_points:
        return "Not enough recruiting points."
    if nil_offer > program.nil_budget:
        return "Exceeds remaining NIL budget."

    program.recruiting_points -= points_spent

    nil_ratio = (nil_offer / recruit.nil_demand) if recruit.nil_demand > 0 else 1.2
    nil_bonus = 25 if nil_ratio >= 1.0 else int(nil_ratio * 15)
    prestige_bonus = (program.prestige - 65) // 3
    gain = int((points_spent / 10) + nil_bonus + prestige_bonus + random.randint(3, 12))

    current = recruit.interest.get(program.team_name, 0)
    recruit.interest[program.team_name] = min(100, current + max(5, gain))
    return (
        f"{recruit.name} ({recruit.stars}★ {recruit.pos}) interest in "
        f"{program.team_name}: {recruit.interest[program.team_name]}/100"
    )


def resolve_signing_day(
    teams_db: dict,
    programs: dict[str, ProgramResources],
    recruit_pool: list[Recruit],
    player_years: dict[str, int],
    batter_cls,
    pitcher_cls,
) -> list[str]:
    """
    AI programs pitch recruits to fill open roster spots, then all recruits
    sign with their highest-interest school that has NIL and roster room.
    """
    commitments: list[str] = []

    # 1. AI Recruiting Pass
    for team_name, team in teams_db.items():
        prog = programs[team_name]
        needed_batters = max(0, 9 - len(team.lineup))
        needed_pitchers = max(0, 6 - len(team.pitchers))
        if needed_batters + needed_pitchers == 0:
            continue

        max_stars = 5 if prog.prestige >= 80 else 4 if prog.prestige >= 68 else 3
        candidates = [
            r for r in recruit_pool
            if r.nil_demand <= prog.nil_budget
            and ((r.is_pitcher and needed_pitchers > 0) or (not r.is_pitcher and needed_batters > 0))
            and r.stars <= max_stars
        ]
        for target in random.sample(candidates, min(len(candidates), 6)):
            if prog.recruiting_points >= 100:
                pitch_recruit(prog, target, points_spent=100, nil_offer=target.nil_demand)

    # 2. Signing Day Resolution
    for rec in recruit_pool:
        if not rec.interest:
            continue
        ranked_suitors = sorted(rec.interest.items(), key=lambda x: x[1], reverse=True)
        for school_name, _ in ranked_suitors:
            team = teams_db[school_name]
            prog = programs[school_name]

            if rec.nil_demand > prog.nil_budget:
                continue

            if not rec.is_pitcher and len(team.lineup) < 9:
                prog.nil_budget -= rec.nil_demand
                team.lineup.append(
                    batter_cls(
                        name=rec.name,
                        pos=rec.pos,
                        contact=rec.rating,
                        power=max(45, rec.rating + random.randint(-5, 6)),
                        eye=max(45, rec.rating + random.randint(-4, 5)),
                    )
                )
                player_years[rec.name] = 1 if rec.origin == "High School" else 3
                commitments.append(
                    f"[SIGN] {rec.name} ({rec.stars}★ {rec.pos}, {rec.origin}) -> {school_name} (${rec.nil_demand}K NIL)"
                )
                break

            if rec.is_pitcher and len(team.pitchers) < 6:
                prog.nil_budget -= rec.nil_demand
                team.pitchers.append(
                    pitcher_cls(
                        name=rec.name,
                        role=rec.pos,
                        stuff=rec.rating,
                        control=max(45, rec.rating + random.randint(-5, 5)),
                    )
                )
                player_years[rec.name] = 1 if rec.origin == "High School" else 3
                commitments.append(
                    f"[SIGN] {rec.name} ({rec.stars}★ {rec.pos}, {rec.origin}) -> {school_name} (${rec.nil_demand}K NIL)"
                )
                break

    # 3. Walk-On Safety Net
    for team_name, team in teams_db.items():
        positions = ["CF", "SS", "1B", "DH", "3B", "RF", "LF", "C", "2B"]
        while len(team.lineup) < 9:
            pos = positions[len(team.lineup) % 9]
            walkon = batter_cls(f"{team_name[:4]} Walk-On {len(team.lineup)+1}", pos, 54, 52, 54)
            team.lineup.append(walkon)
            player_years[walkon.name] = 1

        roles = ["SP1", "SP2", "SP3", "MID_SP", "RP", "CL"]
        while len(team.pitchers) < 6:
            role = roles[len(team.pitchers) % 6]
            walkon = pitcher_cls(f"{team_name[:4]} Walk-On {role}", role, 54, 54)
            team.pitchers.append(walkon)
            player_years[walkon.name] = 1

    return commitments
