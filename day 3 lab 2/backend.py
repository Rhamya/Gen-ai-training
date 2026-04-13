import os
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.staticfiles import StaticFiles
from transformers import pipeline
from langgraph.graph import StateGraph, START, END
from typing import TypedDict

print("Loading Sentiment Model (cardiffnlp/twitter-roberta-base-sentiment-latest)...")
# We use this model as it returns 'positive', 'neutral', 'negative' labels natively.
sentiment_analyzer = pipeline(
    "sentiment-analysis", 
    model="cardiffnlp/twitter-roberta-base-sentiment-latest"
)
print("Model loaded successfully!")

class GraphState(TypedDict):
    input_text: str
    sentiment: str
    response: str
    path_taken: str

# Node Functions
def analyze_sentiment(state: GraphState):
    text = state["input_text"]
    result = sentiment_analyzer(text)[0]
    label = result['label'].lower()  # Should output 'positive', 'negative', or 'neutral'
    print(f"-> Sentiment analyzed for input '{text}': {label}")
    return {"sentiment": label}

def appreciation_handler(state: GraphState):
    print("-> ROUTING: Executing Appreciation Handler")
    return {
        "path_taken": "Appreciation Handler (Positive Branch)",
        "response": "Thank you so much for the positive feedback! We're thrilled you feel that way."
    }

def support_handler(state: GraphState):
    print("-> ROUTING: Executing Support Handler")
    return {
        "path_taken": "Support Handler (Negative Branch)",
        "response": "We're extremely sorry to hear you're experiencing issues. A high-priority support ticket has been created, and our team will reach out to you shortly."
    }

def general_response_handler(state: GraphState):
    print("-> ROUTING: Executing General Response Handler")
    return {
        "path_taken": "General Response Handler (Neutral Branch)",
        "response": "Thank you for your message! We've received your input and recorded it in our system."
    }

def route_sentiment(state: GraphState):
    """Routing logic based on sentiment string"""
    return state["sentiment"]

# Build LangGraph
workflow = StateGraph(GraphState)

workflow.add_node("analyze", analyze_sentiment)
workflow.add_node("positive_node", appreciation_handler)
workflow.add_node("negative_node", support_handler)
workflow.add_node("neutral_node", general_response_handler)

workflow.add_edge(START, "analyze")

# Conditional edges
workflow.add_conditional_edges(
    "analyze",
    route_sentiment,
    {
        "positive": "positive_node",
        "negative": "negative_node",
        "neutral": "neutral_node"
    }
)

workflow.add_edge("positive_node", END)
workflow.add_edge("negative_node", END)
workflow.add_edge("neutral_node", END)

# Compile graph
app_graph = workflow.compile()

# Setup FastAPI App
app = FastAPI()

class QueryRequest(BaseModel):
    text: str

@app.post("/api/process")
def process_query(req: QueryRequest):
    print(f"--- New Request: {req.text} ---")
    final_state = app_graph.invoke({"input_text": req.text})
    print(f"--- Finished Routing: {final_state.get('path_taken')} ---")
    return {
        "sentiment": final_state.get("sentiment"),
        "path": final_state.get("path_taken"),
        "response": final_state.get("response")
    }

# Mount static files for the UI
os.makedirs("static", exist_ok=True)
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    # Make sure to run this file directly to test, or via uvicorn backend:app --reload
    print("Starting server on http://localhost:8000")
    uvicorn.run("backend:app", host="0.0.0.0", port=8000, reload=True)
