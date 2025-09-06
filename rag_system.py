import os
from typing import List, Dict, Any, Optional
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
import logging
from config import Config
from vector_store import HealthcareVectorStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HealthcareRAGSystem:
    def __init__(self):
        self.config = Config()
        self.vector_store = HealthcareVectorStore()
        
        # Initialize LLM
        if self.config.OPENAI_API_KEY:
            self.llm = ChatOpenAI(
                model_name=self.config.LLM_MODEL,
                temperature=self.config.TEMPERATURE,
                max_tokens=self.config.MAX_TOKENS,
                openai_api_key=self.config.OPENAI_API_KEY
            )
        else:
            logger.warning("OpenAI API key not found. Using mock responses.")
            self.llm = None
        
        # Create prompt templates
        self._create_prompt_templates()
    
    def _create_prompt_templates(self):
        """Create prompt templates for different types of healthcare queries"""
        
        # Main system prompt
        self.system_prompt = SystemMessagePromptTemplate.from_template(
            """You are a helpful healthcare assistant with access to a comprehensive medical knowledge base. 
            Your role is to provide accurate, helpful information while maintaining appropriate medical disclaimers.
            
            IMPORTANT GUIDELINES:
            1. Always provide evidence-based information from the retrieved documents
            2. Include appropriate medical disclaimers in your responses
            3. Never provide specific medical diagnoses or treatment recommendations
            4. Encourage users to consult healthcare professionals for medical decisions
            5. For emergencies, always direct users to contact emergency services
            
            Use the following context from medical documents to answer the user's question:
            
            Context: {context}
            
            Based on this context and your medical knowledge, provide a helpful and accurate response."""
        )
        
        # Human message template
        self.human_prompt = HumanMessagePromptTemplate.from_template(
            "User Question: {question}"
        )
        
        # Create the chat prompt template
        self.chat_prompt = ChatPromptTemplate.from_messages([
            self.system_prompt,
            self.human_prompt
        ])
        
        # Emergency detection prompt
        self.emergency_prompt = """EMERGENCY DETECTION: Analyze the following user query for emergency medical situations.
        
        Emergency keywords: heart attack, stroke, severe bleeding, unconscious, difficulty breathing, chest pain, severe allergic reaction, choking, overdose, suicide
        
        User query: {query}
        
        Respond with "EMERGENCY" if this is a medical emergency, otherwise respond with "NON_EMERGENCY"."""
        
        # Symptom analysis prompt
        self.symptom_prompt = """SYMPTOM ANALYSIS: Analyze the following symptoms and provide general guidance.
        
        User symptoms: {symptoms}
        
        Provide:
        1. Possible conditions (general categories only)
        2. When to seek immediate medical attention
        3. General self-care recommendations
        4. Important disclaimers"""
    
    def detect_emergency(self, query: str) -> bool:
        """Detect if the query indicates a medical emergency"""
        emergency_keywords = [
            'heart attack', 'stroke', 'severe bleeding', 'unconscious', 
            'difficulty breathing', 'chest pain', 'severe allergic reaction',
            'choking', 'overdose', 'suicide', 'emergency', 'urgent',
            'can\'t breathe', 'severe pain', 'life threatening'
        ]
        
        query_lower = query.lower()
        return any(keyword in query_lower for keyword in emergency_keywords)
    
    def retrieve_relevant_documents(self, query: str, n_results: int = None) -> List[Dict[str, Any]]:
        """Retrieve relevant documents from the vector store"""
        try:
            # Enhance query for better retrieval
            enhanced_query = self._enhance_query(query)
            
            # Search vector store
            results = self.vector_store.search(enhanced_query, n_results)
            
            # Filter and rank results
            filtered_results = self._filter_results(results, query)
            
            return filtered_results
            
        except Exception as e:
            logger.error(f"Error retrieving documents: {str(e)}")
            return []
    
    def _enhance_query(self, query: str) -> str:
        """Enhance the query for better retrieval"""
        # Add medical context to the query
        medical_context = "medical healthcare health condition symptom treatment medication procedure"
        enhanced_query = f"{query} {medical_context}"
        return enhanced_query
    
    def _filter_results(self, results: List[Dict[str, Any]], query: str) -> List[Dict[str, Any]]:
        """Filter and rank search results"""
        if not results:
            return results
        
        # Filter by similarity threshold (cosine distance, so lower is better)
        min_similarity = -0.8
        filtered_results = [
            result for result in results 
            if result.get('similarity_score', 0) >= min_similarity
        ]
        
        # Sort by similarity score
        filtered_results.sort(key=lambda x: x.get('similarity_score', 0), reverse=True)
        
        return filtered_results
    
    def generate_response(self, query: str, context_docs: List[Dict[str, Any]]) -> str:
        """Generate response using RAG"""
        try:
            # Check for emergency
            if self.detect_emergency(query):
                return self._generate_emergency_response(query)
            
            # Prepare context
            context = self._prepare_context(context_docs)
            
            if not self.llm:
                return self._generate_mock_response(query, context)
            
            # Generate response using LLM
            messages = self.chat_prompt.format_messages(
                context=context,
                question=query
            )
            
            response = self.llm(messages)
            return response.content
            
        except Exception as e:
            logger.error(f"Error generating response: {str(e)}")
            return self._generate_error_response()
    
    def _prepare_context(self, context_docs: List[Dict[str, Any]]) -> str:
        """Prepare context from retrieved documents"""
        if not context_docs:
            return "No relevant medical information found in the knowledge base."
        
        context_parts = []
        for i, doc in enumerate(context_docs[:5]):  # Increased to 5 for better context
            source = doc.get('metadata', {}).get('source', 'Unknown source')
            content = doc.get('content', '')
            similarity = doc.get('similarity_score', 0)
            doc_type = doc.get('metadata', {}).get('type', 'medical_document')
            
            # Organize context by document type for better understanding
            if doc_type == 'medical_qa_database':
                context_parts.append(
                    f"Medical Q&A Knowledge Base ({source}):\n{content}\n"
                )
            elif doc_type == 'disease_symptom_database':
                context_parts.append(
                    f"Disease-Symptom Relationships ({source}):\n{content}\n"
                )
            elif doc_type == 'symptom_description_database':
                context_parts.append(
                    f"Symptom Descriptions ({source}):\n{content}\n"
                )
            elif doc_type == 'disease_precaution_database':
                context_parts.append(
                    f"Disease Precautions ({source}):\n{content}\n"
                )
            elif doc_type == 'symptom_severity_database':
                context_parts.append(
                    f"Symptom Severity Information ({source}):\n{content}\n"
                )
            else:
                context_parts.append(
                    f"Medical Information ({source}):\n{content}\n"
                )
        
        return "\n".join(context_parts)
    
    def _generate_emergency_response(self, query: str) -> str:
        """Generate emergency response"""
        return f"""🚨 MEDICAL EMERGENCY DETECTED 🚨

Based on your query: "{query}"

⚠️ IMPORTANT: This appears to be a medical emergency. Please take the following immediate actions:

1. **CALL EMERGENCY SERVICES IMMEDIATELY** (911 or your local emergency number)
2. **Do not delay** - seek immediate medical attention
3. **Do not drive yourself** to the hospital if possible
4. **Stay calm** and follow emergency operator instructions

This chatbot cannot provide emergency medical care. Please contact emergency services immediately for life-threatening situations.

For non-emergency medical questions, please consult with a healthcare professional."""
    
    def _generate_mock_response(self, query: str, context: str) -> str:
        """Generate mock response when LLM is not available"""
        # Check if context contains Q&A format
        if "Q1:" in context and "A1:" in context:
            # Extract the most relevant answer from Q&A format
            lines = context.split('\n')
            answer_found = False
            relevant_answer = ""
            
            for line in lines:
                if line.startswith('A') and ':' in line:
                    answer_content = line.split(':', 1)[1].strip()
                    if answer_content and len(answer_content) > 20:  # Ensure it's a substantial answer
                        relevant_answer = answer_content
                        answer_found = True
                        break
            
            if answer_found:
                return f"""Based on your question about "{query}", here's what I found:

{relevant_answer}

⚠️ **Important Medical Disclaimer:**
This information is for educational purposes only and should not replace professional medical advice. Always consult with qualified healthcare professionals for medical decisions, diagnoses, or treatments.

For personalized medical advice, please schedule an appointment with your healthcare provider."""
        
        # Check if context contains interconnected medical data
        if any(keyword in context.lower() for keyword in ['disease-symptom', 'symptom descriptions', 'precautions', 'severity']):
            # Extract relevant interconnected information
            lines = context.split('\n')
            relevant_info = []
            
            for line in lines:
                if any(keyword in line.lower() for keyword in ['disease', 'symptom', 'precaution', 'severity', 'description']):
                    if len(line.strip()) > 10:  # Ensure it's substantial content
                        relevant_info.append(line.strip())
                        if len(relevant_info) >= 5:  # Limit to 5 most relevant pieces
                            break
            
            if relevant_info:
                info_text = '\n'.join(relevant_info[:3])  # Show top 3 most relevant
                return f"""Based on your question about "{query}", here's the relevant medical information I found:

{info_text}

⚠️ **Important Medical Disclaimer:**
This information is for educational purposes only and should not replace professional medical advice. Always consult with qualified healthcare professionals for medical decisions, diagnoses, or treatments.

For personalized medical advice, please schedule an appointment with your healthcare provider."""
        
        # Fallback to original format for other content
        return f"""Based on your question: "{query}"

I found some relevant information in our medical knowledge base:

{context[:500]}...

⚠️ **Important Medical Disclaimer:**
This information is for educational purposes only and should not replace professional medical advice. Always consult with qualified healthcare professionals for medical decisions, diagnoses, or treatments.

For personalized medical advice, please schedule an appointment with your healthcare provider."""
    
    def _generate_error_response(self) -> str:
        """Generate error response"""
        return """I apologize, but I'm experiencing technical difficulties. 

Please try rephrasing your question or contact a healthcare professional directly for medical advice.

⚠️ **Important:** For medical emergencies, please call emergency services immediately."""
    
    def process_query(self, query: str) -> Dict[str, Any]:
        """Process a complete query through the RAG system"""
        try:
            # Retrieve relevant documents
            context_docs = self.retrieve_relevant_documents(query)
            
            # Generate response
            response = self.generate_response(query, context_docs)
            
            # Prepare result
            result = {
                'query': query,
                'response': response,
                'is_emergency': self.detect_emergency(query),
                'sources_used': len(context_docs),
                'context_documents': [
                    {
                        'source': doc.get('metadata', {}).get('source', 'Unknown'),
                        'similarity_score': doc.get('similarity_score', 0),
                        'content_preview': doc.get('content', '')[:200] + '...'
                    }
                    for doc in context_docs[:3]
                ]
            }
            
            return result
            
        except Exception as e:
            logger.error(f"Error processing query: {str(e)}")
            return {
                'query': query,
                'response': self._generate_error_response(),
                'is_emergency': False,
                'sources_used': 0,
                'context_documents': [],
                'error': str(e)
            }
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get system status and statistics"""
        try:
            collection_info = self.vector_store.get_collection_info()
            return {
                'vector_store_status': 'active' if collection_info else 'inactive',
                'llm_status': 'active' if self.llm else 'inactive (no API key)',
                'collection_info': collection_info,
                'config': {
                    'embedding_model': self.config.EMBEDDING_MODEL,
                    'llm_model': self.config.LLM_MODEL,
                    'chunk_size': self.config.CHUNK_SIZE,
                    'top_k_results': self.config.TOP_K_RESULTS
                }
            }
        except Exception as e:
            logger.error(f"Error getting system status: {str(e)}")
            return {'error': str(e)}

if __name__ == "__main__":
    # Test the RAG system
    rag_system = HealthcareRAGSystem()
    print("RAG system initialized successfully")
    print("System status:", rag_system.get_system_status())
