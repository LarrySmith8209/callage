import random
class Pitcher:
    name: str
    role: str  # "SP1", "SP2", "SP3", "MID_SP", "RP", "CL"
    stuff: int  # 1-99 rating
    stamina: int  # Max pitches before effectiveness drops
    energy: int = 100  # 0-100%

    def pitch_game(self, pitches_thrown: int):
        drain = int((pitches_thrown / self.stamina) * 85)
        self.energy = max(0, self.energy - drain)

    def rest_day(self):
        # Starters recover ~20% per day; relievers recover ~35% per day
        recovery = 20 if "SP" in self.role else 35
        self.energy = min(100, self.energy + recovery)


def select_starter(staff: list[Pitcher], slot: str) -> Pitcher:
    role_map = {"Fri": "SP1", "Sat": "SP2", "Sun": "SP3", "Tue": "MID_SP"}
    target_role = role_map.get(slot, "MID_SP")

    # Pick designated starter if rested (>= 80% energy), otherwise grab freshest arm
    for p in staff:
        if p.role == target_role and p.energy >= 80:
            return p
    return max(staff, key=lambda p: p.energy)
