# Healthcare Management Chatbot with RAG

A comprehensive healthcare management chatbot system built with Retrieval-Augmented Generation (RAG) technology. This system can process multiple healthcare datasets and provide intelligent responses to medical queries while maintaining appropriate safety disclaimers.

## 🏥 Features

- **RAG-Powered Responses**: Uses vector embeddings and semantic search for accurate information retrieval
- **Multi-Format Support**: Processes PDF, TXT, DOCX, CSV, and XLSX files
- **Emergency Detection**: Automatically identifies urgent medical situations
- **Interactive Web Interface**: Built with Streamlit for easy use
- **Source Attribution**: Shows which documents were used for answers
- **Medical Safety**: Includes appropriate disclaimers and safety warnings
- **Analytics Dashboard**: Tracks usage and system performance

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key (optional, for enhanced LLM responses)

### Installation

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables** (optional):
   ```bash
   # Copy the example environment file
   cp env_example.txt .env
   
   # Edit .env and add your OpenAI API key
   OPENAI_API_KEY=your_openai_api_key_here
   ```

4. **Run the application**:
   ```bash
   streamlit run app.py
   ```

5. **Open your browser** and navigate to `http://localhost:8501`

## 📁 Project Structure

```
healthcare-chatbot/
├── app.py                 # Main Streamlit application
├── config.py             # Configuration settings
├── data_processor.py     # Data preprocessing pipeline
├── vector_store.py       # Vector database and embeddings
├── rag_system.py         # RAG retrieval and generation
├── requirements.txt      # Python dependencies
├── env_example.txt       # Environment variables example
├── README.md            # This file
└── data/                # Directory for healthcare datasets
```

## 🔧 Usage

### 1. System Initialization

- Click "Initialize System" in the sidebar
- The system will set up the vector database and prepare for queries

### 2. Data Management

**Option A: Use Sample Data**
- Click "Create Sample Datasets" to generate 5 sample healthcare datasets:
  - Medical conditions and symptoms
  - Medications and dosages
  - Healthcare facilities
  - Medical procedures
  - Emergency protocols

**Option B: Upload Your Own Data**
- Use the file uploader to add your own healthcare documents
- Supported formats: PDF, TXT, DOCX, CSV, XLSX
- Click "Process & Index Files" to add them to the knowledge base

**Option C: Load from Directory**
- Place your healthcare files in the `data/` directory
- Click "Load Data Directory" to process all files

### 3. Chat Interface

Ask questions about:
- Medical conditions and symptoms
- Medications and treatments
- Healthcare procedures
- Emergency situations
- General health information

### Example Questions

- "What are the symptoms of diabetes?"
- "How does metformin work?"
- "What should I do if someone is having a heart attack?"
- "Tell me about blood pressure medications"
- "What are the side effects of ibuprofen?"

## 🛡️ Safety Features

### Emergency Detection

The system automatically detects emergency keywords and provides immediate guidance:
- Heart attack, stroke, severe bleeding
- Difficulty breathing, unconsciousness
- Severe allergic reactions, choking
- Overdose, suicide ideation

### Medical Disclaimers

Every response includes appropriate disclaimers:
- Information is for educational purposes only
- Not a substitute for professional medical advice
- Always consult healthcare professionals
- Emergency situations require immediate medical attention

## 📊 Analytics Dashboard

The dashboard provides insights into:
- System performance metrics
- Chat statistics and trends
- Emergency detection alerts
- Document usage patterns

## 🔧 Configuration

Key settings in `config.py`:

```python
# Model Configuration
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
LLM_MODEL = "gpt-3.5-turbo"
TEMPERATURE = 0.1

# RAG Configuration
CHUNK_SIZE = 1000
CHUNK_OVERLAP = 200
TOP_K_RESULTS = 5
```

## 🚨 Important Disclaimers

**This chatbot is designed for educational and informational purposes only:**

- ❌ **NOT** a substitute for professional medical advice
- ❌ **NOT** for emergency medical situations
- ❌ **NOT** for diagnosing or treating medical conditions
- ✅ **IS** for general health information and education
- ✅ **IS** designed to encourage consultation with healthcare professionals

**For medical emergencies, always contact emergency services immediately.**

## 🔍 Technical Details

### RAG Architecture

1. **Document Processing**: Files are parsed and chunked into manageable pieces
2. **Embedding Generation**: Text chunks are converted to vector embeddings
3. **Vector Storage**: Embeddings are stored in ChromaDB for fast retrieval
4. **Query Processing**: User queries are embedded and matched against stored vectors
5. **Response Generation**: Relevant context is retrieved and used to generate responses

### Technologies Used

- **Streamlit**: Web interface
- **LangChain**: LLM framework and document processing
- **ChromaDB**: Vector database
- **Sentence Transformers**: Text embeddings
- **OpenAI GPT**: Language model (optional)
- **Pandas**: Data processing
- **Plotly**: Analytics visualization

## 🤝 Contributing

This is a demonstration project. For production use, consider:
- Adding more robust error handling
- Implementing user authentication
- Adding audit logging
- Enhancing security measures
- Integrating with medical databases

## 📄 License

This project is for educational purposes. Please ensure compliance with healthcare regulations and data privacy laws in your jurisdiction.

## 🆘 Support

For technical issues:
1. Check that all dependencies are installed correctly
2. Ensure Python 3.8+ is being used
3. Verify file permissions for data directory
4. Check console logs for error messages

For medical questions, please consult qualified healthcare professionals.
