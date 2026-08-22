from memory import (
    save_preference,
    get_context,
    log_day_plan
)


# ==========================================
# USER
# ==========================================

user_id = "user123"


# ==========================================
# SAVE USER PREFERENCES
# ==========================================

save_preference(
    user_id,
    "food",
    "vegetarian"
)

save_preference(
    user_id,
    "travel_style",
    "relaxed"
)

save_preference(
    user_id,
    "interest",
    "photography"
)


# ==========================================
# CREATE A DAY
# This follows your team's models.py
# ==========================================

day1 = {

    "day_number": 1,

    "stops": [

        {
            "name": "Baga Beach",

            "time": "10:00 AM",

            "activity": "Beach exploration",

            "why": "Popular beach and good for photography",

            "transport_mode": "Taxi",

            "cost_estimate": 500.0,

            "location": {
                "latitude": 15.5557,
                "longitude": 73.7517
            }
        },

        {
            "name": "Local Restaurant",

            "time": "1:00 PM",

            "activity": "Vegetarian lunch",

            "why": "User prefers vegetarian food",

            "transport_mode": "Walk",

            "cost_estimate": 400.0,

            "location": {
                "latitude": 15.5550,
                "longitude": 73.7520
            }
        },

        {
            "name": "Sunset Point",

            "time": "6:00 PM",

            "activity": "Sunset photography",

            "why": "User likes photography",

            "transport_mode": "Taxi",

            "cost_estimate": 600.0,

            "location": {
                "latitude": 15.5600,
                "longitude": 73.7500
            }
        }

    ]
}


# ==========================================
# SAVE DAY 1
# ==========================================

log_day_plan(
    user_id,
    1,
    day1
)


# ==========================================
# GET MEMORY
# ==========================================

memory = get_context(user_id)


# ==========================================
# PRINT MEMORY
# ==========================================

print("\n================================")

print("MEMORY TEST")

print("================================")

print("\nUSER PREFERENCES:")

print(memory["preferences"])


print("\nPREVIOUS DAY PLANS:")

for day in memory["previous_day_plans"]:

    print(day)


print("\n================================")

print("MEMORY TEST COMPLETED!")

print("================================")