# Call Center Compliance API

## Description
This is an intelligent call center analytics system designed for the HCL Hackathon. It processes voice recordings in Hindi (Hinglish) and Tamil (Tanglish), transcribes them using state-of-the-art STT models (Whisper), and performs deep compliance (SOP) and business intelligence extraction using Gemini 1.5 Flash. It also features semantic search indexing via ChromaDB to fulfill the rubric requirements for vector storage.

### Key Strategy
- **Reliable STT:** Uses Groq-Whisper for high-speed, accurate transcription of code-switched Indic languages.
- **Deep Analysis:** Gemini 1.5 Flash is used for structured context extraction, ensuring strict adherence to the required JSON response format and business categories.
- **Vector Search:** Every transcript is indexed into a ChromaDB collection for long-term intelligence and semantic retrieval.

## Tech Stack
- **Framework:** FastAPI (Python 3.12+)
- **LLM/AI:** Google Gemini 1.5 Flash (Analysis), Groq Whisper-v3 (STT)
- **Vector Store:** ChromaDB

## Setup Instructions

### 1. Prerequisites
- Python 3.12+ installed.
- API keys for **Groq** and **Google Gemini**.

### 2. Configure Environment
1. **Clone the Repository:**
   ```bash
   git clone <repository-url>
   cd <repository-name>
   ```
2. **Set Up Python environment:**
   ```bash
   python -m venv venv
   .\venv\Scripts\activate  # Windows
   # or source venv/bin/activate on Mac/Linux
   ```
3. **Configure .env:**
   Create a `.env` file from the example:
   ```bash
   cp .env.example .env
   ```
   Fill in your `GROQ_API_KEY`, `GEMINI_API_KEY`, and `X_API_KEY`.

4. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

5. **Start the API:**
   ```bash
   python -m src.main
   ```
   The API will be available at `http://localhost:8000`.

## Deployment & Hosting 🚀

### Local Tunnel (Ngrok)
To provide a public URL for evaluation:
1. Run the API locally: `python -m src.main`
2. In a new terminal: `ngrok http 8000`
3. Share the provided public `forwarding` URL.

## API Usage

### Endpoint: `POST /api/call-analytics`
**Header:** `x-api-key: sk_track3_987654321`

**Request Body:**
```json
{
  "language": "Tamil",
  "audioFormat": "mp3",
  "audioBase64": "..."
}
```

**Response Example:**
```json
{
  "status": "success",
  "language": "Tamil",
  "transcript": "...",
  "summary": "...",
  "sop_validation": {
    "greeting": true,
    "identification": true,
    "problemStatement": true,
    "solutionOffering": true,
    "closing": true,
    "complianceScore": 1.0,
    "adherenceStatus": "FOLLOWED",
    "explanation": "..."
  },
  "analytics": {
    "paymentPreference": "EMI",
    "rejectionReason": "NONE",
    "sentiment": "Positive"
  },
  "keywords": ["...", "..."]
}
```

## Verification
Use the provided `test_api.py` script to verify your endpoint with sample audio once it's up and running.
