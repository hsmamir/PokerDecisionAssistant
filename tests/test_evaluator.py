# tests/test_evaluator.py
from evaluator import rank_5cards, best_hand_from_seven


def test_rank_high_card():
    t = rank_5cards(['As', 'Kd', '7h', '4c', '2d'])
    assert t[0] == 0  # high card


def test_pair():
    t = rank_5cards(['As', 'Ad', '7h', '4c', '2d'])
    assert t[0] == 1


def test_two_pair():
    t = rank_5cards(['As', 'Ad', '7h', '7c', '2d'])
    assert t[0] == 2


def test_straight():
    t = rank_5cards(['5s', '4d', '3h', '2c', 'As'])
    assert t[0] == 4 and t[1][0] == 5


def test_full_from_seven():
    best = best_hand_from_seven(['As', 'Ad', 'Ah', '7c', '7d', '2s', '3h'])
    assert best[0] == 6  # full house
