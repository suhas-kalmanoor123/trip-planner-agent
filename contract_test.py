"""
contract_test.py — run this against YOUR OWN function before opening a PR.

Purpose: catch shape mismatches (wrong keys, wrong types) NOW, before merging,
instead of discovering them when Person 1's plan_trip() tries to use your
function and crashes.

HOW TO USE:
Each person edits the "EDIT THIS PART" section below to import their own
function, then runs:
    python contract_test.py

If it prints "ALL CHECKS PASSED", your function's shape matches what
plan_trip() expects and it's safe to open your PR.
"""

# ============================================================
# EDIT THIS PART — uncomment the block for whichever function
# you're testing, and fix the import to match your actual file/module name.
# ============================================================

# --- Person 2: search_places ---
# from places_tool import search_places
# result = search_places("Lisbon", "food", "Historic Alfama Walk")
# CHECK_TARGET = ("search_places", result)

# --- Person 3: get_context, save_preference, AND log_day_plan (test all three) ---
from memory import get_context, save_preference, log_day_plan
save_preference("test_user", "food", "vegetarian")
context_result = get_context("test_user")
log_day_plan("test_user", 1, {"day_number": 1, "stops": []})
context_after_log = get_context("test_user")
CHECK_TARGET = [("get_context", context_after_log)]

# --- Person 4: estimate_transport_and_cost ---
# from transport import estimate_transport_and_cost
# fake_from = {"name": "Stop A", "location": {"lat": 0, "lng": 0}}
# fake_to = {"name": "Stop B", "location": {"lat": 1, "lng": 1}}
# result = estimate_transport_and_cost(fake_from, fake_to, "medium")
# CHECK_TARGET = ("estimate_transport_and_cost", result)

# --- Person 5: format_itinerary ---
# from output import format_itinerary
# fake_trip = {
#     "destination": "Lisbon",
#     "days": [{"day_number": 1, "stops": [{
#         "name": "Test Stop", "time": "9:00", "activity": "Test",
#         "why": "testing", "transport_mode": "walk", "cost_estimate": 5.0,
#         "location": {"lat": 0, "lng": 0},
#     }]}],
# }
# result = format_itinerary(fake_trip)
# CHECK_TARGET = ("format_itinerary", result)



# ============================================================
# DO NOT EDIT BELOW — this checks the shape automatically
# ============================================================

def check_search_places(result):
    assert isinstance(result, list), "search_places must return a list"
    assert len(result) > 0, "search_places returned an empty list — needs at least one place"
    # Only name + location are required from search_places itself.
    # time/activity/why are synthesized later by plan_trip, not by this function.
    required_keys = {"name", "location"}
    for i, place in enumerate(result):
        assert isinstance(place, dict), f"item {i} is not a dict"
        missing = required_keys - place.keys()
        assert not missing, f"item {i} is missing keys: {missing}"
        assert isinstance(place["location"], dict), f"item {i}'s location must be a dict"
        assert "lat" in place["location"] and "lng" in place["location"], \
            f"item {i}'s location must have lat and lng keys"


def check_get_context(result):
    assert isinstance(result, dict), "get_context must return a dict"
    required_keys = {"preferences", "previous_day_plans"}
    missing = required_keys - result.keys()
    assert not missing, f"missing keys: {missing}"
    assert isinstance(result["preferences"], dict), "preferences must be a dict"
    assert isinstance(result["previous_day_plans"], list), "previous_day_plans must be a list"


def check_save_preference(result):
    # No strict shape required — just must not crash and should return something truthy-ish
    pass


def check_estimate_transport_and_cost(result):
    assert isinstance(result, dict), "estimate_transport_and_cost must return a dict"
    required_keys = {"transport_mode", "cost_estimate"}
    missing = required_keys - result.keys()
    assert not missing, f"missing keys: {missing}"
    assert isinstance(result["transport_mode"], str), "transport_mode must be a string"
    assert isinstance(result["cost_estimate"], (int, float)), "cost_estimate must be a number"


def check_format_itinerary(result):
    assert isinstance(result, str), "format_itinerary must return a string"
    assert len(result) > 0, "format_itinerary returned an empty string"


CHECKS = {
    "search_places": check_search_places,
    "get_context": check_get_context,
    "save_preference": check_save_preference,
    "estimate_transport_and_cost": check_estimate_transport_and_cost,
    "format_itinerary": check_format_itinerary,
}


if __name__ == "__main__":
    if CHECK_TARGET is None:
        print("Nothing to test yet — uncomment your function's block at the top of this file.")
    else:
        # Support either one function (a single tuple) or several at once (a list of tuples)
        targets = CHECK_TARGET if isinstance(CHECK_TARGET, list) else [CHECK_TARGET]

        all_passed = True
        for name, result in targets:
            print(f"Testing {name}()...")
            print(f"Got back: {result!r}\n")
            try:
                CHECKS[name](result)
                print(f"PASSED: {name}\n")
            except AssertionError as e:
                all_passed = False
                print(f"SHAPE MISMATCH in {name}: {e}\n")

        if all_passed:
            print("ALL CHECKS PASSED — every function's shape matches what plan_trip() expects.")
        else:
            print("Fix the function(s) above before opening your PR.")