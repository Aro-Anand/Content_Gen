"""
Vector store service for content indexing
"""

from typing import Dict, List, Any, Optional
from pathlib import Path
from app.core.config import settings
from app.core.logging import get_logger

# Import existing vector store
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))

try:
    from database.vector_store import vector_store as existing_vector_store
    HAS_VECTOR_STORE = True
except ImportError:
    HAS_VECTOR_STORE = False
    existing_vector_store = None


class VectorStoreService:
    """Service for vector-based content storage and retrieval"""
    
    def __init__(self):
        self.logger = get_logger("vector_store")
        self.vector_store = existing_vector_store if HAS_VECTOR_STORE else None
        self.is_initialized = False
    
    async def initialize(self):
        """Initialize the vector store"""
        if not HAS_VECTOR_STORE:
            self.logger.warning("Vector store not available")
            return
        
        try:
            if hasattr(self.vector_store, 'initialize'):
                await self.vector_store.initialize()
            
            self.is_initialized = True
            self.logger.info("Vector store initialized")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize vector store: {e}")
            raise
    
    async def add_content(self, content: str, metadata: Dict[str, Any]) -> str:
        """Add content to vector store"""
        if not self.is_initialized or not self.vector_store:
            self.logger.warning("Vector store not available")
            return ""
        
        try:
            # Add content using existing vector store
            if hasattr(self.vector_store, 'add_document'):
                doc_id = await self.vector_store.add_document(content, metadata)
                return doc_id
            
            return ""
            
        except Exception as e:
            self.logger.error(f"Failed to add content to vector store: {e}")
            raise
    
    async def search_content(
        self, 
        query: str, 
        limit: int = 10,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Dict[str, Any]]:
        """Search for similar content"""
        if not self.is_initialized or not self.vector_store:
            self.logger.warning("Vector store not available")
            return []
        
        try:
            # Search using existing vector store
            if hasattr(self.vector_store, 'search'):
                results = await self.vector_store.search(query, limit, filters)
                return results
            
            return []
            
        except Exception as e:
            self.logger.error(f"Failed to search vector store: {e}")
            return []
    
    async def get_stats(self) -> Dict[str, Any]:
        """Get vector store statistics"""
        if not self.is_initialized or not self.vector_store:
            return {
                "status": "unavailable",
                "document_count": 0,
                "index_size": 0
            }
        
        try:
            # Get stats from existing vector store
            if hasattr(self.vector_store, 'get_stats'):
                stats = await self.vector_store.get_stats()
                return stats
            
            return {
                "status": "available",
                "document_count": "unknown",
                "index_size": "unknown"
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get vector store stats: {e}")
            return {
                "status": "error",
                "error": str(e)
            }


# Global instance
vector_store_service = VectorStoreService()
