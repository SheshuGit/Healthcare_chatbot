import streamlit as st
import os
import json
from datetime import datetime
from typing import List, Dict, Any
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="Healthcare Management Chatbot",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1f4e79 0%, #2e7d32 100%);
        padding: 1rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .chat-message {
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
        border-left: 4px solid #2e7d32;
    }
    .user-message {
        background-color: #e8f5e8;
        border-left-color: #4caf50;
    }
    .bot-message {
        background-color: #f0f8ff;
        border-left-color: #2196f3;
    }
    .emergency-message {
        background-color: #ffebee;
        border-left-color: #f44336;
        animation: pulse 2s infinite;
    }
    .sidebar-section {
        background-color: #f5f5f5;
        padding: 1rem;
        border-radius: 10px;
        margin: 1rem 0;
    }
    .metric-card {
        background-color: white;
        padding: 1rem;
        border-radius: 10px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        text-align: center;
    }
    @keyframes pulse {
        0% { opacity: 1; }
        50% { opacity: 0.7; }
        100% { opacity: 1; }
    }
</style>
""", unsafe_allow_html=True)

class SimpleHealthcareChatbot:
    def __init__(self):
        self.initialize_session_state()
        
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'system_initialized' not in st.session_state:
            st.session_state.system_initialized = False
        if 'uploaded_files' not in st.session_state:
            st.session_state.uploaded_files = []
        if 'knowledge_base' not in st.session_state:
            st.session_state.knowledge_base = []
    
    def render_header(self):
        """Render the main header"""
        st.markdown("""
        <div class="main-header">
            <h1>🏥 Healthcare Management Chatbot</h1>
            <p>AI-Powered Medical Information Assistant</p>
        </div>
        """, unsafe_allow_html=True)
    
    def initialize_system(self):
        """Initialize the system"""
        try:
            st.session_state.system_initialized = True
            # Automatically create sample data when initializing
            self.create_sample_data()
            st.success("✅ System initialized successfully with sample data!")
            return True
        except Exception as e:
            st.error(f"❌ Error initializing system: {str(e)}")
            return False
    
    def create_sample_data(self):
        """Create sample healthcare data"""
        sample_data = [
            {
                "content": "Lymphocytic Choriomeningitis (LCM) is a viral infection that can cause meningitis and encephalitis. People at risk include those who work with laboratory mice, hamsters, or other rodents, as well as people who live in areas with high rodent populations.",
                "source": "Medical Encyclopedia",
                "type": "disease_info"
            },
            {
                "content": "Diabetes is a chronic condition that affects how your body turns food into energy. Symptoms include increased thirst, frequent urination, extreme fatigue, and blurred vision. Risk factors include family history, obesity, and lack of physical activity.",
                "source": "Diabetes Guide",
                "type": "disease_info"
            },
            {
                "content": "Hypertension (high blood pressure) is a common condition that can lead to serious health problems. Symptoms may include headaches, shortness of breath, and nosebleeds. Risk factors include age, family history, obesity, and high sodium diet.",
                "source": "Cardiology Handbook",
                "type": "disease_info"
            }
        ]
        
        st.session_state.knowledge_base = sample_data
        st.success(f"✅ Added {len(sample_data)} sample documents to knowledge base!")
    
    def process_uploaded_files(self, uploaded_files):
        """Process uploaded files and add to knowledge base"""
        try:
            processed_docs = []
            for uploaded_file in uploaded_files:
                # Read the actual content of the file
                content = self.extract_text_from_file(uploaded_file)
                
                if content:
                    doc = {
                        "content": content,
                        "source": uploaded_file.name,
                        "type": "uploaded_document"
                    }
                    processed_docs.append(doc)
                else:
                    st.warning(f"⚠️ Could not extract text from {uploaded_file.name}")
            
            # Add to knowledge base
            st.session_state.knowledge_base.extend(processed_docs)
            st.success(f"✅ Processed and added {len(processed_docs)} files to knowledge base!")
            
        except Exception as e:
            st.error(f"❌ Error processing files: {str(e)}")
    
    def extract_text_from_file(self, uploaded_file):
        """Extract text content from uploaded file"""
        try:
            file_extension = uploaded_file.name.split('.')[-1].lower()
            
            if file_extension == 'txt':
                # Read text file
                content = str(uploaded_file.read(), "utf-8")
                return content
                
            elif file_extension == 'csv':
                # Read CSV file
                import pandas as pd
                import io
                df = pd.read_csv(io.StringIO(str(uploaded_file.read(), "utf-8")))
                
                # Convert DataFrame to text
                text_content = f"CSV Data from {uploaded_file.name}:\n\n"
                text_content += f"Shape: {df.shape[0]} rows, {df.shape[1]} columns\n\n"
                text_content += "Columns: " + ", ".join(df.columns.tolist()) + "\n\n"
                text_content += "Sample Data:\n"
                text_content += df.head(10).to_string(index=False)
                
                return text_content
                
            elif file_extension in ['pdf']:
                # For PDF files, extract text using PyPDF2
                try:
                    import PyPDF2
                    import io
                    
                    # Reset file pointer
                    uploaded_file.seek(0)
                    pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.read()))
                    
                    text = f"PDF Document: {uploaded_file.name}\n\n"
                    text += f"Number of pages: {len(pdf_reader.pages)}\n\n"
                    
                    for i, page in enumerate(pdf_reader.pages):
                        page_text = page.extract_text()
                        if page_text.strip():
                            text += f"--- Page {i+1} ---\n"
                            text += page_text + "\n\n"
                    
                    if not text.strip():
                        return f"PDF file: {uploaded_file.name}\n\nCould not extract text from this PDF. The PDF might be image-based or encrypted."
                    
                    return text
                    
                except ImportError:
                    return f"PDF file: {uploaded_file.name}\n\nNote: PDF text extraction requires PyPDF2. Please install it with: pip install PyPDF2"
                except Exception as e:
                    return f"PDF file: {uploaded_file.name}\n\nError reading PDF: {str(e)}"
                    
            else:
                # For other file types, try to read as text
                try:
                    content = str(uploaded_file.read(), "utf-8")
                    return content
                except:
                    return f"File: {uploaded_file.name}\n\nCould not extract text content from this file type."
                    
        except Exception as e:
            return f"Error reading file {uploaded_file.name}: {str(e)}"
    
    def search_knowledge_base(self, query):
        """Simple search through knowledge base"""
        if not st.session_state.knowledge_base:
            return []
        
        query_lower = query.lower()
        relevant_docs = []
        
        # Extract key terms from query
        query_terms = query_lower.split()
        
        for doc in st.session_state.knowledge_base:
            content_lower = doc["content"].lower()
            source_lower = doc["source"].lower()
            
            # Check for exact matches first
            if any(term in content_lower for term in query_terms):
                relevant_docs.append(doc)
            # Also check for partial matches
            elif any(term[:4] in content_lower for term in query_terms if len(term) > 4):
                relevant_docs.append(doc)
            # Check source as well
            elif any(term in source_lower for term in query_terms):
                relevant_docs.append(doc)
        
        return relevant_docs[:3]  # Return top 3 matches
    
    def generate_response(self, query, relevant_docs):
        """Generate response based on query and relevant documents"""
        if not relevant_docs:
            return "I don't have specific information about that topic in my knowledge base. Please try asking about general health topics or upload relevant documents."
        
        # Check for emergency keywords
        emergency_keywords = ['heart attack', 'stroke', 'emergency', 'urgent', 'severe pain', 'unconscious']
        if any(keyword in query.lower() for keyword in emergency_keywords):
            return """🚨 MEDICAL EMERGENCY DETECTED 🚨

