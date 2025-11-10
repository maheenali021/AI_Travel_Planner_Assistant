from agents import function_tool


@function_tool
def budget_cost(flight_cost: float, hotel_cost: float, activity_cost: float, user_budget: float) -> str:
    """
    Calculates total trip cost and compares it with the user's budget.

    Args:
        flight_cost (float): Cost of roundtrip flights.
        hotel_cost (float): Total cost of hotel accommodations.
        activity_cost (float): Total cost of activities.
        user_budget (float): User's maximum budget.

    Returns:
        str: Budget report including total cost and budget status.
    """

    total_cost = flight_cost + hotel_cost + activity_cost
    status = "✅ Within budget" if total_cost <= user_budget else "⚠️ Over budget"

    report = f"""
💰 Budget Report
-------------------------
Flight cost: ${flight_cost}
Hotel cost: ${hotel_cost}
Activity cost: ${activity_cost}
-------------------------
Total cost: ${total_cost}
Budget limit: ${user_budget}
Status: {status}
"""
    return report.strip()
