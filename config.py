import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # OpenAI Configuration
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    # Vector Database Configuration
    VECTOR_DB_PATH = "vector_db"
    CHROMA_COLLECTION_NAME = "healthcare_documents"
    
    # Model Configuration
    EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
    LLM_MODEL = "gpt-3.5-turbo"
    TEMPERATURE = 0.1
    MAX_TOKENS = 1000
    
    # RAG Configuration
    CHUNK_SIZE = 1000
    CHUNK_OVERLAP = 200
    TOP_K_RESULTS = 5
    
    # Data Configuration
    DATA_DIR = "data"
    SUPPORTED_FORMATS = [".pdf", ".txt", ".docx", ".csv", ".xlsx"]
    
    # Chat Configuration
    MAX_CHAT_HISTORY = 10
    SYSTEM_PROMPT = """You are a helpful healthcare assistant. You can help with:
    - General health information and guidance
    - Medication information
    - Symptom checking and basic health advice
    - Healthcare facility information
    - Medical procedure explanations
    
    IMPORTANT DISCLAIMERS:
    - This is not a substitute for professional medical advice
    - Always consult with qualified healthcare professionals for medical decisions
    - In case of emergency, contact emergency services immediately
    - Do not provide specific medical diagnoses or treatment recommendations
    
    Please provide helpful, accurate information while maintaining appropriate medical disclaimers."""
