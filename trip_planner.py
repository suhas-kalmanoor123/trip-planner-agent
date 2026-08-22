"""
trip_planner.py — Core planning function for the Trip Planner hackathon project.

This is YOUR piece: plan_trip().

The following functions are stubbed with realistic dummy data so you can run
this end-to-end right now. Swap them out for the real teammate implementations
as they land — the function signatures and return shapes are designed to match
what's described in the spec, so the swap should be a drop-in replacement.

    - search_places()               -> teammate's function
    - save_preference()             -> teammate's function
    - get_context()                 -> teammate's function
    - estimate_transport_and_cost() -> teammate's function

Matches the shapes in models.py:

    Stop = {name, time, activity, why, transport_mode, cost_estimate, location}
    Day  = {day_number, stops}
    TripPlan = {destination, days}
"""

import os
import json
import random
from groq import Groq

# ---------------------------------------------------------------------------
# SETUP — put your Groq API key here (or set it as an env var, preferred)
# ---------------------------------------------------------------------------
# Easiest for a hackathon, in PowerShell, before running python:
#     $env:GROQ_API_KEY="your-groq-key-here"
# Or uncomment the line below and paste your key directly (don't commit it!):
# os.environ["GROQ_API_KEY"] = "your-groq-key-here"

client = Groq()  # reads GROQ_API_KEY from the environment automatically

MODEL = "openai/gpt-oss-120b"  # free-tier Groq model — swap for another Groq model if you like


# ---------------------------------------------------------------------------
# 1. LLM CALL — break the trip into day-by-day themes
# ---------------------------------------------------------------------------

def get_day_themes(destination: str, num_days: int, budget: str, interests: list) -> list:
    """
    Calls Claude to generate a short theme for each day of the trip
    (e.g. "Day 1: Old Town & History", "Day 2: Food & Markets").

    Returns a list of strings, length == num_days.
    """
    prompt = f"""You are planning a {num_days}-day trip to {destination}.
Traveler budget level: {budget}
Traveler interests: {", ".join(interests) if interests else "general sightseeing"}

Come up with a short, catchy theme for each day (e.g. "Old Town & History",
"Food Markets & Local Life"). Make the themes varied and logically sequenced
(e.g. don't repeat similar themes back to back).

Respond ONLY with a JSON array of {num_days} strings, nothing else. Example:
["Old Town & History", "Food Markets & Local Life"]
"""

    response = client.chat.completions.create(
        model=MODEL,
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}],
    )

    raw_text = response.choices[0].message.content.strip()

    # Be defensive: strip markdown fences if the model adds them anyway
    cleaned = raw_text.replace("```json", "").replace("```", "").strip()

    try:
        themes = json.loads(cleaned)
        if not isinstance(themes, list) or len(themes) != num_days:
            raise ValueError("Unexpected shape or length from LLM")
        return themes
    except (json.JSONDecodeError, ValueError) as e:
        # Fallback so the pipeline never crashes on a bad LLM response
        print(f"[get_day_themes] Falling back to generic themes due to: {e}")
        return [f"Day {i + 1} Exploration" for i in range(num_days)]


# ---------------------------------------------------------------------------
# 2. DUMMY: teammate's place-search function
# ---------------------------------------------------------------------------

def search_places(destination: str, interest: str, day_theme: str) -> list:
    """
    FAKE VERSION — teammate will replace this with a real search
    (e.g. Google Places / Yelp / a vector DB of curated spots).

    Returns a list of dicts shaped like partial Stop info (no cost/transport yet
    — that gets filled in later by estimate_transport_and_cost).
    """
    sample_activities = [
        ("Local Market Walk", "explore stalls and try street food"),
        ("Historic Landmark Visit", "see a well-known cultural site"),
        ("Scenic Viewpoint", "take in panoramic views of the city"),
        ("Museum Stop", "learn about local history and art"),
        ("Neighborhood Cafe", "relax with a coffee and people-watch"),
        ("Guided Walking Tour", "hear stories about the area from a local guide"),
    ]

    num_stops = random.randint(2, 3)
    chosen = random.sample(sample_activities, num_stops)

    places = []
    for i, (name, why) in enumerate(chosen):
        places.append({
            "name": f"{name} ({destination})",
            "time": f"{9 + i * 3}:00",
            "activity": name,
            "why": f"Matches your interest in {interest} — {why}, fitting the '{day_theme}' theme",
            "location": {
                "lat": round(random.uniform(-90, 90), 4),
                "lng": round(random.uniform(-180, 180), 4),
                "address": f"{random.randint(1, 200)} Sample St, {destination}",
            },
        })
    return places


