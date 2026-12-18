def simulate_regional(
    seeds: list[str], sim_matchup_fn
) -> tuple[str, list[str]]:
    """Simulates a 4-team double-elimination NCAA Regional.
    seeds: [1-seed, 2-seed, 3-seed, 4-seed]
    sim_matchup_fn: function(team_a, team_b) -> winner_name
    """
    losses = {team: 0 for team in seeds}
    log = []

    def play(t1: str, t2: str, label: str) -> tuple[str, str]:
        winner = sim_matchup_fn(t1, t2)
        loser = t2 if winner == t1 else t1
        losses[loser] += 1
        log.append(
            f"{label}: {winner} def. {loser} ({loser} now has {losses[loser]}L)"
        )
        return winner, loser

    # Day 1: Opening round
    w1, l1 = play(seeds[0], seeds[3], "Game 1 (1 vs 4)")
    w2, l2 = play(seeds[1], seeds[2], "Game 2 (2 vs 3)")

    # Day 2: Elimination game & Winners' bracket final
    elim1_w, _ = play(l1, l2, "Game 3 (Elimination)")
    wb_w, wb_l = play(w1, w2, "Game 4 (Winners' Final)")

    # Day 3: Losers' bracket final & Championship
    lb_w, _ = play(wb_l, elim1_w, "Game 5 (Losers' Final)")
    champ_w, champ_l = play(wb_w, lb_w, "Game 6 (Regional Final)")

    # Game 7 ("If Necessary") if the unbeaten team loses Game 6
    if losses[champ_l] == 1:
        champ_w, _ = play(champ_w, champ_l, "Game 7 (Winner-Take-All)")

    return champ_w, log
