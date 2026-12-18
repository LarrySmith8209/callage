from dataclasses import dataclass, field

D1_CONFERENCES = [
    "America East", "American", "Atlantic 10", "ACC", "ASUN",
    "Big 12", "Big East", "Big South", "Big Ten", "Big West",
    "CAA", "Conference USA", "Horizon League", "Ivy League", "MAAC",
    "MAC", "MEAC", "Missouri Valley", "Mountain West", "NEC",
    "Ohio Valley", "Pac-12", "Patriot League", "SEC", "SoCon",
    "Southland", "SWAC", "Summit League", "Sun Belt", "WCC",
]

D1_BASEBALL_TEAMS = {
    "America East": [
        "Albany", "Binghamton", "Bryant", "Maine", "NJIT",
        "UMass Lowell", "UMBC",
    ],
    "American": [
        "Charlotte", "East Carolina", "Florida Atlantic", "Memphis", "Rice",
        "South Florida", "Tulane", "UAB", "UTSA", "Wichita State",
    ],
    "Atlantic 10": [
        "Davidson", "Dayton", "Fordham", "George Mason", "George Washington",
        "La Salle", "Rhode Island", "Richmond", "Saint Joseph's", "Saint Louis",
        "St. Bonaventure", "VCU",
    ],
    "ACC": [
        "Boston College", "California", "Clemson", "Duke", "Florida State",
        "Georgia Tech", "Louisville", "Miami (FL)", "NC State", "North Carolina",
        "Notre Dame", "Pittsburgh", "Stanford", "Virginia", "Virginia Tech",
        "Wake Forest",
    ],
    "ASUN": [
        "Austin Peay", "Bellarmine", "Central Arkansas", "Eastern Kentucky",
        "FGCU", "Jacksonville", "Lipscomb", "North Alabama", "North Florida",
        "Queens", "Stetson", "West Georgia",
    ],
    "Big 12": [
        "Arizona", "Arizona State", "Baylor", "BYU", "Cincinnati",
        "Houston", "Kansas", "Kansas State", "Oklahoma State", "TCU",
        "Texas Tech", "UCF", "Utah", "West Virginia",
    ],
    "Big East": [
        "Butler", "Creighton", "Georgetown", "Seton Hall", "St. John's",
        "UConn", "Villanova", "Xavier",
    ],
    "Big South": [
        "Charleston Southern", "Gardner-Webb", "High Point", "Longwood",
        "Presbyterian", "Radford", "UNC Asheville", "USC Upstate", "Winthrop",
    ],
    "Big Ten": [
        "Illinois", "Indiana", "Iowa", "Maryland", "Michigan",
        "Michigan State", "Minnesota", "Nebraska", "Northwestern", "Ohio State",
        "Oregon", "Penn State", "Purdue", "Rutgers", "UCLA",
        "USC", "Washington",
    ],
    "Big West": [
        "Cal Poly", "Cal State Bakersfield", "Cal State Fullerton", "Cal State Northridge",
        "Hawaii", "Long Beach State", "UC Davis", "UC Irvine", "UC Riverside",
        "UC San Diego", "UC Santa Barbara",
    ],
    "CAA": [
        "Campbell", "Charleston", "Delaware", "Elon", "Hofstra",
        "Monmouth", "North Carolina A&T", "Northeastern", "Stony Brook",
        "Towson", "UNCW", "William & Mary",
    ],
    "Conference USA": [
        "FIU", "Jacksonville State", "Kennesaw State", "Liberty",
        "Louisiana Tech", "Middle Tennessee", "Missouri State",
        "New Mexico State", "Sam Houston", "Western Kentucky",
    ],
    "Horizon League": [
        "Milwaukee", "Northern Kentucky", "Oakland", "Purdue Fort Wayne",
        "Wright State", "Youngstown State",
    ],
    "Ivy League": [
        "Brown", "Columbia", "Cornell", "Dartmouth", "Harvard",
        "Penn", "Princeton", "Yale",
    ],
    "MAAC": [
        "Canisius", "Fairfield", "Iona", "Manhattan", "Marist",
        "Merrimack", "Mount St. Mary's", "Niagara", "Quinnipiac",
        "Rider", "Sacred Heart", "Saint Peter's", "Siena",
    ],
    "MAC": [
        "Akron", "Ball State", "Bowling Green", "Central Michigan",
        "Eastern Michigan", "Kent State", "Miami (OH)", "Northern Illinois",
        "Ohio", "Toledo", "Western Michigan",
    ],
    "MEAC": [],
    "Missouri Valley": [
        "Belmont", "Bradley", "Evansville", "Illinois State", "Indiana State",
        "Murray State", "Southern Illinois", "UIC", "Valparaiso",
    ],
    "Mountain West": [
        "Air Force", "Grand Canyon", "Nevada", "New Mexico", "San Jose State",
        "UNLV",
    ],
    "NEC": [
        "Central Connecticut", "Coppin State", "Delaware State", "Fairleigh Dickinson",
        "Le Moyne", "LIU", "Maryland Eastern Shore", "Mercyhurst",
        "New Haven", "Norfolk State", "Stonehill", "Wagner",
    ],
    "Ohio Valley": [
        "Eastern Illinois", "Lindenwood", "Little Rock", "Morehead State",
        "SIU Edwardsville", "Southeast Missouri State", "Southern Indiana",
        "Tennessee Tech", "UT Martin", "Western Illinois",
    ],
    "Pac-12": [
        "Dallas Baptist", "Fresno State", "Gonzaga", "Oregon State",
        "San Diego State", "Texas State", "Washington State",
    ],
    "Patriot League": [
        "Army", "Bucknell", "Holy Cross", "Lafayette", "Lehigh", "Navy",
    ],
    "SEC": [
        "Alabama", "Arkansas", "Auburn", "Florida", "Georgia",
        "Kentucky", "LSU", "Mississippi State", "Missouri", "Oklahoma",
        "Ole Miss", "South Carolina", "Tennessee", "Texas", "Texas A&M",
        "Vanderbilt",
    ],
    "SoCon": [
        "ETSU", "Mercer", "Samford", "The Citadel", "UNC Greensboro",
        "VMI", "Western Carolina", "Wofford",
    ],
    "Southland": [
        "Houston Christian", "Incarnate Word", "Lamar", "McNeese",
        "New Orleans", "Nicholls", "Northwestern State", "Southeastern Louisiana",
        "Stephen F. Austin", "Texas A&M-Corpus Christi", "UTRGV",
    ],
    "SWAC": [
        "Alabama A&M", "Alabama State", "Alcorn State", "Arkansas-Pine Bluff",
        "Bethune-Cookman", "Florida A&M", "Grambling State", "Jackson State",
        "Mississippi Valley State", "Prairie View A&M", "Southern", "Texas Southern",
    ],
    "Summit League": [
        "North Dakota State", "Northern Colorado", "Omaha", "Oral Roberts",
        "South Dakota State", "St. Thomas",
    ],
    "Sun Belt": [
        "Appalachian State", "Arkansas State", "Coastal Carolina", "Georgia Southern",
        "Georgia State", "James Madison", "Louisiana", "Marshall",
        "Old Dominion", "South Alabama", "Southern Miss", "Troy", "ULM",
    ],
    "WCC": [
        "Loyola Marymount", "Pacific", "Pepperdine", "Portland",
        "Saint Mary's", "San Diego", "San Francisco", "Santa Clara", "Seattle",
    ],
}


