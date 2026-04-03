import os
import json
import google.generativeai as genai
from groq import Groq
from typing import Dict, Any
from src.config import settings

# Configure Gemini
if settings.GEMINI_API_KEY:
    genai.configure(api_key=settings.GEMINI_API_KEY)
    gemini_model = genai.GenerativeModel('gemini-1.5-flash')

# Configure Groq
if settings.GROQ_API_KEY:
    groq_client = Groq(api_key=settings.GROQ_API_KEY)

SOP_PROMPT = """
You are a call center compliance auditor. Analyze the following transcript of a call in {language} (could be Hinglish or Tanglish code-switched).

Transcript:
{transcript}

Analyze the call according to the following 5 SOP steps:
1. greeting: Did the agent greet the customer at the start? (Namaste, Hello, Vanakkam, etc.)
2. identification: Did the agent identify themselves AND the company (specifically 'Guvi', 'HCL', or 'IIT Research')? 
   *Note: In Tamil, they might say "Guvi-yil irundhu" (from Guvi) or mention their name like "Kalisila" or "Priya". Look for these.*
3. problemStatement: Did the agent explain the reason for the call (data science course inquiry, EMI, etc.)?
4. solutionOffering: Did the agent offer a solution, course details, payment plans (EMI), or salary packages?
5. closing: Was there a clear closing statement? (e.g., "Thank you", "Nandri", "Goodbye", "All the best", or even just an "Okay then" at the very end).

Categorize the following strictly using ONLY these allowed values:
- language: The primary language of the call (Tamil/Hindi).
- paymentPreference: EMI, FULL_PAYMENT, PARTIAL_PAYMENT, DOWN_PAYMENT. (Use NONE if no intent)
- rejectionReason: HIGH_INTEREST, BUDGET_CONSTRAINTS, ALREADY_PAID, NOT_INTERESTED, NONE.
- sentiment: Positive, Negative, Neutral.

Calculate a complianceScore between 0.0 and 1.0 based on the presence of the 5 SOP steps.
Set adherenceStatus to "FOLLOWED" if the score is 0.8 or higher, otherwise "NOT_FOLLOWED".
Provide a short explanation.
Extract a list of 5-10 relevant keywords (including company names and course topics).
Provide a concise 2-3 sentence summary.

Return ONLY a valid JSON object with the following structure:
{{
  "language": "string",
  "summary": "string",
  "sop_validation": {{
    "greeting": boolean,
    "identification": boolean,
    "problemStatement": boolean,
    "solutionOffering": boolean,
    "closing": boolean,
    "complianceScore": float,
    "adherenceStatus": "string",
    "explanation": "string"
  }},
  "analytics": {{
    "paymentPreference": "string",
    "rejectionReason": "string",
    "sentiment": "string"
  }},
  "keywords": ["string", ...]
}}
"""

def analyze_with_gemini(transcript: str, language: str) -> Dict[str, Any]:
    """Analyzes the transcript using Gemini."""
    prompt = SOP_PROMPT.format(language=language, transcript=transcript)
    try:
        response = gemini_model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                temperature=0.1
            )
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"❌ Gemini Error Details: {e}")
        raise e

def analyze_with_groq(transcript: str, language: str) -> Dict[str, Any]:
    """Analyzes the transcript using Groq (Llama-3)."""
    prompt = SOP_PROMPT.format(language=language, transcript=transcript)
    try:
        response = groq_client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.1,
            response_format={"type": "json_object"}
        )
        return json.loads(response.choices[0].message.content)
    except Exception as e:
        print(f"❌ Groq Error Details: {e}")
        raise e

def analyze_transcript(transcript: str, language: str) -> Dict[str, Any]:
    """Analyzes the transcript, preferring Gemini but falling back to Groq."""
    # Try Gemini first if key is present
    if settings.GEMINI_API_KEY:
        try:
            return analyze_with_gemini(transcript, language)
        except Exception as e:
            print(f"Gemini analysis failed, trying Groq fallback: {e}")
            # If Gemini fails, proceed to Groq if key exists
    
    # Try Groq (either as primary or as fallback)
    if settings.GROQ_API_KEY:
        try:
            return analyze_with_groq(transcript, language)
        except Exception as e:
            print(f"Groq analysis also failed: {e}")

    # If everything fails, return error response
    return {
        "language": language,
        "summary": "AI Analysis failed on all providers. Check your API limits and keys.",
            "sop_validation": {
                "greeting": False,
                "identification": False,
                "problemStatement": False,
                "solutionOffering": False,
                "closing": False,
                "complianceScore": 0.0,
                "adherenceStatus": "NOT_FOLLOWED",
                "explanation": "No AI providers (Gemini/Groq) were able to analyze the call. Please check API keys and limits."
            },
            "analytics": {
                "paymentPreference": "NONE",
                "rejectionReason": "NONE",
                "sentiment": "Neutral"
            },
            "keywords": ["error"]
        }
