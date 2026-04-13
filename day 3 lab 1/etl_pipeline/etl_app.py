import pandas as pd
import numpy as np
import logging
from typing import TypedDict
from langgraph.graph import StateGraph, START, END

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Define the state for LangGraph
class ETLState(TypedDict):
    input_file: str
    output_file: str
    raw_data: pd.DataFrame
    cleaned_data: pd.DataFrame
    status: str
    errors: list[str]

# 1. Sample Dataset Creation Function
def create_sample_dataset(file_path: str):
    logger.info(f"Creating sample dataset at {file_path}...")
    data = {
        'Order ID': [101, 102, 102, 103, 104, 105, np.nan, 106, 107, 108],
        'Product Name': ['Laptop', 'Mouse', 'Mouse', 'Keyboard', 'Monitor', 'USB-C Cable', 'Webcam', 'Headphones', 'Laptop', 'Desk'],
        ' Quantity': [1, 2, 2, 'three', 1, 3, 1, 1, 2, 1], # 'three' as string to test formatting
        'Price_USD': [1200.00, 25.50, 25.50, 45.00, 300.00, 15.00, 60.00, -50.00, 1200.00, np.nan], # negative price and NaN
        'Date': ['2023-01-01', '2023-01-02', '2023-01-02', '2023-01-03', '2023/01/04', '2023-01-05', '2023-01-06', '2023-01-07', '2023-01-08', '2023-01-09'] # Inconsistent date
    }
    df = pd.DataFrame(data)
    df.to_csv(file_path, index=False)
    logger.info("Sample dataset created successfully.")

# 2. Extract Node
def extract_node(state: ETLState) -> ETLState:
    logger.info("--- EXTRACT PHASE ---")
    input_file = state.get('input_file', 'raw_sales_data.csv')
    try:
        logger.info(f"Loading data from {input_file}")
        df = pd.read_csv(input_file)
        logger.info(f"Extracted {len(df)} rows.")
        return {"raw_data": df, "status": "extracted"}
    except Exception as e:
        logger.error(f"Error extracting data: {e}")
        return {"errors": state.get('errors', []) + [f"Extract error: {e}"], "status": "failed"}

# 3. Transform Node
def transform_node(state: ETLState) -> ETLState:
    logger.info("--- TRANSFORM PHASE ---")
    if state.get("status") == "failed":
        return {"status": "failed"}
        
    df = state['raw_data'].copy()
    
    try:
        # a. Normalize column names (strip spaces, lowercase, replace space with underscore)
        df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')
        logger.info(f"Normalized columns: {df.columns.tolist()}")
        
        # b. Remove duplicates
        initial_len = len(df)
        df = df.drop_duplicates()
        logger.info(f"Removed {initial_len - len(df)} duplicate rows.")
        
        # c. Handle missing values
        # Drop rows where 'order_id' is null
        logger.info(f"Missing values before cleaning:\n{df.isnull().sum()}")
        df = df.dropna(subset=['order_id'])
        # Fill missing prices with the median price
        median_price = df['price_usd'].median()
        df['price_usd'] = df['price_usd'].fillna(median_price)
        logger.info("Handled missing values.")
        
        # d. Convert Data Types & Clean values
        # Clean 'quantity': replace non-numeric strings with 1
        df['quantity'] = pd.to_numeric(df['quantity'], errors='coerce').fillna(1).astype(int)
        
        # Clean 'price_usd': fix negative prices by taking absolute value
        df['price_usd'] = df['price_usd'].abs()
        
        # Clean 'product_name': strip extra spaces
        df['product_name'] = df['product_name'].astype(str).str.strip()
        
        # Clean 'date': standardize format (coerce invalid to NaT)
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        
        # e. Add a derived column (total_price = quantity * price_usd)
        df['total_price'] = df['quantity'] * df['price_usd']
        logger.info("Added derived column 'total_price'.")
        
        return {"cleaned_data": df, "status": "transformed"}
    except Exception as e:
        logger.error(f"Error transforming data: {e}")
        return {"errors": state.get('errors', []) + [f"Transform error: {e}"], "status": "failed"}

# 4. Load Node
def load_node(state: ETLState) -> ETLState:
    logger.info("--- LOAD PHASE ---")
    if state.get("status") == "failed":
        return {"status": "failed"}
        
    df = state['cleaned_data']
    output_file = state.get('output_file', 'cleaned_sales_data.csv')
    
    try:
        df.to_csv(output_file, index=False)
        logger.info(f"Successfully saved cleaned data to {output_file} ({len(df)} rows).")
        return {"status": "loaded"}
    except Exception as e:
        logger.error(f"Error loading data: {e}")
        return {"errors": state.get('errors', []) + [f"Load error: {e}"], "status": "failed"}

# Build LangGraph Pipeline
def build_pipeline():
    # Initialize the graph
    workflow = StateGraph(ETLState)
    
    # Add nodes
    workflow.add_node("Extract", extract_node)
    workflow.add_node("Transform", transform_node)
    workflow.add_node("Load", load_node)
    
    # Define edges
    # Standard flow from extract to transform to load
    workflow.add_edge(START, "Extract")
    workflow.add_edge("Extract", "Transform")
    workflow.add_edge("Transform", "Load")
    workflow.add_edge("Load", END)
    
    # Compile the graph
    return workflow.compile()

def run_pipeline(input_filename: str, output_filename: str) -> dict:
    # Build Pipeline
    app = build_pipeline()
    
    # Initial State
    initial_state = {
        "input_file": input_filename,
        "output_file": output_filename,
        "status": "initialized",
        "errors": []
    }
    
    logger.info("Starting ETL Pipeline Execution...")
    
    # Invoke the pipeline
    final_state = app.invoke(initial_state)
    
    logger.info("--- FINAL STATUS ---")
    logger.info(f"Pipeline Result: {final_state.get('status')}")
    if final_state.get('errors'):
        logger.error(f"Errors occurred: {final_state.get('errors')}")
    else:
        logger.info("Pipeline completed successfully without errors.")
        
    return final_state

# Main Execution
def main():
    input_filename = "raw_ecommerce_data.csv"
    output_filename = "cleaned_ecommerce_data.csv"
    create_sample_dataset(input_filename)
    run_pipeline(input_filename, output_filename)

if __name__ == "__main__":
    main()
