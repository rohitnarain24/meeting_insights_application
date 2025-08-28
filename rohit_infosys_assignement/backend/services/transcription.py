import os
import logging
import asyncio
from typing import Optional
import os

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Whisper model globally
whisper_asr = None
whisper_model = None

def initialize_whisper(model_size="base"):
    """Initialize the Whisper model"""
    global whisper_model, whisper_asr
    try:
        logger.info(f"Initializing Whisper model (size: {model_size})")
        # Import whisper here to avoid immediate loading
        import whisper
        whisper_asr = whisper
        whisper_model = whisper_asr.load_model(model_size)
        logger.info("Whisper model initialized successfully")
        return whisper_model
    except Exception as e:
        logger.error(f"Error initializing Whisper model: {str(e)}")
        raise

async def transcribe_audio(file_path: str, model_size: str = "base") -> str:
    """Transcribe audio file using Whisper"""
    global whisper_model, whisper_asr
    
    try:
        logger.info(f"Transcribing audio file: {file_path}")
        
        # Check if file exists
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Audio file not found: {file_path}")
        
        # Initialize model if not already done
        if whisper_model is None or whisper_asr is None:
            whisper_model = initialize_whisper(model_size)
        
        # Run transcription in a separate thread to avoid blocking
        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(
            None, 
            lambda: whisper_model.transcribe(file_path)
        )
        
        # Extract transcription text
        transcription = result["text"]
        
        logger.info(f"Transcription completed successfully for: {file_path}")
        return transcription
        
    except Exception as e:
        logger.error(f"Error transcribing audio: {str(e)}")
        raise

async def get_transcription_status(job_id: str) -> dict:
    """Get status of a transcription job"""
    # This is a placeholder for a more complex implementation
    # In a production system, you might use a job queue and database
    return {"status": "completed", "job_id": job_id}