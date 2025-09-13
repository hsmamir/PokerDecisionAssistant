# strategy.py
def pot_odds_percent(to_call, pot):
    if to_call <= 0:
        return 0.0
    return (to_call / (pot + to_call)) * 100.0


def estimated_equity_from_results(results):
    # results: dict from monte_carlo with win and tie percents
    # treat tie as partial equity: for simplicity, assume tie fraction is shared equally with n_winners,
    # but since simulator already treated tie as fractional win we can treat equity = (win% + tie%)
    return results['win'] + results['tie']


def expected_value(equity_percent, pot, to_call):
    # equity_percent is percent (0..100)
    e = equity_percent / 100.0
    # EV of calling: e*(pot + to_call) - (1-e)*to_call
    return e * (pot + to_call) - (1 - e) * to_call


def recommend_action(results, pot, to_call, stack, num_players):
    equity = estimated_equity_from_results(results)
    po = pot_odds_percent(to_call, pot)
    ev = expected_value(equity, pot, to_call)
    # simple rules:
    if to_call == 0:
        # no cost to see next card -> check or bet for value if strong
        if equity > 70:
            return {"action": "raise", "amount": min(pot * 0.75, stack), "reason": f"Strong equity {equity:.1f}% on free action"}
        if equity > 45:
            return {"action": "check", "amount": 0, "reason": f"Playable equity {equity:.1f}% — check/call later"}
        return {"action": "check", "amount": 0, "reason": f"Weak equity {equity:.1f}% — check"}
    else:
        # compare equity vs pot odds
        if equity > po and ev > 0:
            # profitable to call; raise if strong
            if equity > 70:
                return {"action": "raise", "amount": min((pot + to_call) * 2, stack), "reason": f"Equity {equity:.1f}% >> pot-odds {po:.1f}%, EV {ev:.2f}"}
            return {"action": "call", "amount": to_call, "reason": f"Equity {equity:.1f}% exceeds pot-odds {po:.1f}%, EV {ev:.2f}"}
        else:
            return {"action": "fold", "amount": 0, "reason": f"Equity {equity:.1f}% below pot-odds {po:.1f}%, EV {ev:.2f}"}
