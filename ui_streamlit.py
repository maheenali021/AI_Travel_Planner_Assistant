import streamlit as st
from agents import Runner
from main import travel_planner_agent
from config import run_config 
import asyncio
import threading
import time

# -----------------------------
# PAGE CONFIG
# -----------------------------
st.set_page_config(
    page_title="🌍 AI Travel Planner",
    page_icon="🧳",
    layout="wide"
)

# -----------------------------
# HEADER
# -----------------------------
st.markdown("<h1 style='text-align: center; color: #4B0082;'>🌍 AI Travel Planner</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>Plan your dream trip with itinerary, budget estimates, and more!</p>", unsafe_allow_html=True)
st.write("---")

# -----------------------------
# USER INPUTS (Sidebar)
# -----------------------------

with st.sidebar:
    st.header("✈️ Your Travel Preferences")
    destination = st.text_input("Destination", value="Dubai")
    days = st.number_input("Trip Duration (days)", min_value=1, max_value=30, value=5)
    budget = st.number_input("Budget ($)", min_value=100, value=5000, step=50)

    interests = st.multiselect(
        "Interests",
        options=["Sightseeing", "Shopping", "Adventure", "Cultural experiences", "Nature", "Food"],
        default=["Sightseeing", "Shopping"]
    )

    travel_style = st.selectbox("Travel Style", ["Budget", "Comfortable", "Luxury"], index=1)
    accommodation = st.selectbox("Accommodation", ["Hotel", "Hostel", "Serviced Apartment", "Airbnb"], index=0)
    companion = st.selectbox("Companion", ["Solo", "Family", "Friends", "Couple"], index=0)
    preferred_weather = st.selectbox("Preferred Weather", ["Warm", "Mild", "Cool"], index=0)
    
    # Add a button to generate the plan
    generate_button = st.button("🚀 Generate Travel Plan")

# Create a custom event loop setup function

def setup_event_loop():
    """Set up a proper event loop for the current thread"""
    try:
        # Try to get existing event loop
        loop = asyncio.get_event_loop()
        return loop
    except RuntimeError:
        # Create new event loop if none exists
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        return loop

# Function to run the agent with proper event loop handling

def run_travel_agent(prompt):
    """Run the travel agent with proper event loop management"""
    # Set up event loop for this thread
    loop = setup_event_loop()
    
    try:
        # Run the agent synchronously
        output = Runner.run_sync(
            travel_planner_agent,
            prompt,
            run_config=run_config
        )
        return output
    except Exception as e:
        raise e

# Alternative approach using threading with event loop

def run_agent_in_thread(prompt):
    """Run the agent in a separate thread with its own event loop"""
    result_container = {}
    error_container = {}
    
    def agent_worker():
        """Worker function that runs in its own thread with event loop"""
        try:
            # Create a new event loop for this thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Run the agent
            output = Runner.run_sync(
                travel_planner_agent,
                prompt,
                run_config=run_config
            )
            result_container['result'] = output
        except Exception as e:
            error_container['error'] = str(e)
        finally:
            if loop.is_running(): # type: ignore
                loop.stop() # type: ignore
            loop.close() # type: ignore
    
    # Create and run the thread

    thread = threading.Thread(target=agent_worker)
    thread.start()
    thread.join()  # Wait for the thread to complete
    
    if 'error' in error_container:
        raise Exception(error_container['error'])
    
    return result_container.get('result')

# Simple retry approach

def run_agent_with_retry(prompt, max_retries=3):
    """Run agent with retry mechanism"""
    for attempt in range(max_retries):
        try:
            # Try different approaches
            if attempt == 0:
                # First try: direct approach
                output = Runner.run_sync(
                    travel_planner_agent,
                    prompt,
                    run_config=run_config
                )
            elif attempt == 1:
                # Second try: with event loop setup
                setup_event_loop()
                output = Runner.run_sync(
                    travel_planner_agent,
                    prompt,
                    run_config=run_config
                )
            else:
                # Third try: use threading approach
                output = run_agent_in_thread(prompt)
            
            return output
            
        except RuntimeError as e:
            if "no current event loop" in str(e) and attempt < max_retries - 1:
                time.sleep(0.5)  # Brief delay before retry
                continue
            else:
                raise e
        except Exception as e:
            raise e

# -----------------------------
# MAIN CONTENT AREA
# -----------------------------

# If the generate button is clicked

if generate_button:
    # Show a loading spinner while processing
    with st.spinner("🧠 Generating your personalized travel plan..."):
        try:
            # Format the user inputs into a prompt string
            user_prompt = f"""
            Destination: {destination}
            Trip Duration: {days} days
            Total Budget: ${budget}
            Interests: {', '.join(interests)}
            Travel Style: {travel_style}
            Accommodation: {accommodation}
            Companion: {companion}
            Preferred Weather: {preferred_weather}
            
            Please provide a comprehensive travel plan including:
            1. Key destination highlights with estimated costs
            2. Detailed day-by-day itinerary for {days} days
            3. Complete budget breakdown within the ${budget} limit
            4. Accommodation recommendations
            
            5. Transportation options
            6. Weather considerations and packing suggestions
            """
            
            # Run the travel planner agent with retry mechanism
            output = run_agent_with_retry(user_prompt)
            
            if output and hasattr(output, 'final_output'):
                # Display the output
                st.success("✅ Your travel plan is ready!")
                st.write("---")
                st.markdown("### 📋 Your Personalized Travel Plan")
                
                # Display the output in a nice container
                with st.container():
                    st.markdown(output.final_output)
                
                # Add download option
                st.download_button(
                    label="📥 Download Travel Plan",
                    data=output.final_output,
                    file_name=f"travel_plan_{destination.lower()}.txt",
                    mime="text/plain"
                )
            else:
                st.error("Failed to generate travel plan. Please try again.")
            
        except Exception as e:
            st.error(f"❌ An error occurred: {str(e)}")
            st.info("""
            **Troubleshooting tips:**
            - Check your internet connection
            - Make sure all required services are running
            - Try with simpler inputs first
            """)

# Display instructions if no plan has been generated yet

else:
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.info("👈 Fill out your travel preferences in the sidebar and click 'Generate Travel Plan' to get started!")
        st.write("### What you'll get:")
        st.write("""
        - 🏨 Accommodation recommendations
        - 🗓️ Day-by-day itinerary
        - 💰 Budget breakdown
        - 🎯 Activities based on your interests
        - 🌤️ Weather considerations
        - 🚗 Transportation options
        - 🎒 Packing suggestions
        """)

