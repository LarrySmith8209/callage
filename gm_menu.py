from conferences import D1_BASEBALL_TEAMS, D1_CONFERENCES  # Ensure your file is named conferences.py
from main import (
    Batter,
    Conference,
    Pitcher,
    build_season_schedule,
    generate_team,
    play_game,
    run_conf_tournament,
)
from offseason import run_offseason_hub


def choose_user_team(teams_db: dict) -> str:
    print("=== NCAA DIVISION I BASEBALL GM SIMULATOR ===")
    while True:
        query = input(
            "\nEnter your school name (or type 'list' to see conferences): "
        ).strip()
        if query.lower() == "list":
            for conf, schools in D1_BASEBALL_TEAMS.items():
                if schools:
                    print(f"  {conf}: {', '.join(schools[:5])}...")
            continue

        matches = [t for t in teams_db if query.lower() in t.lower()]
        if len(matches) == 1:
            return matches[0]
        if len(matches) > 1:
            print(f"Multiple matches found: {', '.join(matches[:10])}")
        else:
            print("School not found. Try again (e.g., 'Clemson', 'LSU', 'Oregon State').")


def view_roster(team, player_years: dict[str, int]):
    year_labels = {1: "FR", 2: "SO", 3: "JR", 4: "SR"}
    print(f"\n=== {team.name.upper()} ROSTER (Prestige: {team.prestige}) ===")
    print(f"{'Name':<20} {'Pos':<5} {'Yr':<4} {'CON':>4} {'PWR':>4} {'EYE':>4} {'AVG':>6} {'HR':>3} {'RBI':>4}")
    for b in team.lineup:
        yr = year_labels.get(player_years.get(b.name, 1), "FR")
        print(
            f"{b.name:<20} {b.pos:<5} {yr:<4} {b.contact:>4} {b.power:>4} {b.eye:>4} "
            f"{b.avg:>6.3f} {b.hr:>3} {b.rbi:>4}"
        )

    print(f"\n{'Pitcher':<20} {'Role':<6} {'Yr':<4} {'STF':>4} {'CTL':>4} {'IP':>6} {'ERA':>6} {'SO':>4}")
    for p in team.pitchers:
        yr = year_labels.get(player_years.get(p.name, 1), "FR")
        print(
            f"{p.name:<20} {p.role:<6} {yr:<4} {p.stuff:>4} {p.control:>4} "
            f"{p.ip:>6} {p.era:>6.2f} {p.so:>4}"
        )


def view_standings(conf: Conference, user_team: str):
    print(f"\n=== {conf.name} STANDINGS ===")
    print(f"{'Rank':<5} {'Team':<22} {'CONF':<8} {'OVR':<8} {'DIFF':>6}")
    for idx, r in enumerate(conf.get_standings(), 1):
        marker = " *" if r.team_name == user_team else ""
        conf_rec = f"{r.conf_wins}-{r.conf_losses}"
        ovr_rec = f"{r.overall_wins}-{r.overall_losses}"
        print(f"{idx:<5} {r.team_name + marker:<22} {conf_rec:<8} {ovr_rec:<8} {r.run_diff:+6d}")


