import os
import json
import numpy as np
from pathlib import Path
from typing import List, Dict, Tuple
from sentence_transformers import SentenceTransformer
import faiss
from pydantic import BaseModel


class ChunkMetadata(BaseModel):
    content: str
    source: str
    chunk_id: int


class RAGPipeline:
    def __init__(self, embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2", 
                 kb_path: str = "knowledge_base"):
        self.embedding_model = SentenceTransformer(embedding_model_name)
        self.embedding_dim = self.embedding_model.get_sentence_embedding_dimension()
        self.kb_path = kb_path
        self.index = None
        self.chunks: List[ChunkMetadata] = []
        self.metadata_store: Dict[int, Dict] = {}
        self.index_path = "vector_db/faiss_index.bin"
        self.metadata_path = "vector_db/metadata.json"
        
        self._load_or_build_index()
    
    def _semantic_chunking(self, text: str, chunk_size: int = 512, 
                          overlap_size: int = 100, threshold: float = 0.3) -> List[str]:
        """
        Semantic chunking: Split text by embedding similarity.
        - First chunk text by sentences
        - Embed chunks progressively
        - Create new chunk when similarity drops below threshold
        """
        sentences = self._split_into_sentences(text)
        if not sentences:
            return [text]
        
        chunks = []
        current_chunk = []
        current_embeddings = []
        
        for sentence in sentences:
            current_chunk.append(sentence)
            embedding = self.embedding_model.encode(sentence, convert_to_tensor=False)
            current_embeddings.append(embedding)
            
            # Check if chunk is getting large
            chunk_text = " ".join(current_chunk)
            if len(chunk_text) > chunk_size and len(current_chunk) > 1:
                chunk_embedding = np.mean(current_embeddings[:-1], axis=0)
                last_embedding = current_embeddings[-1]
                
                # Compute cosine similarity
                similarity = np.dot(chunk_embedding, last_embedding) / (
                    np.linalg.norm(chunk_embedding) * np.linalg.norm(last_embedding) + 1e-8
                )
                
                if similarity < threshold:
                    # Start new chunk, keep last sentence
                    chunks.append(" ".join(current_chunk[:-1]))
                    current_chunk = [sentence]
                    current_embeddings = [embedding]
        
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        return chunks
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences by common delimiters."""
        import re
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def load_kb(self):
        """Load all KB documents and build FAISS index."""
        kb_dir = Path(self.kb_path)
        kb_files = list(kb_dir.glob("*.txt"))
        
        if not kb_files:
            raise FileNotFoundError(f"No KB files found in {self.kb_path}")
        
        all_chunks = []
        all_embeddings = []
        chunk_id = 0
        
        for kb_file in kb_files:
            with open(kb_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Apply semantic chunking AFTER reading full document
            chunks = self._semantic_chunking(content)
            
            for chunk_text in chunks:
                if chunk_text.strip():
                    metadata = ChunkMetadata(
                        content=chunk_text,
                        source=kb_file.name,
                        chunk_id=chunk_id
                    )
                    self.chunks.append(metadata)
                    self.metadata_store[chunk_id] = metadata.dict()
                    
                    # Generate embedding
                    embedding = self.embedding_model.encode(chunk_text, convert_to_tensor=True)
                    all_embeddings.append(embedding.cpu().numpy())
                    
                    chunk_id += 1
        
        # Build FAISS index
        embeddings_array = np.array(all_embeddings).astype('float32')
        self.index = faiss.IndexFlatL2(self.embedding_dim)
        self.index.add(embeddings_array)
        
        # Save index and metadata
        os.makedirs("vector_db", exist_ok=True)
        faiss.write_index(self.index, self.index_path)
        with open(self.metadata_path, 'w') as f:
            json.dump(self.metadata_store, f, indent=2)
        
        print(f"✓ Loaded {len(self.chunks)} chunks from KB")
        return len(self.chunks)
    
    def _load_or_build_index(self):
        """Load existing index or build new one."""
        if os.path.exists(self.index_path) and os.path.exists(self.metadata_path):
            self.index = faiss.read_index(self.index_path)
            with open(self.metadata_path, 'r') as f:
                self.metadata_store = json.load(f)
            # Reconstruct chunks list from metadata
            self.chunks = [ChunkMetadata(**v) for k, v in sorted(self.metadata_store.items(), key=lambda x: int(x[0]))]
            print(f"✓ Loaded existing FAISS index with {len(self.chunks)} chunks")
        else:
            print("Building new FAISS index...")
            self.load_kb()
    
    def retrieve(self, query: str, top_k: int = 3) -> List[Tuple[str, float, str]]:
        """
        Retrieve top-k most relevant chunks for query.
        Returns: List of (chunk_text, similarity_score, source_file)
        """
        if self.index is None:
            return []
        
        query_embedding = self.embedding_model.encode(query, convert_to_tensor=False).reshape(1, -1).astype('float32')
        distances, indices = self.index.search(query_embedding, min(top_k, len(self.chunks)))
        
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx >= 0:  # Valid result
                metadata = self.metadata_store[str(idx)]
                # FAISS uses L2 distance, convert to similarity (lower distance = higher similarity)
                similarity = 1 / (1 + distance)
                results.append((
                    metadata['content'],
                    float(similarity),
                    metadata['source']
                ))
        
        return results
    
    def rerank(self, query: str, candidates: List[Tuple[str, float, str]], 
              top_k: int = 2) -> List[Tuple[str, float, str]]:
        """
        Rerank candidates using cross-encoder (if available).
        For now, use embedding similarity for reranking.
        """
        if not candidates:
            return []
        
        # Rerank based on query relevance
        query_embedding = self.embedding_model.encode(query, convert_to_tensor=False)
        reranked = []
        
        for chunk_text, original_score, source in candidates:
            chunk_embedding = self.embedding_model.encode(chunk_text, convert_to_tensor=False)
            similarity = np.dot(query_embedding, chunk_embedding) / (
                np.linalg.norm(query_embedding) * np.linalg.norm(chunk_embedding) + 1e-8
            )
            reranked.append((chunk_text, float(similarity), source))
        
        reranked.sort(key=lambda x: x[1], reverse=True)
        return reranked[:top_k]


# Initialize globally
rag_pipeline = RAGPipeline()
