import chromadb
import google.generativeai as genai
from src.config import settings

# Initialize ChromaDB client
print("📦 Connecting to Vector Database (ChromaDB)...")
client = chromadb.PersistentClient(path=settings.DATABASE_PATH)

# Using Gemini Cloud Embeddings (much lighter for your RAM!)
print("🧠 Using Gemini Cloud Embeddings...")

class GeminiEmbeddingFunction:
    def __call__(self, input: list[str]) -> list[list[float]]:
        genai.configure(api_key=settings.GEMINI_API_KEY)
        model = 'models/text-embedding-004'
        title = "Call Transcript"
        # Gemini embedding API
        embeddings = genai.embed_content(model=model,
                                        content=input,
                                        task_type="retrieval_document",
                                        title=title)
        return embeddings['embedding']
        
    def name(self) -> str:
        return "gemini_cloud_embeddings"

embedding_function = GeminiEmbeddingFunction()
print("✅ Vector Store Ready (using Cloud AI).")

collection = client.get_or_create_collection(
    name="call_transcripts",
    embedding_function=embedding_function
)

def index_transcript(call_id: str, transcript: str, metadata: dict):
    """Indexes a transcript in ChromaDB."""
    collection.add(
        documents=[transcript],
        metadatas=[metadata],
        ids=[call_id]
    )

def search_transcripts(query: str, n_results: int = 5):
    """Searches for similar transcripts."""
    results = collection.query(
        query_texts=[query],
        n_results=n_results
    )
    return results
