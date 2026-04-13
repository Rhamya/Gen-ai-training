from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import os
import shutil
import uuid
import logging
from etl_app import run_pipeline

# Setup
app = FastAPI(title="LangGraph ETL API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Directories
STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
UPLOADS_DIR = os.path.join(os.path.dirname(__file__), "uploads")
OUTPUTS_DIR = os.path.join(os.path.dirname(__file__), "outputs")
os.makedirs(UPLOADS_DIR, exist_ok=True)
os.makedirs(OUTPUTS_DIR, exist_ok=True)

# Mount static files
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

@app.get("/")
def read_root():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))

@app.post("/api/upload")
async def upload_file(file: UploadFile = File(...)):
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are supported.")
    
    file_id = str(uuid.uuid4())
    input_path = os.path.join(UPLOADS_DIR, f"{file_id}_{file.filename}")
    
    with open(input_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return {"file_id": file_id, "filename": file.filename, "input_path": input_path}

@app.post("/api/process")
async def process_data(payload: dict):
    input_path = payload.get("input_path")
    file_id = payload.get("file_id")
    
    if not input_path or not os.path.exists(input_path):
        raise HTTPException(status_code=404, detail="File not found. Please upload again.")
        
    output_path = os.path.join(OUTPUTS_DIR, f"cleaned_{file_id}.csv")
    
    try:
        # Run our custom LangGraph pipeline
        result = run_pipeline(input_path, output_path)
        
        status = result.get("status")
        errors = result.get("errors", [])
        
        if status == "failed":
            return JSONResponse(status_code=500, content={"status": status, "errors": errors})
            
        return {"status": status, "output_path": output_path, "download_url": f"/api/download?path={output_path}"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/download")
async def download_file(path: str):
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail="Cleaned file not found.")
    return FileResponse(path, media_type='text/csv', filename="cleaned_data.csv")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
