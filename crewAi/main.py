import os

# Hardcode API key safely for local testing since dotenv isn't loading correctly in this environment path
os.environ["OPENAI_API_KEY"] = "your-api-key"
from src.wellness_blog.crew import WellnessBlogCrew

def run():
    """
    Run the wellness blog generation process.
    """
    # Sample input representing a user profile from a previous quiz or state selection
    inputs = {
        'current_mood': 'Anxious',
        'intensity': '8/10',
        'primary_trigger': 'Upcoming Job Interview',
        'preferred_coping_style': 'Action-oriented and grounding',
        'preferred_length': 'Short format (approx. 500 words)'
    }

    print(f"Starting blog generation for user profile: {inputs['current_mood']} triggered by {inputs['primary_trigger']}...")
    
    wellness_crew = WellnessBlogCrew()
    
    # Run the crew
    result = wellness_crew.crew().kickoff(inputs=inputs)
    
    print("\n\n================================================")
    print("FINISHED RUNNING BLOG GENERATOR")
    print("================================================\n")
    print(result)

if __name__ == "__main__":
    run()
