from memory.memory import (
    save_preference,
    get_context,
    log_day_plan
)


# ==========================================
# USER
# ==========================================

user_id = "hackathon_user"


# ==========================================
# STEP 1: USER TELLS THE AGENT PREFERENCES
# ==========================================

print("\nSaving user preferences...")

save_preference(
    user_id,
    "food",
    "vegetarian"
)

save_preference(
    user_id,
    "interest",
    "photography"
)

save_preference(
    user_id,
    "travel_style",
    "relaxed"
)

print("Preferences saved!")


# ==========================================
# STEP 2: AGENT RETRIEVES MEMORY
# ==========================================

print("\nRetrieving user memory...")

context = get_context(user_id)

print("\nThe AI agent knows:")

print(context)


# ==========================================
# STEP 3: SIMULATE AI GENERATING A DAY
# ==========================================

print("\nAI generated a new Day...")


day = {

    "day_number": 1,

    "stops": [

        {
            "name": "Baga Beach",

            "time": "10:00 AM",

            "activity": "Beach exploration",

            "why": "User likes beaches and photography",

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
                "latitude": 15.555,
                "longitude": 73.752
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
                "latitude": 15.560,
                "longitude": 73.750
            }
        }

    ]
}


# ==========================================
# STEP 4: SAVE AI GENERATED DAY
# ==========================================

print("\nSaving generated day to memory...")

log_day_plan(
    user_id,
    1,
    day
)

print("Day saved!")


# ==========================================
# STEP 5: RETRIEVE EVERYTHING AGAIN
# ==========================================

print("\nRetrieving memory again...")

new_context = get_context(user_id)


print("\n==========================================")
print("FINAL MEMORY")
print("==========================================")

print(new_context)

print("\n==========================================")
print("MEMORY AGENT DEMO COMPLETE")
print("==========================================")