def start_dynasty():
    leagues: dict[str, Conference] = {}
    teams_db = {}
    player_years: dict[str, int] = {}

    for conf_name in D1_CONFERENCES:
        schools = D1_BASEBALL_TEAMS.get(conf_name, [])
        if not schools:
            continue
        leagues[conf_name] = Conference(conf_name, schools)
        for s in schools:
            t = generate_team(s, conf_name)
            teams_db[s] = t
            for idx, b in enumerate(t.lineup):
                player_years[b.name] = (idx % 4) + 1
            for idx, p in enumerate(t.pitchers):
                player_years[p.name] = (idx % 4) + 1

    user_team_name = choose_user_team(teams_db)
    user_team = teams_db[user_team_name]
    user_conf = leagues[user_team.conference]
    season_year = 2027

    while True:
        # Reset records & stats for new season
        for conf in leagues.values():
            conf.__post_init__()
        for t in teams_db.values():
            for b in t.lineup:
                b.ab = b.hits = b.doubles = b.hr = b.rbi = b.bb = b.so = 0
            for p in t.pitchers:
                p.outs_recorded = p.hits_allowed = p.er = p.bb = p.so = 0
                p.energy = 100

        schedule = build_season_schedule(leagues, list(teams_db.keys()))
        current_week = 1

        while current_week <= 14:
            rec = user_conf.records[user_team_name]
            print(
                f"\n--- {season_year} SEASON | WEEK {current_week}/14 | "
                f"{user_team_name} ({rec.overall_wins}-{rec.overall_losses}, "
                f"Conf: {rec.conf_wins}-{rec.conf_losses}) ---"
            )
            print("1. Sim Current Week")
            print("2. Sim Remainder of Regular Season")
            print("3. View My Roster & Player Stats")
            print("4. View Conference Standings")
            print("5. Quit Dynasty")

            cmd = input("Choose action: ").strip()
            if cmd in ("1", "2"):
                target_week = current_week if cmd == "1" else 14
                for w in range(current_week, target_week + 1):
                    week_games = [g for g in schedule if g.week == w]
                    for g in week_games:
                        away_s, home_s = play_game(teams_db[g.away], teams_db[g.home], g.slot)
                        winner = g.home if home_s > away_s else g.away
                        loser = g.away if winner == g.home else g.home

                        if user_team_name in (g.home, g.away) and cmd == "1":
                            print(f"  [Week {w} {g.slot}] {g.away} {away_s} @ {g.home} {home_s}")

                        for t_name, is_win, rs, ra in [
                            (winner, True, max(home_s, away_s), min(home_s, away_s)),
                            (loser, False, min(home_s, away_s), max(home_s, away_s)),
                        ]:
                            t_rec = leagues[teams_db[t_name].conference].records[t_name]
                            t_rec.runs_scored += rs
                            t_rec.runs_allowed += ra
                            if is_win:
                                t_rec.overall_wins += 1
                                if g.is_conference:
                                    t_rec.conf_wins += 1
                            else:
                                t_rec.overall_losses += 1
                                if g.is_conference:
                                    t_rec.conf_losses += 1
                current_week = target_week + 1
            elif cmd == "3":
                view_roster(user_team, player_years)
            elif cmd == "4":
                view_standings(user_conf, user_team_name)
            elif cmd == "5":
                return

        # Postseason
        print("\n=== POSTSEASON ===")
        auto_bids = [run_conf_tournament(c, teams_db) for c in leagues.values()]
        if user_team_name in auto_bids:
            print(f"CONGRATULATIONS! {user_team_name} won the {user_conf.name} Tournament!")

        all_recs = [r for c in leagues.values() for r in c.records.values()]
        at_large = sorted(
            [r for r in all_recs if r.team_name not in auto_bids],
            key=lambda r: (r.overall_pct, r.run_diff),
            reverse=True,
        )
        field_64 = auto_bids + [r.team_name for r in at_large[: 64 - len(auto_bids)]]
        print(
            f"NCAA Tournament Status: {'IN THE FIELD OF 64!' if user_team_name in field_64 else 'Missed Tournament'}"
        )

        # Simulate 64-team bracket
        bracket = field_64[:]
        while len(bracket) > 1:
            nxt = []
            for i in range(0, len(bracket), 2):
                t1, t2 = teams_db[bracket[i]], teams_db[bracket[i + 1]]
                s1, s2 = play_game(t2, t1, "Fri")
                nxt.append(t1.name if s1 >= s2 else t2.name)
            bracket = nxt
        print(f"{season_year} National Champion: {bracket[0]}")

        # Offseason Hub (properly inside start_dynasty loop)
        run_offseason_hub(
            user_team_name=user_team_name,
            teams_db=teams_db,
            leagues=leagues,
            player_years=player_years,
            champion=bracket[0],
            batter_cls=Batter,
            pitcher_cls=Pitcher,
        )
        season_year += 1


if __name__ == "__main__":
    start_dynasty()



