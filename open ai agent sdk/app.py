import os
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(title="Notes QA Assistant")

# CORS middleware if needed
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize OpenAI Client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Store global references (in a real app, use a DB)
# For simplicity, we just keep track locally.
vector_store_id = None
assistant_id = None

@app.post("/api/upload")
async def upload_document(file: UploadFile = File(...)):
    global vector_store_id
    try:
        # Save temp file
        file_ext = os.path.splitext(file.filename)[1]
        temp_file_path = f"temp_{file.filename}"
        with open(temp_file_path, "wb") as f:
            f.write(await file.read())

        # Step 1: Create a Vector Store if it doesn't exist
        if not vector_store_id:
            vector_store = client.vector_stores.create(name="Student Notes Store")
            vector_store_id = vector_store.id

        # Step 2: Upload file and add to vector store
        with open(temp_file_path, "rb") as f:
            file_batch = client.vector_stores.file_batches.upload_and_poll(
                vector_store_id=vector_store_id, files=[f]
            )

        # Cleanup temp file
        os.remove(temp_file_path)

        if file_batch.status == "failed":
            raise HTTPException(status_code=500, detail="Failed to parse and embed file.")

        return {"filename": file.filename, "status": "success", "vector_store_id": vector_store_id}
    except Exception as e:
        if os.path.exists(temp_file_path):
             os.remove(temp_file_path)
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat(data: dict):
    global assistant_id, vector_store_id
    message = data.get("message")
    
    if not message:
        raise HTTPException(status_code=400, detail="Message is required.")
        
    try:
        # Setup Assistant
        if not assistant_id:
            assistant = client.beta.assistants.create(
                name="Notes Tutor",
                instructions="You are a helpful tutor that answers questions ONLY using the provided notes. Format your response cleanly using Markdown.",
                model="gpt-4o",  # or gpt-4-turbo
                tools=[{"type": "file_search"}],
            )
            assistant_id = assistant.id
            # Attach vector store to assistant if we have one
            if vector_store_id:
                client.beta.assistants.update(
                    assistant_id=assistant_id,
                    tool_resources={"file_search": {"vector_store_ids": [vector_store_id]}},
                )

        # Create Thread
        thread = client.beta.threads.create()
        # Add message to Thread
        client.beta.threads.messages.create(
            thread_id=thread.id,
            role="user",
            content=message
        )
        
        # Run Assistant
        run = client.beta.threads.runs.create_and_poll(
            thread_id=thread.id,
            assistant_id=assistant_id
        )
        
        if run.status == 'completed': 
            messages = client.beta.threads.messages.list(
                thread_id=thread.id
            )
            # The last message is at index 0 (they come back descending)
            assistant_message = messages.data[0].content[0].text.value
            return {"response": assistant_message}
        else:
            return {"response": "Sorry, I ran into an issue finding the answer."}
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Make sure the 'static' folder exists
os.makedirs("static", exist_ok=True)
app.mount("/", StaticFiles(directory="static", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)

# Trigger reload
