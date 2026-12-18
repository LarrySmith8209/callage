import random
from recruiting import Recruit


def process_roster_turnover(
    teams_db: dict,
    player_years: dict[str, int],
) -> tuple[list[Recruit], list[str]]:
    """
    Advances player class years (1=FR, 2=SO, 3=JR, 4=SR), graduates seniors,
    sends top juniors/seniors to the MLB Draft, and places breakout mid-major
    players into the Transfer Portal.
    """
    portal_pool: list[Recruit] = []
    departures_log: list[str] = []

    for team_name, team in teams_db.items():
        # --- Process Batters ---
        surviving_batters = []
        for b in team.lineup:
            yr = player_years.get(b.name, random.randint(1, 4)) + 1
            player_years[b.name] = yr
            ovr = (b.contact + b.power + b.eye) // 3

            # 1. Graduation (After Senior year)
            if yr > 4:
                departures_log.append(f"[GRAD] {b.name} ({team_name})")
                continue

            # 2. MLB Draft (Juniors/Seniors with 82+ OVR)
            if yr >= 3 and ovr >= 82 and random.random() < 0.65:
                departures_log.append(f"[MLB DRAFT] {b.name} ({team_name}, JR, {ovr} OVR)")
                continue

            # 3. Transfer Portal (Mid-major stars jumping up)
            if yr in (2, 3) and ovr >= 76 and team.prestige < 72 and random.random() < 0.30:
                departures_log.append(f"[PORTAL] {b.name} left {team_name} ({ovr} OVR)")
                portal_pool.append(
                    Recruit(
                        name=b.name,
                        pos=b.pos,
                        is_pitcher=False,
                        rating=ovr,
                        potential=min(99, ovr + random.randint(3, 10)),
                        stars=4 if ovr >= 80 else 3,
                        nil_demand=max(15, (ovr - 65) * 4),
                        origin="Transfer Portal",
                    )
                )
                continue

            # Offseason Player Progression
            b.contact = min(99, b.contact + random.randint(1, 4))
            b.power = min(99, b.power + random.randint(1, 4))
            b.eye = min(99, b.eye + random.randint(1, 3))
            surviving_batters.append(b)

        team.lineup = surviving_batters

        # --- Process Pitchers ---
        surviving_pitchers = []
        for p in team.pitchers:
            yr = player_years.get(p.name, random.randint(1, 4)) + 1
            player_years[p.name] = yr
            ovr = (p.stuff + p.control) // 2

            if yr > 4:
                departures_log.append(f"[GRAD] {p.name} ({team_name})")
                continue

            if yr >= 3 and ovr >= 82 and random.random() < 0.65:
                departures_log.append(f"[MLB DRAFT] {p.name} ({team_name}, JR, {ovr} OVR)")
                continue

            if yr in (2, 3) and ovr >= 76 and team.prestige < 72 and random.random() < 0.30:
                departures_log.append(f"[PORTAL] {p.name} left {team_name} ({ovr} OVR)")
                portal_pool.append(
                    Recruit(
                        name=p.name,
                        pos=p.role,
                        is_pitcher=True,
                        rating=ovr,
                        potential=min(99, ovr + random.randint(3, 10)),
                        stars=4 if ovr >= 80 else 3,
                        nil_demand=max(15, (ovr - 65) * 4),
                        origin="Transfer Portal",
                    )
                )
                continue

            p.stuff = min(99, p.stuff + random.randint(1, 4))
            p.control = min(99, p.control + random.randint(1, 4))
            surviving_pitchers.append(p)

        team.pitchers = surviving_pitchers

    return portal_pool, departures_log
