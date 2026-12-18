from dataclasses import dataclass, field
import random
from conferences import D1_BASEBALL_TEAMS, D1_CONFERENCES


# ==========================================
# 1. DATA MODELS (PLAYERS, TEAMS, STANDINGS)
# ==========================================
@dataclass
class Batter:
    name: str
    pos: str
    contact: int
    power: int
    eye: int
    ab: int = 0
    hits: int = 0
    doubles: int = 0
    hr: int = 0
    rbi: int = 0
    bb: int = 0
    so: int = 0

    @property
    def avg(self) -> float:
        return self.hits / self.ab if self.ab > 0 else 0.000


@dataclass
class Pitcher:
    name: str
    role: str  # "SP1", "SP2", "SP3", "MID_SP", "RP", "CL"
    stuff: int
    control: int
    stamina: int = 100
    energy: int = 100
    outs_recorded: int = 0
    hits_allowed: int = 0
    er: int = 0
    bb: int = 0
    so: int = 0

    @property
    def ip(self) -> str:
        return f"{self.outs_recorded // 3}.{self.outs_recorded % 3}"

    @property
    def era(self) -> float:
        innings = self.outs_recorded / 3.0
        return (self.er * 9.0) / innings if innings > 0 else 0.00

    def rest_day(self):
        recovery = 20 if "SP" in self.role else 35
        self.energy = min(100, self.energy + recovery)


@dataclass
class Team:
    name: str
    conference: str
    prestige: int
    lineup: list[Batter]
    pitchers: list[Pitcher]


@dataclass
class TeamRecord:
    team_name: str
    conference: str
    conf_wins: int = 0
    conf_losses: int = 0
    overall_wins: int = 0
    overall_losses: int = 0
    runs_scored: int = 0
    runs_allowed: int = 0

    @property
    def conf_pct(self) -> float:
        g = self.conf_wins + self.conf_losses
        return self.conf_wins / g if g > 0 else 0.000

    @property
    def overall_pct(self) -> float:
        g = self.overall_wins + self.overall_losses
        return self.overall_wins / g if g > 0 else 0.000

    @property
    def run_diff(self) -> int:
        return self.runs_scored - self.runs_allowed


@dataclass
class Conference:
    name: str
    teams: list[str]
    records: dict[str, TeamRecord] = field(init=False)

    def __post_init__(self):
        self.records = {t: TeamRecord(t, self.name) for t in self.teams}

    def get_standings(self) -> list[TeamRecord]:
        return sorted(
            self.records.values(),
            key=lambda r: (r.conf_pct, r.overall_pct, r.run_diff),
            reverse=True,
        )


# ==========================================
# 2. ROSTER & SCHEDULE GENERATORS
# ==========================================
POWER_CONFERENCES = {"ACC", "SEC", "Big 12", "Big Ten", "Pac-12", "Big West", "Sun Belt"}


def generate_team(name: str, conf: str) -> Team:
    base = 74 if conf in POWER_CONFERENCES else 64
    prestige = min(95, max(50, base + random.randint(-8, 12)))
    positions = ["CF", "SS", "1B", "DH", "3B", "RF", "LF", "C", "2B"]

    lineup = [
        Batter(
            name=f"{name[:4].strip()} Bat {i+1}",
            pos=pos,
            contact=min(99, max(45, prestige + random.randint(-12, 12))),
            power=min(99, max(40, prestige + random.randint(-15, 15))),
            eye=min(99, max(45, prestige + random.randint(-12, 12))),
        )
        for i, pos in enumerate(positions)
    ]

    roles = ["SP1", "SP2", "SP3", "MID_SP", "RP", "CL"]
    pitchers = [
        Pitcher(
            name=f"{name[:4].strip()} {role}",
            role=role,
            stuff=min(99, max(45, prestige + random.randint(-10, 14))),
            control=min(99, max(45, prestige + random.randint(-10, 12))),
        )
        for role in roles
    ]
    return Team(name, conf, prestige, lineup, pitchers)


@dataclass
class Game:
    week: int
    slot: str
    home: str
    away: str
    is_conference: bool


