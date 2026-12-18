from dataclasses import dataclass
import random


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


@dataclass
class Team:
    name: str
    lineup: list[Batter]
    pitchers: list[Pitcher]  # [Starter, Reliever1, Closer]


def simulate_plate_appearance(
    batter: Batter, pitcher: Pitcher
) -> tuple[str, int]:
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
        return "BB", 0

    if roll < p_bb + p_so:
        batter.ab += 1
        batter.so += 1
        pitcher.so += 1
        pitcher.outs_recorded += 1
        return "SO", 0

    if roll < p_bb + p_so + p_hit:
        batter.ab += 1
        batter.hits += 1
        pitcher.hits_allowed += 1

        power_roll = random.random()
        hr_chance = max(0.03, min(0.32, 0.08 + (batter.power - 50) * 0.003))
        double_chance = 0.22

        if power_roll < hr_chance:
            batter.hr += 1
            return "HR", 0
        elif power_roll < hr_chance + double_chance:
            batter.doubles += 1
            return "2B", 0
        return "1B", 0

    batter.ab += 1
    pitcher.outs_recorded += 1
    return "OUT", 0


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
        b3 = b1
        b2 = False
        b1 = True
    elif outcome == "2B":
        runs += int(b3) + int(b2) + int(b1)
        b3 = False
        b2 = True
        b1 = False
    elif outcome == "HR":
        runs += int(b3) + int(b2) + int(b1) + 1
        b1, b2, b3 = False, False, False

    return [b1, b2, b3], runs


def simulate_game(away: Team, home: Team) -> str:
    scores = {away.name: 0, home.name: 0}
    bat_idx = {away.name: 0, home.name: 0}
    pitch_idx = {away.name: 0, home.name: 0}

    inning = 1
    while True:
        for batting_team, pitching_team in [(away, home), (home, away)]:
            if (
                inning >= 9
                and batting_team == home
                and scores[home.name] > scores[away.name]
            ):
                break

            outs = 0
            bases = [False, False, False]

            while outs < 3:
                batter = batting_team.lineup[bat_idx[batting_team.name] % 9]
                pitcher = pitching_team.pitchers[pitch_idx[pitching_team.name]]

                if pitcher.energy < 25 and pitch_idx[
                    pitching_team.name
                ] + 1 < len(pitching_team.pitchers):
                    pitch_idx[pitching_team.name] += 1
                    pitcher = pitching_team.pitchers[
                        pitch_idx[pitching_team.name]
                    ]

                outcome, _ = simulate_plate_appearance(batter, pitcher)
                pitcher.energy = max(0, pitcher.energy - random.randint(2, 4))

                if outcome in ("SO", "OUT"):
                    outs += 1
                else:
                    bases, runs = advance_runners(bases, outcome)
                    scores[batting_team.name] += runs
                    batter.rbi += runs
                    pitcher.er += runs

                bat_idx[batting_team.name] += 1

        if inning >= 9 and scores[away.name] != scores[home.name]:
            break
        inning += 1

    return format_box_score(away, home, scores, inning)


def format_box_score(
    away: Team, home: Team, scores: dict[str, int], innings: int
) -> str:
    lines = [
        f"FINAL ({innings} INN): {away.name} {scores[away.name]} -"
        f" {home.name} {scores[home.name]}\n"
    ]
    for team in (away, home):
        lines.append(f"--- {team.name} BATTING ---")
        lines.append(
            f"{'Player':<16} {'Pos':<4} {'AB':>3} {'H':>3} {'2B':>3} {'HR':>3}"
            f" {'RBI':>4} {'BB':>3} {'SO':>3} {'AVG':>6}"
        )
        for b in team.lineup:
            lines.append(
                f"{b.name:<16} {b.pos:<4} {b.ab:>3} {b.hits:>3}"
                f" {b.doubles:>3} {b.hr:>3} {b.rbi:>4} {b.bb:>3} {b.so:>3}"
                f" {b.avg:>6.3f}"
            )
        lines.append(f"\n--- {team.name} PITCHING ---")
        lines.append(
            f"{'Pitcher':<16} {'IP':>5} {'H':>3} {'ER':>3} {'BB':>3} {'SO':>3}"
            f" {'ERA':>6}"
        )
        for p in team.pitchers:
            if p.outs_recorded > 0 or p.hits_allowed > 0 or p.bb > 0:
                lines.append(
                    f"{p.name:<16} {p.ip:>5} {p.hits_allowed:>3} {p.er:>3}"
                    f" {p.bb:>3} {p.so:>3} {p.era:>6.2f}"
                )
        lines.append("")
    return "\n".join(lines)


def make_sample_team(name: str) -> Team:
    positions = ["CF", "SS", "1B", "DH", "3B", "RF", "LF", "C", "2B"]
    lineup = [
        Batter(
            f"{name[:3]} Batter {i+1}",
            pos,
            random.randint(60, 88),
            random.randint(55, 90),
            random.randint(60, 85),
        )
        for i, pos in enumerate(positions)
    ]
    pitchers = [
        Pitcher(f"{name[:3]} Ace", stuff=84, control=78),
        Pitcher(f"{name[:3]} Reliever", stuff=79, control=72),
        Pitcher(f"{name[:3]} Closer", stuff=88, control=80),
    ]
    return Team(name, lineup, pitchers)


print(
    simulate_game(make_sample_team("Clemson"), make_sample_team("Wake Forest"))
)
