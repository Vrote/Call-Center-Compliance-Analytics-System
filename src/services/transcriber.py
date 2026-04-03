import os
import base64
import tempfile
from groq import Groq
from src.config import settings

client = Groq(api_key=settings.GROQ_API_KEY)

def decode_audio(base64_string: str) -> str:
    """Decodes base64 string to a temporary mp3 file."""
    audio_data = base64.b64decode(base64_string)
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    temp_file.write(audio_data)
    temp_file.close()
    return temp_file.name

def transcribe_audio(file_path: str, language: str) -> str:
    """Transcribes audio using Groq Whisper."""
    with open(file_path, "rb") as file:
        transcription = client.audio.transcriptions.create(
            file=(file_path, file.read()),
            model="whisper-large-v3",
            prompt=f"The audio is in {language}.",
            response_format="text"
        )
    return transcription

def cleanup_file(file_path: str):
    if os.path.exists(file_path):
        os.remove(file_path)
