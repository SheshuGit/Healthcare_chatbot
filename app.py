import streamlit as st
import os
import json
from datetime import datetime
from typing import List, Dict, Any
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from config import Config
from data_processor import DataProcessor
from vector_store import HealthcareVectorStore
from rag_system import HealthcareRAGSystem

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

class HealthcareChatbotApp:
    def __init__(self):
        self.config = Config()
        self.initialize_session_state()
        
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'chat_history' not in st.session_state:
            st.session_state.chat_history = []
        if 'rag_system' not in st.session_state:
            st.session_state.rag_system = None
        if 'vector_store' not in st.session_state:
            st.session_state.vector_store = None
        if 'data_processor' not in st.session_state:
            st.session_state.data_processor = None
        if 'system_initialized' not in st.session_state:
            st.session_state.system_initialized = False
        if 'uploaded_files' not in st.session_state:
            st.session_state.uploaded_files = []
    
    def initialize_system(self):
        """Initialize the RAG system and components"""
        try:
            with st.spinner("Initializing Healthcare RAG System..."):
                # Initialize components
                st.session_state.data_processor = DataProcessor()
                st.session_state.vector_store = HealthcareVectorStore()
                st.session_state.rag_system = HealthcareRAGSystem()
                st.session_state.system_initialized = True
                
            st.success("✅ System initialized successfully!")
            return True
        except Exception as e:
            st.error(f"❌ Error initializing system: {str(e)}")
            return False
    
    def render_header(self):
        """Render the main header"""
        st.markdown("""
        <div class="main-header">
            <h1>🏥 Healthcare Management Chatbot</h1>
            <p>AI-Powered Medical Information Assistant with RAG Technology</p>
        </div>
        """, unsafe_allow_html=True)
    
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
                
                # System status
                if st.button("📊 System Status"):
                    status = st.session_state.rag_system.get_system_status()
                    st.json(status)
                
                # Clear chat history
                if st.button("🗑️ Clear Chat History"):
                    st.session_state.chat_history = []
                    st.rerun()
            
            st.markdown("---")
            
            # Data management
            st.markdown("## 📁 Data Management")
            
            # Create sample datasets
            if st.button("📋 Create Sample Datasets"):
                with st.spinner("Creating sample datasets..."):
                    st.session_state.data_processor.create_sample_datasets()
                    st.success("Sample datasets created!")
            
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
            
            # Load existing data
            if st.button("📂 Load Data Directory"):
                self.load_data_directory()
            
            st.markdown("---")
            
            # Chat statistics
            st.markdown("## 📈 Chat Statistics")
            self.render_chat_stats()
    
    def process_uploaded_files(self, uploaded_files):
        """Process uploaded files and add to vector store"""
        try:
            with st.spinner("Processing uploaded files..."):
                # Save uploaded files temporarily
                temp_dir = "temp_uploads"
                os.makedirs(temp_dir, exist_ok=True)
                
                processed_docs = []
                for uploaded_file in uploaded_files:
                    # Save file
                    file_path = os.path.join(temp_dir, uploaded_file.name)
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    
                    # Process file
                    doc = st.session_state.data_processor.process_file(file_path)
                    if doc:
                        processed_docs.append(doc)
                
                # Add to vector store
                if processed_docs:
                    success = st.session_state.vector_store.add_documents(processed_docs)
                    if success:
                        st.success(f"✅ Processed and indexed {len(processed_docs)} files!")
                    else:
                        st.error("❌ Failed to index documents")
                
                # Clean up temp files
                import shutil
                shutil.rmtree(temp_dir, ignore_errors=True)
                
        except Exception as e:
            st.error(f"❌ Error processing files: {str(e)}")
    
    def load_data_directory(self):
        """Load data from the data directory"""
        try:
            with st.spinner("Loading data from directory..."):
                processed_docs = st.session_state.data_processor.process_directory(self.config.DATA_DIR)
                
                if processed_docs:
                    success = st.session_state.vector_store.add_documents(processed_docs)
                    if success:
                        st.success(f"✅ Loaded and indexed {len(processed_docs)} documents!")
                    else:
                        st.error("❌ Failed to index documents")
                else:
                    st.warning("⚠️ No documents found in data directory")
                    
        except Exception as e:
            st.error(f"❌ Error loading data: {str(e)}")
    
    def render_chat_stats(self):
        """Render chat statistics"""
        if st.session_state.chat_history:
            total_messages = len(st.session_state.chat_history)
            emergency_count = sum(1 for msg in st.session_state.chat_history if msg.get('is_emergency', False))
            
            col1, col2 = st.columns(2)
            with col1:
                st.metric("Total Messages", total_messages)
            with col2:
                st.metric("Emergency Alerts", emergency_count)
        else:
            st.info("No chat history yet")
    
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
                    result = st.session_state.rag_system.process_query(user_input)
                
                # Add bot response to history
                st.session_state.chat_history.append({
                    'type': 'bot',
                    'content': result['response'],
                    'is_emergency': result['is_emergency'],
                    'sources_used': result['sources_used'],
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
                    
                    # Show sources if available
                    if message.get('sources_used', 0) > 0:
                        with st.expander(f"📚 Sources Used ({message['sources_used']})"):
                            st.info("Response generated using relevant medical documents from the knowledge base.")
    
    def render_dashboard(self):
        """Render the analytics dashboard"""
        st.markdown("## 📊 Analytics Dashboard")
        
        if not st.session_state.system_initialized:
            st.warning("Please initialize the system first to view analytics.")
            return
        
        # System metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.markdown('<div class="metric-card"><h3>📚</h3><h4>Documents</h4><p>Loaded in system</p></div>', unsafe_allow_html=True)
        
        with col2:
            st.markdown('<div class="metric-card"><h3>💬</h3><h4>Messages</h4><p>Total conversations</p></div>', unsafe_allow_html=True)
        
        with col3:
            st.markdown('<div class="metric-card"><h3>🚨</h3><h4>Emergencies</h4><p>Detected alerts</p></div>', unsafe_allow_html=True)
        
        with col4:
            st.markdown('<div class="metric-card"><h3>🎯</h3><h4>Accuracy</h4><p>Response quality</p></div>', unsafe_allow_html=True)
        
        # Chat analytics
        if st.session_state.chat_history:
            self.render_chat_analytics()
    
    def render_chat_analytics(self):
        """Render chat analytics charts"""
        st.markdown("### 📈 Chat Analytics")
        
        # Prepare data
        messages = st.session_state.chat_history
        user_messages = [msg for msg in messages if msg['type'] == 'user']
        
        if user_messages:
            # Message frequency over time
            timestamps = [msg['timestamp'] for msg in user_messages]
            df = pd.DataFrame({'timestamp': timestamps})
            df['date'] = df['timestamp'].dt.date
            daily_counts = df.groupby('date').size().reset_index(name='count')
            
            fig = px.line(daily_counts, x='date', y='count', title='Daily Message Count')
            st.plotly_chart(fig, use_container_width=True)
            
            # Emergency detection
            emergency_messages = [msg for msg in messages if msg.get('is_emergency', False)]
            if emergency_messages:
                st.warning(f"⚠️ {len(emergency_messages)} emergency situations detected in chat history")
    
    def render_help_section(self):
        """Render help and documentation section"""
        with st.expander("❓ Help & Documentation"):
            st.markdown("""
            ### How to Use the Healthcare Chatbot
            
            **1. System Initialization**
            - Click "Initialize System" in the sidebar to start the RAG system
            - The system will load the vector database and prepare for queries
            
            **2. Data Management**
            - Upload your own healthcare documents (PDF, TXT, DOCX, CSV, XLSX)
            - Or use the sample datasets provided
            - Documents are automatically processed and indexed for search
            
            **3. Chat Interface**
            - Ask questions about medical conditions, medications, procedures
            - The system will retrieve relevant information and provide answers
            - Emergency situations are automatically detected
            
            **4. Features**
            - **RAG Technology**: Retrieves relevant documents for accurate answers
            - **Emergency Detection**: Automatically identifies urgent medical situations
            - **Source Attribution**: Shows which documents were used for answers
            - **Medical Disclaimers**: Includes appropriate safety warnings
            
            ### Example Questions
            - "What are the symptoms of diabetes?"
            - "How does metformin work?"
            - "What should I do if someone is having a heart attack?"
            - "Tell me about blood pressure medications"
            - "What are the side effects of ibuprofen?"
            
            ### Important Disclaimers
            - This chatbot provides general health information only
            - It is not a substitute for professional medical advice
            - Always consult healthcare professionals for medical decisions
            - In emergencies, contact emergency services immediately
            """)
    
    def run(self):
        """Run the main application"""
        self.render_header()
        
        # Create tabs
        tab1, tab2, tab3 = st.tabs(["💬 Chat", "📊 Dashboard", "❓ Help"])
        
        with tab1:
            self.render_chat_interface()
        
        with tab2:
            self.render_dashboard()
        
        with tab3:
            self.render_help_section()
        
        # Render sidebar
        self.render_sidebar()

if __name__ == "__main__":
    app = HealthcareChatbotApp()
    app.run()