⚠️ IMPORTANT: This appears to be a medical emergency. Please take the following immediate actions:

1. **CALL EMERGENCY SERVICES IMMEDIATELY** (911 or your local emergency number)
2. **Do not delay** - seek immediate medical attention
3. **Do not drive yourself** to the hospital if possible
4. **Stay calm** and follow emergency operator instructions

This chatbot cannot provide emergency medical care. Please contact emergency services immediately for life-threatening situations."""
        
        # Generate response from relevant documents
        response = f"Based on your question: \"{query}\"\n\n"
        response += "I found some relevant information:\n\n"
        
        for i, doc in enumerate(relevant_docs, 1):
            response += f"**Source {i} ({doc['source']}):**\n"
            response += f"{doc['content'][:300]}...\n\n"
        
        response += """⚠️ **Important Medical Disclaimer:**
This information is for educational purposes only and should not replace professional medical advice. Always consult with qualified healthcare professionals for medical decisions, diagnoses, or treatments.

For personalized medical advice, please schedule an appointment with your healthcare provider."""
        
        return response
    
    def render_sidebar(self):
        """Render the sidebar with system controls"""
        with st.sidebar:
            st.markdown("## 🔧 System Controls")
            
            # System initialization
            if not st.session_state.system_initialized:
                if st.button("🚀 Initialize System", type="primary"):
                    self.initialize_system()
            else:
                st.success("✅ System Ready")
                
                # Clear chat history
                if st.button("🗑️ Clear Chat History"):
                    st.session_state.chat_history = []
                    st.rerun()
            
            st.markdown("---")
            
            # Data management
            st.markdown("## 📁 Data Management")
            
            # Create sample datasets
            if st.button("📋 Create Sample Data"):
                self.create_sample_data()
            
            # File upload
            uploaded_files = st.file_uploader(
                "Upload Healthcare Documents",
                type=['pdf', 'txt', 'docx', 'csv', 'xlsx'],
                accept_multiple_files=True,
                help="Upload medical documents, datasets, or research papers"
            )
            
            if uploaded_files:
                st.session_state.uploaded_files = uploaded_files
                if st.button("📤 Process & Index Files"):
                    self.process_uploaded_files(uploaded_files)
            
            st.markdown("---")
            
            # Knowledge base info
            st.markdown("## 📚 Knowledge Base")
            st.info(f"Documents loaded: {len(st.session_state.knowledge_base)}")
    
    def render_chat_interface(self):
        """Render the main chat interface"""
        st.markdown("## 💬 Chat Interface")
        
        # Chat input
        user_input = st.chat_input("Ask me about healthcare, medications, symptoms, or medical procedures...")
        
        if user_input:
            # Add user message to history
            st.session_state.chat_history.append({
                'type': 'user',
                'content': user_input,
                'timestamp': datetime.now()
            })
            
            # Process query
            if st.session_state.system_initialized:
                with st.spinner("Processing your question..."):
                    # Search knowledge base
                    relevant_docs = self.search_knowledge_base(user_input)
                    
                    # Generate response
                    response = self.generate_response(user_input, relevant_docs)
                
                # Add bot response to history
                st.session_state.chat_history.append({
                    'type': 'bot',
                    'content': response,
                    'is_emergency': '🚨' in response,
                    'timestamp': datetime.now()
                })
            else:
                st.session_state.chat_history.append({
                    'type': 'bot',
                    'content': "Please initialize the system first using the sidebar controls.",
                    'timestamp': datetime.now()
                })
            
            st.rerun()
        
        # Display chat history
        self.render_chat_history()
    
    def render_chat_history(self):
        """Render the chat history"""
        if not st.session_state.chat_history:
            st.info("👋 Welcome! I'm your healthcare assistant. Ask me anything about medical conditions, medications, procedures, or general health information.")
            return
        
        # Display messages
        for i, message in enumerate(st.session_state.chat_history):
            if message['type'] == 'user':
                with st.chat_message("user"):
                    st.write(message['content'])
            else:
                with st.chat_message("assistant"):
                    # Check if it's an emergency
                    if message.get('is_emergency', False):
                        st.markdown(f'<div class="emergency-message">{message["content"]}</div>', unsafe_allow_html=True)
                    else:
                        st.write(message['content'])
    
    def run(self):
        """Run the main application"""
        self.render_header()
        
        # Create tabs
        tab1, tab2 = st.tabs(["💬 Chat", "❓ Help"])
        
        with tab1:
            self.render_chat_interface()
        
        with tab2:
            st.markdown("""
            ### How to Use the Healthcare Chatbot
            
            **1. System Initialization**
            - Click "Initialize System" in the sidebar to start the system
            
            **2. Data Management**
            - Click "Create Sample Data" to add sample healthcare information
            - Or upload your own healthcare documents
            
            **3. Chat Interface**
            - Ask questions about medical conditions, medications, procedures
            - The system will search through the knowledge base and provide answers
            
            **4. Features**
            - **Emergency Detection**: Automatically identifies urgent medical situations
            - **Medical Disclaimers**: Includes appropriate safety warnings
            - **Knowledge Base**: Stores and searches through uploaded documents
            
            ### Example Questions
            - "Who is at risk for Lymphocytic Choriomeningitis?"
            - "What are the symptoms of diabetes?"
            - "Tell me about hypertension"
            
            ### Important Disclaimers
            - This chatbot provides general health information only
            - It is not a substitute for professional medical advice
            - Always consult healthcare professionals for medical decisions
            - In emergencies, contact emergency services immediately
            """)
        
        # Render sidebar
        self.render_sidebar()

if __name__ == "__main__":
    app = SimpleHealthcareChatbot()
    app.run()
