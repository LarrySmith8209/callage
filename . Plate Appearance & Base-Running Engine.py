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


def simulate_plate_appearance(batter: Batter, pitcher: Pitcher) -> str:
    """Resolves one plate appearance and updates player stats. Returns outcome_code."""
    # Fatigue penalty when pitcher drops below 40% energy
    fatigue_penalty = max(0, (40 - pitcher.energy) * 0.35)
    eff_stuff = max(20, pitcher.stuff - fatigue_penalty)
    eff_control = max(20, pitcher.control - fatigue_penalty)

    # Calculate outcome probabilities
    p_bb = max(0.04, min(0.20, 0.09 + (batter.eye - eff_control) * 0.0015))
    p_so = max(0.08, min(0.38, 0.20 + (eff_stuff - batter.contact) * 0.002))
    p_hit = max(0.15, min(0.42, 0.26 + (batter.contact - eff_stuff) * 0.002))

    roll = random.random()

    # 1. Walk (BB)
    if roll < p_bb:
        batter.bb += 1
        pitcher.bb += 1
        return "BB"

    # 2. Strikeout (SO)
    if roll < p_bb + p_so:
        batter.ab += 1
        batter.so += 1
        pitcher.so += 1
        pitcher.outs_recorded += 1
        return "SO"

    # 3. Ball in Play -> Hit
    if roll < p_bb + p_so + p_hit:
        batter.ab += 1
        batter.hits += 1
        pitcher.hits_allowed += 1

        # Determine hit type weighted by Power
        power_roll = random.random()
        hr_chance = max(0.03, min(0.32, 0.08 + (batter.power - 50) * 0.003))
        double_chance = 0.22

        if power_roll < hr_chance:
            batter.hr += 1
            return "HR"
        elif power_roll < hr_chance + double_chance:
            batter.doubles += 1
            return "2B"
        return "1B"

    # 4. Ball in Play -> Field Out
    batter.ab += 1
    pitcher.outs_recorded += 1
    return "OUT"


def advance_runners(bases: list[bool], outcome: str) -> tuple[list[bool], int]:
    """Updates [1B, 2B, 3B] occupancy and returns (new_bases, runs_scored)."""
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
