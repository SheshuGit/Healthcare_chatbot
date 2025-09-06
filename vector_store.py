import os
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from typing import List, Dict, Any, Optional
import logging
from config import Config

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class HealthcareVectorStore:
    def __init__(self):
        self.config = Config()
        self.embedding_model = SentenceTransformer(self.config.EMBEDDING_MODEL)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=self.config.CHUNK_SIZE,
            chunk_overlap=self.config.CHUNK_OVERLAP,
            length_function=len,
        )
        
        # Initialize ChromaDB
        self.client = chromadb.PersistentClient(
            path=self.config.VECTOR_DB_PATH,
            settings=Settings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        try:
            self.collection = self.client.get_collection(
                name=self.config.CHROMA_COLLECTION_NAME
            )
            logger.info(f"Loaded existing collection: {self.config.CHROMA_COLLECTION_NAME}")
        except:
            self.collection = self.client.create_collection(
                name=self.config.CHROMA_COLLECTION_NAME,
                metadata={"description": "Healthcare documents and datasets"}
            )
            logger.info(f"Created new collection: {self.config.CHROMA_COLLECTION_NAME}")
    
    def create_embeddings(self, texts: List[str]) -> List[List[float]]:
        """Create embeddings for a list of texts"""
        try:
            embeddings = self.embedding_model.encode(texts, convert_to_tensor=False)
            return embeddings.tolist()
        except Exception as e:
            logger.error(f"Error creating embeddings: {str(e)}")
            return []
    
    def chunk_documents(self, documents: List[Dict[str, Any]]) -> List[Document]:
        """Split documents into chunks for better retrieval"""
        chunked_docs = []
        
        for doc in documents:
            try:
                # Create LangChain Document
                langchain_doc = Document(
                    page_content=doc['content'],
                    metadata={
                        'source': doc['metadata']['source'],
                        'file_type': doc['file_type'],
                        'type': doc['metadata'].get('type', 'medical_document')
                    }
                )
                
                # Split into chunks
                chunks = self.text_splitter.split_documents([langchain_doc])
                chunked_docs.extend(chunks)
                
            except Exception as e:
                logger.error(f"Error chunking document {doc.get('file_path', 'unknown')}: {str(e)}")
        
        logger.info(f"Created {len(chunked_docs)} chunks from {len(documents)} documents")
        return chunked_docs
    
    def add_documents(self, documents: List[Dict[str, Any]]) -> bool:
        """Add documents to the vector store"""
        try:
            # Chunk the documents
            chunked_docs = self.chunk_documents(documents)
            
            if not chunked_docs:
                logger.warning("No documents to add after chunking")
                return False
            
            # Prepare data for ChromaDB
            texts = [doc.page_content for doc in chunked_docs]
            metadatas = [doc.metadata for doc in chunked_docs]
            ids = [f"doc_{i}" for i in range(len(chunked_docs))]
            
            # Create embeddings
            embeddings = self.create_embeddings(texts)
            
            if not embeddings:
                logger.error("Failed to create embeddings")
                return False
            
            # Add to ChromaDB
            self.collection.add(
                documents=texts,
                metadatas=metadatas,
                ids=ids,
                embeddings=embeddings
            )
            
            logger.info(f"Successfully added {len(chunked_docs)} document chunks to vector store")
            return True
            
        except Exception as e:
            logger.error(f"Error adding documents to vector store: {str(e)}")
            return False
    
    def search(self, query: str, n_results: int = None) -> List[Dict[str, Any]]:
        """Search for relevant documents using semantic similarity"""
        try:
            if n_results is None:
                n_results = self.config.TOP_K_RESULTS
            
            # Create query embedding
            query_embedding = self.create_embeddings([query])
            if not query_embedding:
                return []
            
            # Search in ChromaDB
            results = self.collection.query(
                query_embeddings=query_embedding,
                n_results=n_results,
                include=['documents', 'metadatas', 'distances']
            )
            
            # Format results
            formatted_results = []
            if results['documents'] and results['documents'][0]:
                for i, doc in enumerate(results['documents'][0]):
                    formatted_results.append({
                        'content': doc,
                        'metadata': results['metadatas'][0][i] if results['metadatas'] else {},
                        'similarity_score': 1 - results['distances'][0][i] if results['distances'] else 0
                    })
            
            logger.info(f"Found {len(formatted_results)} relevant documents for query")
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error searching vector store: {str(e)}")
            return []
    
    def get_collection_info(self) -> Dict[str, Any]:
        """Get information about the collection"""
        try:
            count = self.collection.count()
            return {
                'collection_name': self.config.CHROMA_COLLECTION_NAME,
                'document_count': count,
                'embedding_model': self.config.EMBEDDING_MODEL,
                'chunk_size': self.config.CHUNK_SIZE,
                'chunk_overlap': self.config.CHUNK_OVERLAP
            }
        except Exception as e:
            logger.error(f"Error getting collection info: {str(e)}")
            return {}
    
    def clear_collection(self) -> bool:
        """Clear all documents from the collection"""
        try:
            # Delete the collection and recreate it
            self.client.delete_collection(self.config.CHROMA_COLLECTION_NAME)
            self.collection = self.client.create_collection(
                name=self.config.CHROMA_COLLECTION_NAME,
                metadata={"description": "Healthcare documents and datasets"}
            )
            logger.info("Collection cleared successfully")
            return True
        except Exception as e:
            logger.error(f"Error clearing collection: {str(e)}")
            return False
    
    def update_document(self, doc_id: str, content: str, metadata: Dict[str, Any]) -> bool:
        """Update a specific document in the collection"""
        try:
            # Create embedding for updated content
            embedding = self.create_embeddings([content])
            if not embedding:
                return False
            
            # Update in ChromaDB
            self.collection.update(
                ids=[doc_id],
                documents=[content],
                metadatas=[metadata],
                embeddings=embedding
            )
            
            logger.info(f"Updated document {doc_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error updating document {doc_id}: {str(e)}")
            return False

if __name__ == "__main__":
    # Test the vector store
    vector_store = HealthcareVectorStore()
    print("Vector store initialized successfully")
    print("Collection info:", vector_store.get_collection_info())
