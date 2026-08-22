def estimate_food_cost(days, budget_tier):
    """
    Estimate food cost for the trip.
    """

    budget_tier = budget_tier.lower()

    if budget_tier == "low":
        daily_food = 300
    elif budget_tier == "medium":
        daily_food = 600
    elif budget_tier == "high":
        daily_food = 1000
    else:
        daily_food = 600

    return days * daily_food


def estimate_activity_cost(number_of_activities, budget_tier):
    """
    Estimate activity/ticket costs.
    """

    budget_tier = budget_tier.lower()

    if budget_tier == "low":
        cost_per_activity = 100
    elif budget_tier == "medium":
        cost_per_activity = 250
    elif budget_tier == "high":
        cost_per_activity = 500
    else:
        cost_per_activity = 250

    return number_of_activities * cost_per_activity


def calculate_total_cost(transport_cost, food_cost, activity_cost):
    """
    Calculate total estimated trip cost.
    """

    return transport_cost + food_cost + activity_cost


def estimate_trip_cost(days, number_of_activities, transport_cost, budget_tier):
    """
    Estimate the complete trip cost.
    """

    food_cost = estimate_food_cost(days, budget_tier)

    activity_cost = estimate_activity_cost(
        number_of_activities,
        budget_tier
    )

    total_cost = calculate_total_cost(
        transport_cost,
        food_cost,
        activity_cost
    )

    return {
        "transport_cost": transport_cost,
        "food_cost": food_cost,
        "activity_cost": activity_cost,
        "total_cost": total_cost
    }