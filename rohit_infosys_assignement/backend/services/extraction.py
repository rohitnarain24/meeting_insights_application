import logging
import asyncio
from typing import Dict, Any, List
import json

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import LLM functionality
try:
    from transformers import AutoModelForCausalLM, AutoTokenizer
    HAS_TRANSFORMERS = True
except ImportError:
    logger.warning("Transformers library not found. Using mock LLM for extraction.")
    HAS_TRANSFORMERS = False

# Initialize LLM model
llm_model = None
llm_tokenizer = None

def initialize_llm(model_name="meta-llama/Llama-3.1-8B-Instruct"):
    """Initialize the LLM model"""
    global llm_model, llm_tokenizer
    
    if not HAS_TRANSFORMERS:
        logger.warning("Skipping LLM initialization as transformers library is not available")
        return None
    
    try:
        logger.info(f"Initializing LLM model: {model_name}")
        llm_tokenizer = AutoTokenizer.from_pretrained(model_name)
        llm_model = AutoModelForCausalLM.from_pretrained(model_name)
        logger.info("LLM model initialized successfully")
        return llm_model
    except Exception as e:
        logger.error(f"Error initializing LLM model: {str(e)}")
        raise

async def extract_insights(transcription: str, metadata: Dict[str, Any]) -> Dict[str, Any]:
    """Extract insights from meeting transcription using LLM"""
    try:
        logger.info(f"Extracting insights for meeting: {metadata.get('title', 'Unknown')}")
        
        # Initialize LLM if not already done
        global llm_model, llm_tokenizer
        if HAS_TRANSFORMERS and llm_model is None:
            initialize_llm()
        
        # Prepare prompt for the LLM
        prompt = f"""
        You are an AI assistant that analyzes meeting transcripts and extracts key information.
        
        Meeting Title: {metadata.get('title', 'Unknown')}
        Date: {metadata.get('date', 'Unknown')}
        Participants: {metadata.get('participants', 'Unknown')}
        
        Below is the transcript of the meeting. Please analyze it and extract the following information:
        1. A concise summary of the meeting (max 3 paragraphs)
        2. Key action items with assignees if mentioned
        3. Important decisions made
        4. Key topics discussed
        
        Transcript:
        {transcription}
        
        Format your response as JSON with the following structure:
        {{
            "summary": "meeting summary",
            "action_items": [{{"item": "action description", "assignee": "person name or 'Unassigned'", "due": "due date or 'Not specified'"}}],
            "decisions": ["decision 1", "decision 2"],
            "topics": ["topic 1", "topic 2"]
        }}
        """
        
        # If transformers is available, use the LLM
        if HAS_TRANSFORMERS and llm_model and llm_tokenizer:
            # Process in a separate thread to avoid blocking
            loop = asyncio.get_event_loop()
            result = await loop.run_in_executor(
                None,
                lambda: generate_llm_response(prompt)
            )
            
            # Parse the JSON response
            try:
                insights = json.loads(result)
            except json.JSONDecodeError:
                logger.warning("Failed to parse LLM response as JSON. Using mock insights.")
                insights = generate_mock_insights(metadata)
        else:
            # Use mock insights if transformers is not available
            insights = generate_mock_insights(metadata)
        
        logger.info(f"Insights extraction completed for meeting: {metadata.get('title', 'Unknown')}")
        return insights
        
    except Exception as e:
        logger.error(f"Error extracting insights: {str(e)}")
        # Return basic mock insights in case of error
        return generate_mock_insights(metadata)

def generate_llm_response(prompt: str) -> str:
    """Generate response from LLM"""
    try:
        inputs = llm_tokenizer(prompt, return_tensors="pt")
        outputs = llm_model.generate(
            inputs["input_ids"],
            max_length=1024,
            temperature=0.7,
            top_p=0.9,
            do_sample=True
        )
        response = llm_tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        # Extract just the JSON part if possible
        if '{' in response and '}' in response:
            json_start = response.find('{')
            json_end = response.rfind('}') + 1
            return response[json_start:json_end]
        
        return response
    except Exception as e:
        logger.error(f"Error generating LLM response: {str(e)}")
        raise

def generate_mock_insights(metadata: Dict[str, Any]) -> Dict[str, Any]:
    """Generate mock insights for testing or when LLM is unavailable"""
    logger.info("Generating mock insights")
    
    return {
        "summary": f"This is a mock summary for the meeting '{metadata.get('title', 'Unknown')}'. The meeting covered several key topics and resulted in some action items and decisions.",
        "action_items": [
            {"item": "Follow up on project timeline", "assignee": "Unassigned", "due": "Not specified"},
            {"item": "Prepare presentation for next meeting", "assignee": "Unassigned", "due": "Not specified"}
        ],
        "decisions": [
            "Proceed with the current project plan",
            "Schedule follow-up meeting next week"
        ],
        "topics": [
            "Project status update",
            "Timeline discussion",
            "Resource allocation"
        ]
    }