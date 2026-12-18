from dataclasses import dataclass, field
import random


@dataclass
class Batter:
    name: str
    pos: str
    contact: int  # 1-99: affects hits vs. outs
    power: int  # 1-99: affects XBH and HRs
    eye: int  # 1-99: affects walks (BB)

    # Season & Game Stats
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
    stuff: int  # 1-99: affects strikeouts and weak contact
    control: int  # 1-99: affects walks
    stamina: int = 100
    energy: int = 100

    # Stats tracked in outs recorded (3 outs = 1.0 IP)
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

