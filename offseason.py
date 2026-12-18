from recruiting import (
    ProgramResources,
    generate_hs_recruiting_class,
    pitch_recruit,
    resolve_signing_day,
)
from transfers import process_roster_turnover


def create_offseason_programs(teams_db: dict) -> dict[str, ProgramResources]:
    """Initializes recruiting points and NIL budgets ($K) scaled by school prestige."""
    return {
        name: ProgramResources(
            team_name=name,
            prestige=team.prestige,
            recruiting_points=1000,
            nil_budget=max(50, (team.prestige - 50) * 15),
        )
        for name, team in teams_db.items()
    }


def update_program_prestige(teams_db: dict, leagues: dict, champion: str):
    """Adjusts team prestige slightly based on season win percentage and championships."""
    for conf in leagues.values():
        for rec in conf.records.values():
            team = teams_db[rec.team_name]
            if rec.team_name == champion:
                team.prestige = min(99, team.prestige + 4)
            elif rec.overall_pct >= 0.700:
                team.prestige = min(99, team.prestige + 2)
            elif rec.overall_pct <= 0.350:
                team.prestige = max(45, team.prestige - 2)


def run_offseason_hub(
    user_team_name: str,
    teams_db: dict,
    leagues: dict,
    player_years: dict[str, int],
    champion: str,
    batter_cls,
    pitcher_cls,
):
    """Full interactive offseason controller: prestige updates, turnover, portal/HS scouting, and signing day."""
    print("\n" + "=" * 56)
    print("OFFSEASON HUB: GRADUATION, DRAFT, PORTAL & RECRUITING")
    print("=" * 56)

    # 1. Update prestige & generate NIL/recruiting budgets
    update_program_prestige(teams_db, leagues, champion)
    programs = create_offseason_programs(teams_db)

    # 2. Process graduations, MLB Draft declarations, and Transfer Portal entries
    portal_pool, departures = process_roster_turnover(teams_db, player_years)
    hs_class = generate_hs_recruiting_class(size=450)
    combined_pool = portal_pool + hs_class

    user_departures = [
        d for d in departures if f"({user_team_name}" in d or f"left {user_team_name}" in d
    ]
    print(f"\n[{user_team_name} Offseason Departures ({len(user_departures)})]")
    for line in user_departures or ["  None! Entire roster returned."]:
        print(f"  {line}")

    user_prog = programs[user_team_name]
    user_team = teams_db[user_team_name]

    # 3. Interactive Scouting & NIL Offer Loop
    while True:
        print(
            f"\n[{user_team_name} Recruiting Board] Prestige: {user_team.prestige} | "
            f"Points: {user_prog.recruiting_points} | NIL Budget: ${user_prog.nil_budget}K | "
            f"Roster: {len(user_team.lineup)}/9 Batters, {len(user_team.pitchers)}/6 Pitchers"
        )
        print("1. Scout Transfer Portal Targets")
        print("2. Scout Top High School Recruits")
        print("3. Pitch a Recruit (Spend Points + Offer NIL)")
        print("4. View Current Roster Needs")
        print("5. Advance to National Signing Day")

        choice = input("Select option: ").strip()

        if choice == "1":
            top_portal = sorted(portal_pool, key=lambda r: r.rating, reverse=True)[:15]
            if not top_portal:
                print("\nNo players entered the Transfer Portal this offseason.")
                continue
            print(f"\n{'ID':<4} {'Name':<18} {'Pos':<6} {'Stars':<6} {'OVR':>4} {'NIL Demand':>11} {'Interest':>9}")
            for idx, r in enumerate(top_portal):
                interest = r.interest.get(user_team_name, 0)
                print(
                    f"{idx:<4} {r.name:<18} {r.pos:<6} {r.stars}★{'':<4} {r.rating:>4} "
                    f"${r.nil_demand:>8}K {interest:>7}%"
                )

        elif choice == "2":
            top_hs = hs_class[:15]
            print(f"\n{'ID':<4} {'Name':<18} {'Pos':<6} {'Stars':<6} {'OVR':>4} {'POT':>4} {'NIL':>7} {'Interest':>9}")
            for idx, r in enumerate(top_hs):
                interest = r.interest.get(user_team_name, 0)
                print(
                    f"{idx:<4} {r.name:<18} {r.pos:<6} {r.stars}★{'':<4} {r.rating:>4} "
                    f"{r.potential:>4} ${r.nil_demand:>5}K {interest:>7}%"
                )

        elif choice == "3":
            board = input("Pitch from (P)ortal or (H)igh School? ").strip().upper()
            candidates = (
                sorted(portal_pool, key=lambda r: r.rating, reverse=True)[:15]
                if board == "P"
                else hs_class[:15]
            )
            if not candidates:
                print("That board is currently empty.")
                continue
            try:
                rec_id = int(input(f"Enter Recruit ID (0-{len(candidates)-1}): "))
                target = candidates[rec_id]
                pts = int(input("Recruiting points to spend (e.g., 100-300): "))
                nil = int(input(f"NIL offer in $K (Demand: ${target.nil_demand}K): "))
                print(pitch_recruit(user_prog, target, pts, nil))
            except (ValueError, IndexError):
                print("Invalid input. Please enter valid numbers.")

        elif choice == "4":
            print(f"\nReturning Batters ({len(user_team.lineup)}/9):")
            for b in user_team.lineup:
                print(f"  {b.pos:<4} {b.name:<18} (CON {b.contact} / PWR {b.power} / EYE {b.eye})")
            print(f"\nReturning Pitchers ({len(user_team.pitchers)}/6):")
            for p in user_team.pitchers:
                print(f"  {p.role:<6} {p.name:<18} (STF {p.stuff} / CTL {p.control})")

        elif choice == "5":
            signings = resolve_signing_day(
                teams_db, programs, combined_pool, player_years, batter_cls, pitcher_cls
            )
            user_signings = [s for s in signings if f"-> {user_team_name}" in s]
            print("\n=== NATIONAL SIGNING DAY RESULTS ===")
            for s in user_signings or ["  No recruits signed (walk-ons added to fill empty spots)."]:
                print(f"  {s}")
            break
        else:
            print("Invalid option. Choose 1-5.")
