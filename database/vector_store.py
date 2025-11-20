"""
FAISS Vector Database Manager for storing and retrieving educational materials
"""
import asyncio
import json
import pickle
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
import numpy as np
import faiss
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
import PyPDF2
import aiofiles
from config.settings import settings

class VectorStore:
    """FAISS-based vector store for educational materials"""
    
    def __init__(self):
        self.embeddings = OpenAIEmbeddings(openai_api_key=settings.OPENAI_API_KEY)
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len
        )
        self.index = None
        self.documents = []
        self.metadata = []
        self.index_path = settings.FAISS_INDEX_PATH
        
    async def initialize(self):
        """Initialize the vector store"""
        settings.create_directories()
        await self.load_index()
    
    async def load_index(self):
        """Load existing FAISS index or create new one"""
        index_file = self.index_path / "index.faiss"
        metadata_file = self.index_path / "metadata.json"
        documents_file = self.index_path / "documents.pkl"
        
        if index_file.exists() and metadata_file.exists() and documents_file.exists():
            try:
                # Load FAISS index
                self.index = faiss.read_index(str(index_file))
                
                # Load metadata
                async with aiofiles.open(metadata_file, 'r', encoding='utf-8') as f:
                    content = await f.read()
                    self.metadata = json.loads(content)
                
                # Load documents
                with open(documents_file, 'rb') as f:
                    self.documents = pickle.load(f)
                    
                print(f"Loaded existing index with {len(self.documents)} documents")
            except Exception as e:
                print(f"Error loading index: {e}")
                await self._create_new_index()
        else:
            await self._create_new_index()
    
    async def _create_new_index(self):
        """Create a new FAISS index"""
        self.index = faiss.IndexFlatL2(settings.VECTOR_DIMENSION)
        self.documents = []
        self.metadata = []
        print("Created new FAISS index")
    
    async def save_index(self):
        """Save the FAISS index and metadata"""
        self.index_path.mkdir(parents=True, exist_ok=True)
        
        # Save FAISS index
        faiss.write_index(self.index, str(self.index_path / "index.faiss"))
        
        # Save metadata
        async with aiofiles.open(self.index_path / "metadata.json", 'w', encoding='utf-8') as f:
            await f.write(json.dumps(self.metadata, indent=2, ensure_ascii=False))
        
        # Save documents
        with open(self.index_path / "documents.pkl", 'wb') as f:
            pickle.dump(self.documents, f)
    
    async def add_pdf_document(self, file_path: Path, grade: str, subject: str, 
                              content_type: str, chapter: Optional[str] = None, 
                              topic: Optional[str] = None) -> bool:
        """Add a PDF document to the vector store"""
        try:
            # Extract text from PDF
            text_content = await self._extract_pdf_text(file_path)
            if not text_content.strip():
                print(f"No text content found in {file_path}")
                return False
            
            # Split text into chunks
            chunks = self.text_splitter.split_text(text_content)
            
            # Create documents with metadata
            documents = []
            for i, chunk in enumerate(chunks):
                doc_metadata = {
                    "source": str(file_path),
                    "grade": grade,
                    "subject": subject,
                    "content_type": content_type,
                    "chapter": chapter or "General",
                    "topic": topic or "General",
                    "chunk_id": i,
                    "total_chunks": len(chunks)
                }
                
                documents.append(Document(
                    page_content=chunk,
                    metadata=doc_metadata
                ))
            
            # Generate embeddings
            texts = [doc.page_content for doc in documents]
            embeddings = await asyncio.to_thread(
                self.embeddings.embed_documents, texts
            )
            
            # Add to FAISS index
            embeddings_array = np.array(embeddings).astype('float32')
            self.index.add(embeddings_array)
            
            # Store documents and metadata
            self.documents.extend(documents)
            self.metadata.extend([doc.metadata for doc in documents])
            
            # Save the updated index
            await self.save_index()
            
            print(f"Added {len(documents)} chunks from {file_path.name}")
            return True
            
        except Exception as e:
            print(f"Error adding PDF document {file_path}: {e}")
            return False
    
    async def _extract_pdf_text(self, file_path: Path) -> str:
        """Extract text content from PDF file"""
        try:
            text_content = ""
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    text_content += page.extract_text() + "\n"
            return text_content
        except Exception as e:
            print(f"Error extracting text from PDF {file_path}: {e}")
            return ""
    
    async def search_similar(self, query: str, grade: Optional[str] = None, 
                           subject: Optional[str] = None, k: int = 5) -> List[Dict[str, Any]]:
        """Search for similar documents"""
        try:
            if self.index.ntotal == 0:
                return []
            
            # Generate query embedding
            query_embedding = await asyncio.to_thread(
                self.embeddings.embed_query, query
            )
            query_vector = np.array([query_embedding]).astype('float32')
            
            # Search in FAISS index
            scores, indices = self.index.search(query_vector, min(k * 2, self.index.ntotal))
            
            # Filter results based on metadata
            results = []
            for score, idx in zip(scores[0], indices[0]):
                if idx == -1:  # Invalid index
                    continue
                    
                doc = self.documents[idx]
                metadata = doc.metadata
                
                # Apply filters
                if grade and metadata.get("grade") != grade:
                    continue
                if subject and metadata.get("subject") != subject:
                    continue
                
                results.append({
                    "content": doc.page_content,
                    "metadata": metadata,
                    "score": float(score)
                })
                
                if len(results) >= k:
                    break
            
            return results
            
        except Exception as e:
            print(f"Error searching similar documents: {e}")
            return []
    
    async def get_all_metadata(self) -> List[Dict[str, Any]]:
        """Get all document metadata"""
        return self.metadata.copy()
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get database statistics"""
        stats = {
            "total_documents": len(self.documents),
            "total_chunks": self.index.ntotal if self.index else 0,
            "grades": {},
            "subjects": {},
            "content_types": {}
        }
        
        for metadata in self.metadata:
            grade = metadata.get("grade", "Unknown")
            subject = metadata.get("subject", "Unknown")
            content_type = metadata.get("content_type", "Unknown")
            
            stats["grades"][grade] = stats["grades"].get(grade, 0) + 1
            stats["subjects"][subject] = stats["subjects"].get(subject, 0) + 1
            stats["content_types"][content_type] = stats["content_types"].get(content_type, 0) + 1
        
        return stats

# Global vector store instance
vector_store = VectorStore()
