# app.py
from flask import Flask, request, jsonify, render_template
from simulator import monte_carlo, FULL_DECK
from strategy import recommend_action, estimated_equity_from_results
import os

app = Flask(__name__)


def validate_card_list(lst):
    if not isinstance(lst, list):
        raise ValueError("Expected list of cards")
    for c in lst:
        if not isinstance(c, str) or len(c) != 2:
            raise ValueError(f"Invalid card: {c}")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/simulate", methods=["POST"])
def api_simulate():
    data = request.get_json()
    try:
        hole = data.get("hole")
        board = data.get("board", [])
        num_players = int(data.get("num_players", 2))
        pot = float(data.get("pot", 0.0))
        to_call = float(data.get("to_call", 0.0))
        stack = float(data.get("stack", 0.0))
        iterations = int(data.get("iterations", 20000))
        seed = data.get("seed", None)
        if seed is not None:
            seed = int(seed)
        # validation
        validate_card_list(hole)
        validate_card_list(board)
        if len(hole) != 2:
            return jsonify({"error": "hole must be exactly 2 cards"}), 400
        if len(board) > 5:
            return jsonify({"error": "board cannot exceed 5 cards"}), 400
        # check duplicates
        known = set(hole + board)
        if len(known) != len(hole) + len(board):
            return jsonify({"error": "duplicate cards in hole/board"}), 400
        # run simulation
        results = monte_carlo(
            hole, board, num_players=num_players, iterations=iterations, seed=seed)
        equity = estimated_equity_from_results(results)
        recommendation = recommend_action(
            results, pot, to_call, stack, num_players)
        resp = {
            "results": results,
            "equity_percent": equity,
            "recommendation": recommendation
        }
        return jsonify(resp)
    except Exception as e:
        return jsonify({"error": str(e)}), 400


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=True)
