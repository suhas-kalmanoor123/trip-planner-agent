from math import radians, sin, cos, sqrt, atan2


def calculate_distance(lat1, lon1, lat2, lon2):
    """
    Calculate distance between two locations in kilometers.
    """

    R = 6371

    lat1 = radians(lat1)
    lon1 = radians(lon1)
    lat2 = radians(lat2)
    lon2 = radians(lon2)

    dlat = lat2 - lat1
    dlon = lon2 - lon1

    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2

    c = 2 * atan2(sqrt(a), sqrt(1 - a))

    return R * c


def estimate_transport_and_cost(from_stop, to_stop, budget_tier):
    """
    Decide transport mode and estimate cost.
    """

    lat1 = from_stop["location"]["lat"]
    lon1 = from_stop["location"]["lng"]

    lat2 = to_stop["location"]["lat"]
    lon2 = to_stop["location"]["lng"]

    distance = calculate_distance(lat1, lon1, lat2, lon2)

    budget_tier = budget_tier.lower()

    if distance <= 1:
        mode = "Walk"
        cost = 0

    elif budget_tier == "low":
        if distance <= 5:
            mode = "Bus / Metro"
            cost = 30
        elif distance <= 15:
            mode = "Bus / Metro"
            cost = 50
        else:
            mode = "Public Transport"
            cost = 80

    elif budget_tier == "medium":
        if distance <= 5:
            mode = "Auto / Bus"
            cost = 80
        elif distance <= 15:
            mode = "Metro / Cab"
            cost = 150
        else:
            mode = "Cab"
            cost = 300

    elif budget_tier == "high":
        if distance <= 5:
            mode = "Cab"
            cost = 120
        elif distance <= 15:
            mode = "Cab"
            cost = 250
        else:
            mode = "Cab"
            cost = 500

    else:
        mode = "Public Transport"
        cost = 50

    return {
        "transport_mode": mode,
        "cost_estimate": cost
    }