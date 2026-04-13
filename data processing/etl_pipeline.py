import pandas as pd
import numpy as np
import logging
import io
import re
from typing import Optional, List, Any
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END

# Configure logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger("ETL_Pipeline")

# 1. Define the Global Graph State
class PipelineState(TypedDict):
    input_source: str
    output_destination: str
    raw_data: Optional[pd.DataFrame]
    cleaned_data: Optional[pd.DataFrame]
    status: str
    errors: List[str]

# 2. Extract Phase
def extract_data_node(state: PipelineState) -> dict:
    """Loads raw data from the specified source into a Pandas DataFrame."""
    logger.info("Starting EXTRACT phase...")
    try:
        # In a real environment, this would be pd.read_csv(state["input_source"])
        # Here we simulate reading a messy CSV from a string buffer for the demonstration
        raw_csv_data = """order_id,customer_email,order_date,amount,status
        1001,alice@example.com,2023-01-15,$120.50,completed
        1002,,16/01/2023,45.00,pending
        1001,alice@example.com,2023-01-15,$120.50,completed
        1003,bob@example,2023/01/17,$99.99,completed
        1004,charlie@domain.com,2023-01-18,invalid_amount,failed
        1005,dave@domain.com,2023-01-19,"1,500.00",completed
        """
        
        df = pd.read_csv(io.StringIO(raw_csv_data), skipinitialspace=True)
        logger.info(f"Extraction successful: {len(df)} rows loaded.")
        
        return {
            "raw_data": df,
            "status": "extracted",
            "errors": []
        }
    except Exception as e:
        logger.error(f"Extraction failed: {str(e)}")
        return {"status": "failed", "errors": [f"Extract Error: {str(e)}"]}

# 3. Transform Phase
def transform_data_node(state: PipelineState) -> dict:
    """Cleans and standardizes the DataFrame using Pandas."""
    logger.info("Starting TRANSFORM phase...")
    
    if state.get("errors"):  # Halt if previous phase failed
        return state
        
    df = state["raw_data"].copy()
    initial_row_count = len(df)
    
    try:
        # A. Remove duplicates based on order_id
        df = df.drop_duplicates(subset=['order_id'])
        
        # B. Handle Nulls (Drop rows missing critical fields)
        df = df.dropna(subset=['order_id', 'customer_email'])
        
        # C. Validate Email Format (Regex filter)
        email_pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        df = df[df['customer_email'].str.match(email_pattern, na=False)]
        
        # D. Standardize Date Formats
        # Coerce errors to NaT, then drop them
        df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
        df = df.dropna(subset=['order_date'])
        
        # E. Clean and Standardize Currency
        # Remove '$' and ',' characters, convert to float. Non-numeric becomes NaN.
        df['amount'] = df['amount'].replace({r'\$': '', r',': ''}, regex=True)
        df['amount'] = pd.to_numeric(df['amount'], errors='coerce')
        df = df.dropna(subset=['amount']) # Drop inherently invalid amounts
        
        # F. Enforce Schema Types
        df['order_id'] = df['order_id'].astype(int)
        df['status'] = df['status'].str.lower().astype('category')
        
        logger.info(f"Transformation successful. Rows reduced from {initial_row_count} to {len(df)}.")
        return {
            "cleaned_data": df,
            "status": "transformed"
        }
    except Exception as e:
        logger.error(f"Transformation failed: {str(e)}")
        return {"status": "failed", "errors": state["errors"] + [f"Transform Error: {str(e)}"]}

# 4. Load Phase
def load_data_node(state: PipelineState) -> dict:
    """Saves the cleaned dataset to the final destination."""
    logger.info("Starting LOAD phase...")
    
    if state.get("errors"):
        return state
        
    df = state["cleaned_data"]
    
    try:
        # Save to a physical file so the output can be easily checked
        df.to_csv(state["output_destination"], index=False)
        logger.info(f"Successfully loaded dataset to {state['output_destination']}")
        
        return {
            "status": "completed"
        }
    except Exception as e:
        logger.error(f"Load failed: {str(e)}")
        return {"status": "failed", "errors": state["errors"] + [f"Load Error: {str(e)}"]}

# 5. Graph Orchestration Setup
def build_etl_graph() -> StateGraph:
    """Builds and compiles the LangGraph pipeline."""
    workflow = StateGraph(PipelineState)
    
    # Add nodes
    workflow.add_node("EXTRACT", extract_data_node)
    workflow.add_node("TRANSFORM", transform_data_node)
    workflow.add_node("LOAD", load_data_node)
    
    # Add edges
    workflow.add_edge(START, "EXTRACT")
    workflow.add_edge("EXTRACT", "TRANSFORM")
    workflow.add_edge("TRANSFORM", "LOAD")
    workflow.add_edge("LOAD", END)
    
    # Compile graph
    return workflow.compile()

# 6. Execution Boilerplate
if __name__ == "__main__":
    app = build_etl_graph()
    
    # Initial Parameters
    initial_state: PipelineState = {
        "input_source": "mock_data.csv",
        "output_destination": "cleaned_orders.csv",
        "raw_data": None,
        "cleaned_data": None,
        "status": "initialized",
        "errors": []
    }
    
    logger.info("Invoking LangGraph ETL Pipeline...")
    final_state = app.invoke(initial_state)
    
    print("\n--- PIPELINE EXECUTION SUMMARY ---")
    print(f"Final Status: {final_state['status']}")
    if final_state['errors']:
        print(f"Errors encountered: {final_state['errors']}")
    else:
        print("\nCleaned Data Output (Preview):")
        print(final_state['cleaned_data'].to_markdown(index=False))