def build_season_schedule(leagues: dict[str, Conference], all_team_names: list[str]) -> list[Game]:
    schedule = []
    for conf_name, conf in leagues.items():
        teams = conf.teams[:]
        if len(teams) < 2:
            continue

        # Add BYE placeholder if odd number of teams in conference
        if len(teams) % 2 != 0:
            teams.append("BYE")

        n = len(teams)
        rotation = teams[:]
        # 10 weeks of 3-game conference series (Weeks 5-14)
        for week in range(5, 15):
            for i in range(n // 2):
                t1, t2 = rotation[i], rotation[n - 1 - i]
                if "BYE" in (t1, t2):
                    continue
                home, away = (t1, t2) if week % 2 == 0 else (t2, t1)
                for day in ["Fri", "Sat", "Sun"]:
                    schedule.append(Game(week, day, home, away, is_conference=True))
            rotation = [rotation[0]] + [rotation[-1]] + rotation[1:-1]

    # Non-conference series (Weeks 1-4) & Midweek games (Weeks 1-14)
    for team in all_team_names:
        for week in range(1, 5):
            opp = random.choice(all_team_names)
            if opp != team:
                for day in ["Fri", "Sat", "Sun"]:
                    schedule.append(Game(week, day, team, opp, is_conference=False))
        for week in range(1, 15):
            opp = random.choice(all_team_names)
            if opp != team:
                schedule.append(Game(week, "Tue", team, opp, is_conference=False))

    return schedule


# ==========================================
# 3. AT-BAT & GAME SIMULATION ENGINE
# ==========================================
def simulate_plate_appearance(batter: Batter, pitcher: Pitcher) -> str:
    fatigue_penalty = max(0, (40 - pitcher.energy) * 0.35)
    eff_stuff = max(20, pitcher.stuff - fatigue_penalty)
    eff_control = max(20, pitcher.control - fatigue_penalty)

    p_bb = max(0.04, min(0.20, 0.09 + (batter.eye - eff_control) * 0.0015))
    p_so = max(0.08, min(0.38, 0.20 + (eff_stuff - batter.contact) * 0.002))
    p_hit = max(0.15, min(0.42, 0.26 + (batter.contact - eff_stuff) * 0.002))

    roll = random.random()
    if roll < p_bb:
        batter.bb += 1
        pitcher.bb += 1
        return "BB"
    if roll < p_bb + p_so:
        batter.ab += 1
        batter.so += 1
        pitcher.so += 1
        pitcher.outs_recorded += 1
        return "SO"
    if roll < p_bb + p_so + p_hit:
        batter.ab += 1
        batter.hits += 1
        pitcher.hits_allowed += 1
        p_roll = random.random()
        hr_chance = max(0.03, min(0.32, 0.08 + (batter.power - 50) * 0.003))
        if p_roll < hr_chance:
            batter.hr += 1
            return "HR"
        if p_roll < hr_chance + 0.22:
            batter.doubles += 1
            return "2B"
        return "1B"

    batter.ab += 1
    pitcher.outs_recorded += 1
    return "OUT"


def advance_runners(bases: list[bool], outcome: str) -> tuple[list[bool], int]:
    b1, b2, b3 = bases
    runs = 0
    if outcome == "BB":
        if b1 and b2 and b3:
            runs += 1
        elif b1 and b2:
            b3 = True
        elif b1:
            b2 = True
        b1 = True
    elif outcome == "1B":
        runs += int(b3) + int(b2)
        b3, b2, b1 = b1, False, True
    elif outcome == "2B":
        runs += int(b3) + int(b2) + int(b1)
        b3, b2, b1 = False, True, False
    elif outcome == "HR":
        runs += int(b3) + int(b2) + int(b1) + 1
        b1, b2, b3 = False, False, False
    return [b1, b2, b3], runs


def pick_starter(team: Team, slot: str) -> Pitcher:
    role_map = {"Fri": "SP1", "Sat": "SP2", "Sun": "SP3", "Tue": "MID_SP"}
    target = role_map.get(slot, "MID_SP")
    for p in team.pitchers:
        if p.role == target and p.energy >= 75:
            return p
    return max(team.pitchers, key=lambda p: p.energy)


def play_game(away: Team, home: Team, slot: str = "Fri") -> tuple[int, int]:
    scores = {away.name: 0, home.name: 0}
    bat_idx = {away.name: 0, home.name: 0}

    # Set active pitcher (Starter + Bullpen queue)
    active_p = {
        away.name: pick_starter(away, slot),
        home.name: pick_starter(home, slot),
    }
    bullpen = {
        away.name: [p for p in away.pitchers if p.role in ("RP", "CL")],
        home.name: [p for p in home.pitchers if p.role in ("RP", "CL")],
    }

    inning = 1
    while True:
        for bat_team, pitch_team in [(away, home), (home, away)]:
            if inning >= 9 and bat_team == home and scores[home.name] > scores[away.name]:
                break

            outs = 0
            bases = [False, False, False]
            while outs < 3:
                batter = bat_team.lineup[bat_idx[bat_team.name] % 9]
                pitcher = active_p[pitch_team.name]

                # Pull tired pitcher for rested reliever
                if pitcher.energy < 25 and bullpen[pitch_team.name]:
                    active_p[pitch_team.name] = bullpen[pitch_team.name].pop(0)
                    pitcher = active_p[pitch_team.name]

                outcome = simulate_plate_appearance(batter, pitcher)
                pitcher.energy = max(0, pitcher.energy - random.randint(2, 4))

                if outcome in ("SO", "OUT"):
                    outs += 1
                else:
                    bases, runs = advance_runners(bases, outcome)
                    scores[bat_team.name] += runs
                    batter.rbi += runs
                    pitcher.er += runs
                    if inning >= 9 and bat_team == home and scores[home.name] > scores[away.name]:
                        outs = 3  # Walk-off win

                bat_idx[bat_team.name] += 1

        if inning >= 9 and scores[away.name] != scores[home.name]:
            break
        inning += 1

    # Rest all pitchers slightly between games
    for team in (away, home):
        for p in team.pitchers:
            p.rest_day()

    return scores[away.name], scores[home.name]


# ==========================================
# 4. POSTSEASON & MAIN GAME LOOP
# ==========================================
def run_conf_tournament(conf: Conference, teams_db: dict[str, Team]) -> str:
    standings = conf.get_standings()
