# tests/test_simulator.py
from simulator import monte_carlo


def test_monte_carlo_runs():
    res = monte_carlo(['As', 'Ah'], [], num_players=2,
                      iterations=1000, seed=42)
    assert 'win' in res and 'tie' in res and 'lose' in res
    total = res['win'] + res['tie'] + res['lose']
    assert abs(total - 100.0) < 0.01
