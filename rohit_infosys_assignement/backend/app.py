from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks, Form, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from typing import List, Optional
import os
import uuid
import shutil
from pydantic import BaseModel
import uvicorn

# Import services
from services.transcription import transcribe_audio
from services.extraction import extract_insights
from services.storage import store_meeting_data, search_meetings

# Create FastAPI app
app = FastAPI(
    title="Meeting Insights Extractor API",
    description="API for extracting insights from meeting recordings",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Create data directory if it doesn't exist
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# Models
class MeetingMetadata(BaseModel):
    title: str
    date: str
    participants: Optional[str] = None
    description: Optional[str] = None

class SearchQuery(BaseModel):
    query: str
    limit: int = 5

class MeetingInsight(BaseModel):
    id: str
    title: str
    date: str
    participants: Optional[str] = None
    description: Optional[str] = None
    transcription: str
    action_items: List[str]
    decisions: List[str]
    summary: str

# Routes
@app.get("/")
async def root():
    return {"message": "Meeting Insights Extractor API"}

@app.post("/upload", response_model=dict)
async def upload_file(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    title: str = Form(...),
    date: str = Form(...),
    participants: Optional[str] = Form(None),
    description: Optional[str] = Form(None)
):
    # Generate unique ID for the meeting
    meeting_id = str(uuid.uuid4())
    
    # Create directory for this meeting
    meeting_dir = os.path.join(UPLOAD_DIR, meeting_id)
    os.makedirs(meeting_dir, exist_ok=True)
    
    # Save the uploaded file
    file_path = os.path.join(meeting_dir, file.filename)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Create metadata
    metadata = {
        "id": meeting_id,
        "title": title,
        "date": date,
        "participants": participants,
        "description": description,
        "file_path": file_path
    }
    
    # Process in background
    background_tasks.add_task(
        process_meeting_recording,
        meeting_id,
        file_path,
        metadata
    )
    
    return {
        "message": "File uploaded successfully. Processing started.",
        "meeting_id": meeting_id
    }

@app.get("/meetings/{meeting_id}", response_model=MeetingInsight)
async def get_meeting(meeting_id: str):
    # Retrieve meeting data from storage
    meeting_data = store_meeting_data.get_meeting(meeting_id)
    
    if not meeting_data:
        raise HTTPException(status_code=404, detail="Meeting not found")
    
    return meeting_data

@app.get("/meetings", response_model=List[MeetingInsight])
async def list_meetings():
    # List all meetings
    meetings = store_meeting_data.list_meetings()
    return meetings

@app.post("/search", response_model=List[MeetingInsight])
async def search(query: SearchQuery):
    # Search meetings based on query
    results = search_meetings(query.query, query.limit)
    return results

# Background processing function
async def process_meeting_recording(meeting_id: str, file_path: str, metadata: dict):
    try:
        # Step 1: Transcribe audio
        transcription = await transcribe_audio(file_path)
        
        # Step 2: Extract insights using LLM
        insights = await extract_insights(transcription, metadata)
        
        # Step 3: Store in database
        await store_meeting_data.save_meeting(meeting_id, metadata, transcription, insights)
        
    except Exception as e:
        # Log error
        print(f"Error processing meeting {meeting_id}: {str(e)}")
        # Update meeting status to failed
        await store_meeting_data.update_meeting_status(meeting_id, "failed", error=str(e))

if __name__ == "__main__":
    uvicorn.run("app:app", host="0.0.0.0", port=5001, reload=True)