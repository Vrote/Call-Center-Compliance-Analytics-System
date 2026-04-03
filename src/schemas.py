from pydantic import BaseModel, Field
from typing import List, Optional

class SOPValidation(BaseModel):
    greeting: bool
    identification: bool
    problemStatement: bool
    solutionOffering: bool
    closing: bool
    complianceScore: float
    adherenceStatus: str # FOLLOWED or NOT_FOLLOWED
    explanation: str

class Analytics(BaseModel):
    paymentPreference: str # EMI, FULL_PAYMENT, PARTIAL_PAYMENT, DOWN_PAYMENT
    rejectionReason: str # HIGH_INTEREST, BUDGET_CONSTRAINTS, ALREADY_PAID, NOT_INTERESTED, NONE
    sentiment: str # Positive, Negative, Neutral

class TranscriptionRequest(BaseModel):
    language: str
    audioFormat: str
    audioBase64: str

class TranscriptionResponse(BaseModel):
    status: str
    language: str
    transcript: str
    summary: str
    sop_validation: SOPValidation
    analytics: Analytics
    keywords: List[str]
