# models.py — shared data structures, everyone imports from this file

Stop = {
    "name": str,
    "time": str,
    "activity": str,
    "why": str,
    "transport_mode": str,
    "cost_estimate": float,
    "location": dict
}

Day = {
    "day_number": int,
    "stops": list
}

TripPlan = {
    "destination": str,
    "days": list
}