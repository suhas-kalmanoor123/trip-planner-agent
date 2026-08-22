from memory.memory import (
    save_preference,
    get_context,
    log_day_plan
)

user_id = "hackathon_user"

print("Saving preferences...")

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

print("\nRetrieving memory...")

context = get_context(user_id)

print(context)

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
        }
    ]
}

print("\nSaving AI generated day...")

log_day_plan(
    user_id,
    1,
    day
)

print("Day saved!")

print("\nRetrieving memory again...")

context = get_context(user_id)

print(context)

print("\nMEMORY DEMO COMPLETE!")