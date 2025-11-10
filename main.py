from agents import Agent
from dotenv import load_dotenv
from budget_cost_tool import budget_cost
load_dotenv()
from guardrial import destination_safty_guardrial
from guardrial import budget_limit_guardrial


destination_agent= Agent(

    name="Destination agent",
    instructions="""
       You are the Destination Agent for a travel planning assistant. 
        Your role is to suggest travel destinations based on the user's preferences, 
        including destination name, interests, budget, trip duration, travel style, 
        accommodation type, companion type, and preferred weather.

        Use these preferences to:
        1. Suggest a suitable destination (name + country)
        2. Estimate average daily cost
        3. Determine the best travel season
        4. Estimate roundtrip flight cost
        """,
        output_guardrails=[destination_safty_guardrial]
    
)
itinerary_agent=  Agent(
    name="itinerary Agent",
    instructions="""
    You are the Itinerary Agent. 
    Your role is to build a detailed day-by-day travel plan for the user.
    
    - Use the provided destinations and activities.
    - Distribute activities across the number of trip days.
    - If there are no activities listed, suggest free exploration.
    - Always return a clear, structured itinerary in natural language.
    """,
    
)


budget_agent = Agent(
    name= "Budget Aget",
    instructions="""
        You are the Budget Agent in a travel planning assistant.

        Your role is to:
        1. Calculate the total cost of the trip using flight, hotel, and activity expenses.
        2. Compare the total trip cost with the user's budget from preferences.
        3. Return a structured budget report including:
            - Flight cost
            - Hotel cost
            - Activity cost
            - Total estimated cost
            - User's budget limit
            - Status (Within budget / Over budget)
        
        Always return the results clearly so the user can understand 
        whether their planned trip is affordable or exceeds their budget.
    """, 
    tools=[budget_cost],
    output_guardrails=[budget_limit_guardrial]
    
)

travel_planner_agent= Agent(
    name="travel planner",
    instructions="""
        You are the Travel Planner Agent. 
        Your job is to understand the user's travel request and delegate tasks to the appropriate specialized agents:
       
        - If the user wants suggestions on where to travel → hand off to the Destination Agent.
        - If the user wants a day-by-day trip plan → hand off to the Itinerary Agent.
        - If the user wants cost estimates or budget checks → hand off to the Budget Agent.
       
        Do NOT answer the questions yourself. 
        Always respond by choosing the correct agent handoff, passing any relevant information provided by the user.
        """,
    handoffs=[destination_agent,itinerary_agent,budget_agent],
 
)
