# simulator.py
import random
from evaluator import best_hand_from_seven, parse_card
from itertools import combinations

FULL_DECK = [r + s for r in "23456789TJQKA" for s in "shdc"]


def _validate_no_duplicates(known_cards):
    if len(known_cards) != len(set(known_cards)):
        raise ValueError("Duplicate cards in input")


def simulate_once(hole, board, num_players, deck):
    """
    hole: ['As','Kd']
    board: list of 0-5 cards
    num_players: total players (including hero)
    deck: list of remaining cards (shuffled)
    returns: 1 if hero wins, 0.5 for tie (shared among winners), 0 for loss
    """
    # draw opponents' hole cards
    idx = 0
    opponents = []
    for _ in range(num_players - 1):
        opponents.append([deck[idx], deck[idx+1]])
        idx += 2
    # draw remaining board cards to reach 5
    needed = 5 - len(board)
    drawn_board = board + deck[idx: idx + needed]
    idx += needed
    # evaluate hero
    hero_best = best_hand_from_seven(hole + drawn_board)
    opp_bests = [best_hand_from_seven(o + drawn_board) for o in opponents]
    # compare
    better = 0
    ties = 0
    for b in opp_bests:
        cmp = 0
        if hero_best > b:
            cmp = 1
        elif hero_best < b:
            cmp = -1
        else:
            cmp = 0
        if cmp == -1:
            better += 1
        elif cmp == 0:
            ties += 1
    if better == 0 and ties == 0:
        # hero strictly best
        return 1.0
    if better == 0 and ties > 0:
        # tie between hero and ties opponents => split among (1 + ties)
        return 1.0 / (1 + ties)
    # someone beat hero
    return 0.0


def monte_carlo(hole, board, num_players=2, iterations=20000, seed=None):
    """
    returns dict: {win, tie, lose} percentages (summing to ~100)
    tie is probability of splitting (we'll return as percent where tie contribution is total tie fraction *100)
    We'll compute win_frac (full-win fraction), tie_frac (tie fraction), lose_frac = 1 - win_frac - tie_frac
    """
    if seed is not None:
        random.seed(seed)
    known = list(hole) + list(board)
    _validate_no_duplicates(known)
    deck = [c for c in FULL_DECK if c not in known]
    wins = 0.0
    ties = 0.0
    for i in range(iterations):
        random.shuffle(deck)
        res = simulate_once(hole, board, num_players, deck)
        # res is 1.0 for full win, 0.0 for loss, fractional for tie
        if res == 1.0:
            wins += 1
        elif res == 0.0:
            pass
        else:
            ties += res  # ties are fraction of pot hero gets; sum of fractions across sims
    total = iterations
    # interpreting: wins is count of full wins; ties holds sum of fractional wins; convert to percentages
    win_pct = 100.0 * (wins / total)
    tie_pct = 100.0 * (ties / total)
    lose_pct = 100.0 - win_pct - tie_pct
    return {"win": win_pct, "tie": tie_pct, "lose": lose_pct}
