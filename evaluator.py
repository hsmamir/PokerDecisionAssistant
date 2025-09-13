# evaluator.py
from itertools import combinations
from collections import Counter

RANKS = "23456789TJQKA"
RANK_TO_VALUE = {r: i+2 for i, r in enumerate(RANKS)}  # '2'->2 ... 'A'->14


def parse_card(card: str):
    """card like 'As' or 'Td' -> ('A','s')"""
    if len(card) != 2:
        raise ValueError(f"Invalid card: {card}")
    rank, suit = card[0], card[1]
    if rank not in RANK_TO_VALUE or suit not in "shdc":
        raise ValueError(f"Invalid card: {card}")
    return rank, suit


def _is_straight(ranks):
    # ranks: list of unique numeric ranks sorted descending
    if not ranks:
        return (False, None)
    # handle wheel A-2-3-4-5 by mapping Ace (14) to 1
    rset = sorted(set(ranks), reverse=True)
    # add low-ace for wheel detection
    if 14 in rset:
        r_low = [1] + rset
    else:
        r_low = rset
    # check sequences
    best_high = None
    seq_len = 1
    # create sorted unique ascending for ease
    asc = sorted(set(ranks))
    # try all possible 5-length runs descending
    for i in range(len(asc)-4):
        window = asc[i:i+5]
        if window[4] - window[0] == 4 and len(window) == 5:
            best_high = window[4]
    # check wheel explicitly (A,2,3,4,5)
    if set([14, 2, 3, 4, 5]).issubset(set(ranks)):
        best_high = 5
    if best_high:
        return True, best_high
    return False, None


def rank_5cards(cards):
    """
    cards: list of 5 card strings like ['As','Kd',...]
    returns tuple (hand_rank, tiebreaker_list) higher is better.
    hand_rank mapping:
      8: Straight Flush
      7: Four of a Kind
      6: Full House
      5: Flush
      4: Straight
      3: Three of a Kind
      2: Two Pair
      1: One Pair
      0: High Card
    """
    if len(cards) != 5:
        raise ValueError("rank_5cards expects 5 cards")
    parsed = [parse_card(c) for c in cards]
    ranks = [RANK_TO_VALUE[r] for r, s in parsed]
    suits = [s for r, s in parsed]
    rank_counts = Counter(ranks)
    counts_sorted = sorted(rank_counts.items(), key=lambda x: (-x[1], -x[0]))
    # check flush
    flush = len(set(suits)) == 1
    # check straight
    is_straight, high_straight = _is_straight(ranks)
    # straight flush
    if flush and is_straight:
        return (8, [high_straight])
    # four of a kind
    if counts_sorted[0][1] == 4:
        four_rank = counts_sorted[0][0]
        kicker = max([r for r in ranks if r != four_rank])
        return (7, [four_rank, kicker])
    # full house
    if counts_sorted[0][1] == 3 and counts_sorted[1][1] == 2:
        return (6, [counts_sorted[0][0], counts_sorted[1][0]])
    # flush
    if flush:
        return (5, sorted(ranks, reverse=True))
    # straight
    if is_straight:
        return (4, [high_straight])
    # three of a kind
    if counts_sorted[0][1] == 3:
        trips = counts_sorted[0][0]
        kickers = sorted([r for r in ranks if r != trips], reverse=True)
        return (3, [trips] + kickers)
    # two pair
    if counts_sorted[0][1] == 2 and counts_sorted[1][1] == 2:
        high_pair = counts_sorted[0][0]
        low_pair = counts_sorted[1][0]
        kicker = max([r for r in ranks if r not in (high_pair, low_pair)])
        return (2, [high_pair, low_pair, kicker])
    # one pair
    if counts_sorted[0][1] == 2:
        pair = counts_sorted[0][0]
        kickers = sorted([r for r in ranks if r != pair], reverse=True)
        return (1, [pair] + kickers)
    # high card
    return (0, sorted(ranks, reverse=True))


def best_hand_from_seven(cards7):
    """
    cards7: list of 7 card strings
    returns best tuple from all 5-card combos
    """
    if len(cards7) != 7:
        raise ValueError("Expect 7 cards")
    best = None
    for combo in combinations(cards7, 5):
        r = rank_5cards(list(combo))
        if best is None or r > best:
            best = r
    return best


def compare_hands(handA_tuple, handB_tuple):
    """compare tuples returned by best_hand_from_seven/rank_5cards
       return 1 if A>B, -1 if A<B, 0 if tie"""
    if handA_tuple > handB_tuple:
        return 1
    if handA_tuple < handB_tuple:
        return -1
    return 0
