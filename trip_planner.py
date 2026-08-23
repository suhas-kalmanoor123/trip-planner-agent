"""
trip_planner.py — Core planning function for the Trip Planner hackathon project.

This is YOUR piece: plan_trip().

All 4 teammate functions are now REAL imports, wired in after everyone's
PRs merged and passed contract_test.py:

    - search_places()                            -> places_tool.py (Person 2)
    - get_context/save_preference/log_day_plan()  -> memory.py (Person 3)
    - estimate_transport_and_cost()               -> transport.py (Person 4)

Matches the shapes in models.py:

    Stop = {name, time, activity, why, transport_mode, cost_estimate, location}
    Day  = {day_number, stops}
    TripPlan = {destination, days}
"""

import os
import json
from groq import Groq

from places_tool import search_places
from memory import get_context, save_preference, log_day_plan
from transport import estimate_transport_and_cost

# ---------------------------------------------------------------------------
# SETUP — put your Groq API key here (or set it as an env var, preferred)
# ---------------------------------------------------------------------------
# Easiest for a hackathon, in PowerShell, before running python:
#     $env:GROQ_API_KEY="your-groq-key-here"
# Or uncomment the line below and paste your key directly (don't commit it!):
# os.environ["GROQ_API_KEY"] = "your-groq-key-here"

client = Groq()  # reads GROQ_API_KEY from the environment automatically

MODEL = "openai/gpt-oss-120b"  # free-tier Groq model

# Memory is keyed by user_id in the real memory.py (SQLite-backed).
# No login system for the hackathon demo, so we use one fixed id for everyone.
DEFAULT_USER_ID = "hackathon_demo_user"

# search_places only recognizes a fixed set of category words. Users type all
# kinds of phrasing ("restaurants", "veg", "temples"), so we map common
# synonyms to the categories it actually understands before calling it.
INTEREST_SYNONYMS = {
    "restaurant": "food", "restaurants": "food", "veg": "food", "vegetarian": "food",
    "vegan": "food", "eating": "food", "cuisine": "food", "dining": "food", "foodie": "food",
    "monument": "history", "monuments": "history", "historic monuments": "history",
    "historical": "history", "heritage": "history", "culture": "history", "historic": "history",
    "temple": "religious", "temples": "religious", "church": "religious", "churches": "religious",
    "mosque": "religious", "spiritual": "religious", "religion": "religious",
    "park": "nature", "parks": "nature", "outdoors": "nature", "garden": "nature", "gardens": "nature",
    "hiking": "nature", "wildlife": "nature",
    "club": "nightlife", "clubs": "nightlife", "clubbing": "nightlife", "bar": "nightlife",
    "bars": "nightlife", "pubs": "nightlife", "party": "nightlife",
    "mall": "shopping", "malls": "shopping", "market": "shopping", "markets": "shopping",
    "bazaar": "shopping", "bazaars": "shopping",
    "museum": "art", "museums": "art", "gallery": "art", "galleries": "art",
    "beaches": "beach",
}


def normalize_interest(raw_interest: str) -> str:
    """
    Maps free-text interest words to the fixed category vocabulary
    search_places understands. Unrecognized words pass through unchanged —
    search_places itself falls back to a generic search if it still doesn't
    recognize the word.
    """
    key = raw_interest.strip().lower()
    return INTEREST_SYNONYMS.get(key, key)


# ---------------------------------------------------------------------------
# 1. LLM CALL — break the trip into day-by-day themes
# ---------------------------------------------------------------------------

def get_day_themes(destination: str, num_days: int, budget: str, interests: list) -> list:
    """
    Calls the LLM to generate a short theme for each day of the trip
    (e.g. "Old Town & History", "Food Markets & Local Life").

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
    cleaned = raw_text.replace("```json", "").replace("```", "").strip()

    try:
        themes = json.loads(cleaned)
        if not isinstance(themes, list) or len(themes) != num_days:
            raise ValueError("Unexpected shape or length from LLM")
        return themes
    except (json.JSONDecodeError, ValueError) as e:
        print(f"[get_day_themes] Falling back to generic themes due to: {e}")
        return [f"Day {i + 1} Exploration" for i in range(num_days)]


# ---------------------------------------------------------------------------
# MAIN ENTRY POINT
# ---------------------------------------------------------------------------

def plan_trip(destination: str, num_days: int, budget: str, interests: list, user_id: str = DEFAULT_USER_ID) -> dict:
    """
    Main entry point for trip planning.

    Returns a TripPlan dict matching models.py:
        TripPlan = {"destination": str, "days": [Day, ...]}
        Day = {"day_number": int, "stops": [Stop, ...]}
        Stop = {"name", "time", "activity", "why", "transport_mode",
                 "cost_estimate", "location"}
    """
    # Pull remembered preferences/past plans for this user (real SQLite memory now)
    context = get_context(user_id)

    # Save this trip's basic preferences so future runs remember them
    save_preference(user_id, "last_destination", destination)
    save_preference(user_id, "last_budget", budget)
    save_preference(user_id, "last_interests", interests)

    # Ask the LLM for a theme per day
    day_themes = get_day_themes(destination, num_days, budget, interests)

    # Cache search_places results per (destination, interest) so a repeated
    # interest across multiple days doesn't hit the real API again —
    # this matters a lot for longer trips where interests cycle (e.g. a
    # 7-day trip with only 2 interests calls search_places 7 times without
    # this, which can trip the free places API's rate limit).
    places_cache = {}

    days = []
    for day_index in range(num_days):
        day_theme = day_themes[day_index]

        active_interests = interests if interests else ["sightseeing"]

        # Spread ~4 stops across all the day's interests instead of giving
        # the whole day to a single interest (e.g. "food" for 2 interests
        # means 2 food stops + 2 history stops today, not 4 food stops).
        stops_per_interest = max(1, 4 // len(active_interests))

        day_places = []  # list of (interest, place) tuples
        for interest in active_interests:
            search_interest = normalize_interest(interest)
            cache_key = (destination, search_interest)

            if cache_key not in places_cache:
                # Real places search — fetch once per interest, reused across days
                places_cache[cache_key] = search_places(destination, search_interest, day_theme)

            full_list = places_cache[cache_key]
            if not full_list:
                continue

            # Rotate which slice of the cached list we use each day, so a
            # multi-day trip doesn't show the exact same top result every day
            offset = (day_index * stops_per_interest) % len(full_list)
            for i in range(stops_per_interest):
                day_places.append((interest, full_list[(offset + i) % len(full_list)]))

        day_places = day_places[:4]  # cap total stops per day

        stops = []
        previous_stop = None
        for stop_index, (interest, place) in enumerate(day_places):
            if previous_stop is None:
                # First stop of the day — nothing to travel "from" yet,
                # so skip calling transport.py (it expects a real previous
                # location and doesn't handle None).
                transport_info = {"transport_mode": "start of day", "cost_estimate": 0.0}
            else:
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

        day = {
            "day_number": day_index + 1,
            "stops": stops,
        }
        days.append(day)

        # Save this day's plan to real SQLite memory
        log_day_plan(user_id, day_index + 1, day)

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