@dataclass
class TeamRecord:
    team_name: str
    conference: str
    conf_wins: int = 0
    conf_losses: int = 0
    overall_wins: int = 0
    overall_losses: int = 0
    home_wins: int = 0
    home_losses: int = 0
    away_wins: int = 0
    away_losses: int = 0
    runs_scored: int = 0
    runs_allowed: int = 0
    streak: int = 0

    @property
    def conf_pct(self) -> float:
        games = self.conf_wins + self.conf_losses
        return self.conf_wins / games if games > 0 else 0.000

    @property
    def overall_pct(self) -> float:
        games = self.overall_wins + self.overall_losses
        return self.overall_wins / games if games > 0 else 0.000

    @property
    def run_diff(self) -> int:
        return self.runs_scored - self.runs_allowed

    @property
    def streak_str(self) -> str:
        if self.streak > 0:
            return f"W{self.streak}"
        if self.streak < 0:
            return f"L{abs(self.streak)}"
        return "-"


@dataclass
class conference_standings:
    name: str
    teams: list[str]
    records: dict[str, TeamRecord] = field(init=False)

    def __post_init__(self):
        self.reset()

    def reset(self):
        """Resets all records at the start of a new season."""
        self.records = {team: TeamRecord(team, self.name) for team in self.teams}

    def record_game(
        self,
        home: str,
        away: str,
        home_score: int,
        away_score: int,
        is_conference: bool,
    ):
        """Updates overall, conference, home/away, run diff, and streak stats."""
        home_won = home_score > away_score

        if home in self.records:
            rec = self.records[home]
            rec.runs_scored += home_score
            rec.runs_allowed += away_score
            if home_won:
                rec.overall_wins += 1
                rec.home_wins += 1
                rec.streak = rec.streak + 1 if rec.streak > 0 else 1
                if is_conference and away in self.records:
                    rec.conf_wins += 1
            else:
                rec.overall_losses += 1
                rec.home_losses += 1
                rec.streak = rec.streak - 1 if rec.streak < 0 else -1
                if is_conference and away in self.records:
                    rec.conf_losses += 1

        if away in self.records:
            rec = self.records[away]
            rec.runs_scored += away_score
            rec.runs_allowed += home_score
            if not home_won:
                rec.overall_wins += 1
                rec.away_wins += 1
                rec.streak = rec.streak + 1 if rec.streak > 0 else 1
                if is_conference and home in self.records:
                    rec.conf_wins += 1
            else:
                rec.overall_losses += 1
                rec.away_losses += 1
                rec.streak = rec.streak - 1 if rec.streak < 0 else -1
                if is_conference and home in self.records:
                    rec.conf_losses += 1

    def get_sorted(self) -> list[TeamRecord]:
        """Returns records sorted by Conference Win %, Overall Win %, and Run Diff."""
        return sorted(
            self.records.values(),
            key=lambda r: (r.conf_pct, r.overall_pct, r.run_diff),
            reverse=True,
        )

    def games_behind(self, leader: TeamRecord, team: TeamRecord) -> str:
        gb = ((leader.conf_wins - team.conf_wins) + (team.conf_losses - leader.conf_losses)) / 2
        return "-" if gb == 0 else f"{gb:.1f}"

    def display(self, highlight_team: str | None = None) -> str:
        """Formats the conference standings table for terminal output."""
        standings = self.get_sorted()
        if not standings:
            return f"=== {self.name} STANDINGS (No Teams) ==="

        leader = standings[0]