# ---------------------------------------------------------------------------
# 3. DUMMY: teammate's memory functions
# ---------------------------------------------------------------------------

def get_context(destination: str) -> dict:
    """
    FAKE VERSION — teammate will replace this with a real memory/preference
    lookup (e.g. from a vector store or user profile DB).
    """
    return {
        "past_trips": [],
        "known_preferences": {
            "likes_walking": True,
            "avoids": [],
        },
        "notes": f"No prior history found for {destination} (dummy context).",
    }


def save_preference(preference: dict) -> bool:
    """
    FAKE VERSION — teammate will replace this with a real write to
    whatever memory store the team is using.
    """
    print(f"[save_preference] (fake) Would save: {preference}")
    return True


# ---------------------------------------------------------------------------
# 4. DUMMY: teammate's transport/cost estimator
# ---------------------------------------------------------------------------

def estimate_transport_and_cost(from_stop: dict, to_stop: dict, budget_tier: str) -> dict:
    """
    FAKE VERSION — teammate will replace this with a real routing/pricing API
    (e.g. Google Directions + a pricing model).

    Returns {"transport_mode": str, "cost_estimate": float}
    """
    budget_multiplier = {"low": 1.0, "medium": 1.5, "high": 2.5}.get(budget_tier.lower(), 1.5)

    if from_stop is None:
        # First stop of the day — no transport needed from a previous stop
        return {
            "transport_mode": "start of day",
            "cost_estimate": round(random.uniform(5, 20) * budget_multiplier, 2),
        }

    mode = random.choice(["walk", "taxi", "public_transit", "rideshare"])
    base_cost = {"walk": 0.0, "public_transit": 2.5, "taxi": 12.0, "rideshare": 10.0}[mode]
    cost = round(base_cost * budget_multiplier + random.uniform(0, 3), 2)

    return {"transport_mode": mode, "cost_estimate": cost}


# ---------------------------------------------------------------------------
# MAIN ENTRY POINT — this is the function you're responsible for
# ---------------------------------------------------------------------------

def plan_trip(destination: str, num_days: int, budget: str, interests: list) -> dict:
    """
    Main entry point for trip planning.

    Returns a TripPlan dict matching models.py:
        TripPlan = {"destination": str, "days": [Day, ...]}
        Day = {"day_number": int, "stops": [Stop, ...]}
        Stop = {"name", "time", "activity", "why", "transport_mode",
                 "cost_estimate", "location"}
    """
    # Pull any known context/preferences for this destination (memory)
    context = get_context(destination)

    # Ask the LLM for a theme per day
    day_themes = get_day_themes(destination, num_days, budget, interests)

    days = []
    for day_index in range(num_days):
        day_theme = day_themes[day_index]

        # Rotate through interests so each day leans on a different one
        interest = interests[day_index % len(interests)] if interests else "sightseeing"

        # Cap it so a day doesn't end up with 15 stops
        raw_places = search_places(destination, interest, day_theme)[:4]

        stops = []
        previous_stop = None
        for stop_index, place in enumerate(raw_places):
            transport_info = estimate_transport_and_cost(previous_stop, place, budget)

            # search_places only returns name/location/category/rating —
            # time, activity, and why are scheduling/reasoning concerns,
            # so the orchestrator (this function) fills them in.
            category = place.get("category", "sightseeing")
            stop = {
                "name": place["name"],
                "time": f"{9 + stop_index * 3}:00",
                "activity": category,
                "why": f"Matches your interest in {interest} — a {category} recommended for the '{day_theme}' theme",
                "transport_mode": transport_info["transport_mode"],
                "cost_estimate": transport_info["cost_estimate"],
                "location": place["location"],
            }
            stops.append(stop)
            previous_stop = place

        days.append({
            "day_number": day_index + 1,
            "stops": stops,
        })

        # Save something to memory for next time (fake for now)
        save_preference({
            "destination": destination,
            "day_theme": day_theme,
            "interest_used": interest,
        })

    trip_plan = {
        "destination": destination,
        "days": days,
    }

    return trip_plan


# ---------------------------------------------------------------------------
# QUICK TEST — run this file directly to see a full plan printed out
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    plan = plan_trip(
        destination="Lisbon",
        num_days=3,
        budget="medium",
        interests=["food", "history", "nightlife"],
    )
    print(json.dumps(plan, indent=2))