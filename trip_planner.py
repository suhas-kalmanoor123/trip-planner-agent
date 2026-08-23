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
import math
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


def haversine_km(loc1: dict, loc2: dict) -> float:
    """Real straight-line distance in km between two {lat, lng} points."""
    lat1, lon1 = loc1["lat"], loc1["lng"]
    lat2, lon2 = loc2["lat"], loc2["lng"]
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


# Rough India auto/cab fare-per-km by budget tier, in rupees.
RATE_PER_KM = {"low": 8, "medium": 13, "high": 22}


def estimate_realistic_transport(prev_location: dict, curr_location: dict, budget: str) -> dict:
    """
    Estimates transport mode + cost from the REAL distance between two
    stops (using their lat/lng), instead of transport.py's fixed numbers
    that don't vary by how far apart stops actually are.
    """
    distance_km = haversine_km(prev_location, curr_location)
    rate = RATE_PER_KM.get(budget.lower(), 13)

    if distance_km < 1.0:
        mode = "walk"
        cost = 0.0
    elif distance_km < 5.0:
        mode = "auto" if budget.lower() != "high" else "cab"
        cost = round(distance_km * rate)
    else:
        mode = "cab"
        cost = round(distance_km * rate * 1.15)  # cabs cost a bit more per km than autos

    return {"transport_mode": mode, "cost_estimate": float(cost)}


# Rough sense of what time of day each category fits best, used to order
# a day's stops sensibly (sightseeing in the morning, nightlife last —
# not a nightclub at noon).
CATEGORY_TIME_PRIORITY = {
    "religious": 0, "history": 0, "art": 0, "nature": 0,
    "shopping": 1, "general": 1, "sightseeing": 1,
    "food": 2,
    "nightlife": 3,
}


def generate_time_slots(count: int) -> list:
    """Spreads `count` stops evenly across a 9 AM – 9 PM window."""
    if count <= 1:
        return ["9:00 AM"]
    start_hour, end_hour = 9, 21
    slots = []
    for i in range(count):
        hour_float = start_hour + (end_hour - start_hour) * i / (count - 1)
        hour = int(hour_float)
        minute = int(round((hour_float - hour) * 60))
        period = "AM" if hour < 12 else "PM"
        display_hour = hour if 1 <= hour <= 12 else (hour - 12 if hour > 12 else 12)
        slots.append(f"{display_hour}:{minute:02d} {period}")
    return slots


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

        # Distribute a target of ~4 stops across all the day's interests.
        # Using remainder distribution (not floor division alone) so we
        # don't silently lose stops — e.g. 3 interests now gives 2+1+1=4,
        # not 1+1+1=3 like before.
        target_stops_per_day = 4
        n = len(active_interests)
        if n >= target_stops_per_day:
            # More interests than our target — give everyone at least 1
            # rather than dropping any interest entirely.
            counts = [1] * n
        else:
            base = target_stops_per_day // n
            remainder = target_stops_per_day % n
            counts = [base + (1 if i < remainder else 0) for i in range(n)]

        day_places = []  # list of (interest, place) tuples
        for interest, stop_count in zip(active_interests, counts):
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
            offset = (day_index * stop_count) % len(full_list)
            for i in range(stop_count):
                day_places.append((interest, full_list[(offset + i) % len(full_list)]))

        # Order stops so the day makes chronological sense — sightseeing/
        # history/religious/art/nature/shopping first, food midday, and
        # nightlife last (not a nightclub at noon).
        day_places.sort(key=lambda entry: CATEGORY_TIME_PRIORITY.get(normalize_interest(entry[0]), 1))

        time_slots = generate_time_slots(len(day_places))

        stops = []
        previous_stop = None
        for stop_index, (interest, place) in enumerate(day_places):
            if previous_stop is None:
                # First stop of the day — nothing to travel "from" yet.
                transport_info = {"transport_mode": "start of day", "cost_estimate": 0.0}
            else:
                # Real distance-based estimate using actual lat/lng, instead
                # of transport.py's fixed numbers that don't vary with
                # how far apart stops actually are.
                transport_info = estimate_realistic_transport(
                    previous_stop["location"], place["location"], budget
                )

            # search_places only returns name/location/category/rating —
            # time, activity, and why are scheduling/reasoning concerns,
            # so the orchestrator (this function) fills them in.
            category = place.get("category", "sightseeing")
            stop = {
                "name": place["name"],
                "time": time_slots[stop_index],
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