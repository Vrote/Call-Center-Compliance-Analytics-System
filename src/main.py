import logging
import uuid
import time
from fastapi import FastAPI, Depends, HTTPException, Header, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from src.schemas import TranscriptionRequest, TranscriptionResponse
from src.config import settings
from src.services.transcriber import decode_audio, transcribe_audio, cleanup_file
from src.services.analyzer import analyze_transcript
from src.services.vector_store import index_transcript

# Setup Logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("🚀 Initializing Call Center Analytics API...")
app = FastAPI(title="Call Center Compliance API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

async def verify_api_key(x_api_key: str = Header(...)):
    if x_api_key != settings.X_API_KEY:
        raise HTTPException(status_code=401, detail="Unauthorized: Invalid API Key")
    return x_api_key

@app.post("/api/call-analytics", response_model=TranscriptionResponse)
async def call_analytics(
    request: TranscriptionRequest,
    background_tasks: BackgroundTasks,
    api_key: str = Depends(verify_api_key)
):
    call_id = str(uuid.uuid4())
    temp_file = None
    
    try:
        # Step 1: Decode Audio
        logger.info(f"Decoding audio for request in {request.language}...")
        temp_file = decode_audio(request.audioBase64)
        
        # Step 2: Transcribe
        logger.info("Starting transcription...")
        start_time = time.time()
        transcript = transcribe_audio(temp_file, request.language)
        transcription_time = time.time() - start_time
        logger.info(f"Transcription completed in {transcription_time:.2f}s")
        
        # Step 3: Analyze
        logger.info("Analyzing transcript...")
        analysis = analyze_transcript(transcript, request.language)
        logger.info("Analysis completed.")
        
        # Step 4: Index in Vector Store (Background)
        metadata = {
            "call_id": call_id,
            "language": request.language,
            "sentiment": analysis["analytics"]["sentiment"],
            "timestamp": time.time()
        }
        background_tasks.add_task(index_transcript, call_id, transcript, metadata)
        
        # Cleanup
        background_tasks.add_task(cleanup_file, temp_file)
        
        return {
            "status": "success",
            "language": analysis.get("language", request.language),
            "transcript": transcript,
            "summary": analysis.get("summary", ""),
            "sop_validation": analysis.get("sop_validation"),
            "analytics": analysis.get("analytics"),
            "keywords": analysis.get("keywords", [])
        }

    except Exception as e:
        if temp_file:
            cleanup_file(temp_file)
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
