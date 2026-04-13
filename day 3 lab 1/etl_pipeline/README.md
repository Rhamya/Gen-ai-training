# LangGraph ETL Pipeline

This project implements a 3-step ETL (Extract -> Transform -> Load) pipeline using LangGraph and Pandas for e-commerce sales data.

## Features
- **Extract Node**: Loads raw sales data containing missing values, duplicates, and formatting issues.
- **Transform Node**: Cleans and normalizes the data.
  - Normalizes column names (lowercase, space-to-underscore).
  - Removes duplicate rows.
  - Drops missing IDs and imputes missing prices with the median.
  - Fixes negative values and converts quantity to properly formatted integers.
  - Standardizes date formats.
  - Adds a derived column `total_price` (`quantity` * `price_usd`).
- **Load Node**: Saves the transformed, clean data into a new CSV.
- **Workflow Orchestration**: Uses LangGraph's `StateGraph` to manage the processing pipeline.

## Setup and Execution

1. Navigate to the project directory where the files have been created.
   ```bash
   cd "etl_pipeline"
   ```

2. Install dependencies.
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application.
   ```bash
   python etl_app.py
   ```

The script will automatically create a `raw_ecommerce_data.csv` sample dataset, run the pipeline through LangGraph, and output a clean `cleaned_ecommerce_data.csv` file. Logging outputs are visible in the console.
