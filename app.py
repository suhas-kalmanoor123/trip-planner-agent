"""
app.py — Flask web layer for the Trip Planner agent.

This file does NOT reimplement any planning logic. It just:
  1. Serves the web UI (index.html)
  2. Exposes a POST /api/plan endpoint that calls YOUR team's plan_trip()
  3. Returns the TripPlan JSON so the frontend can render it

HOW TO WIRE THIS TO YOUR TEAM'S CODE:
  - Put this file, the /templates folder, and the /static folder in the
    SAME directory as trip_planner.py (and your teammates' merged modules).
  - The import below assumes your orchestrator function is called
    plan_trip and lives in trip_planner.py, matching what's already built.
  - If Person 3's memory layer needs an init step (e.g. creating the SQLite
    file/tables), import and call it once at startup — see the commented
    example near the bottom.
"""

from flask import Flask, render_template, request, jsonify
import traceback

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Import your team's real planning pipeline
# ---------------------------------------------------------------------------
from trip_planner import plan_trip

# If Person 3's memory module exposes an init/setup function for the SQLite
# database, import and call it here. Uncomment and adjust the name to match
# whatever they called it:
#
# from memory import init_db
# init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/plan", methods=["POST"])
def api_plan():
    data = request.get_json(silent=True) or {}

    destination = (data.get("destination") or "").strip()
    interests_raw = data.get("interests") or []

    # Basic input validation — keep error messages plain and actionable
    if not destination:
        return jsonify({"error": "Please enter a destination."}), 400

    try:
        num_days = int(data.get("num_days", 3))
    except (TypeError, ValueError):
        return jsonify({"error": "Number of days must be a whole number."}), 400

    if num_days < 1 or num_days > 14:
        return jsonify({"error": "Number of days must be between 1 and 14."}), 400

    try:
        budget_amount = float(data.get("budget_amount"))
    except (TypeError, ValueError):
        return jsonify({"error": "Budget must be a number."}), 400

    if budget_amount <= 0:
        return jsonify({"error": "Budget must be greater than zero."}), 400

    # transport.py internally expects a "low"/"medium"/"high" tier, not a raw
    # rupee amount — convert here so the rest of the pipeline stays unchanged.
    # Thresholds are a rough guess for a multi-day India trip; adjust freely.
    if budget_amount < 8000:
        budget_tier = "low"
    elif budget_amount < 25000:
        budget_tier = "medium"
    else:
        budget_tier = "high"

    interests = [i.strip() for i in interests_raw if i.strip()]

    try:
        trip_plan = plan_trip(destination, num_days, budget_tier, interests)
        return jsonify(trip_plan)
    except Exception as e:
        # Print the full traceback to your terminal for debugging,
        # but keep the JSON error message short for the UI.
        traceback.print_exc()
        return jsonify({"error": f"The planner hit an error: {e}"}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)