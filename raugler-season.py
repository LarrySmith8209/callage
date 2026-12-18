from dataclasses import dataclass, field
import random
from conferences import D1_CONFERENCES


@dataclass
class Game:
    week: int
    slot: str  # "Fri", "Sat", "Sun", "Tue", "Wed"
    home: str
    away: str
    is_conference: bool


def generate_college_schedule(
    conf_teams: list[str], non_conf_pool: list[str]
) -> list[Game]:
    """Generates a 14-week, 56-game college baseball schedule (10 conf series, 4 non-conf series + midweeks)."""
    schedule = []
    num_teams = len(conf_teams)

    # Rotate teams for 10 conference weekend series (30 games)
    rotation = conf_teams[:]
    for week in range(5, 15):  # Weeks 5-14 are conference play
        for i in range(num_teams // 2):
            t1, t2 = rotation[i], rotation[num_teams - 1 - i]
            home, away = (t1, t2) if week % 2 == 0 else (t2, t1)
            for day in ["Fri", "Sat", "Sun"]:
                schedule.append(Game(week, day, home, away, is_conference=True))
        rotation = [rotation[0]] + [rotation[-1]] + rotation[1:-1]

    # Weeks 1-4: Non-conference weekend series (12 games) + 14 midweek games = 26 games
    for team in conf_teams:
        for week in range(1, 5):
            opp = random.choice(non_conf_pool)
            for day in ["Fri", "Sat", "Sun"]:
                schedule.append(
                    Game(week, day, team, opp, is_conference=False)
                )
        for week in range(1, 15):
            opp = random.choice(non_conf_pool)
            schedule.append(Game(week, "Tue", team, opp, is_conference=False))

    return schedule
