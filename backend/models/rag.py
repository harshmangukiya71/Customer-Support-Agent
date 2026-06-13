import os
import json
import numpy as np
import re
from pathlib import Path
from typing import List, Dict, Tuple
from collections import defaultdict
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
import faiss
from pydantic import BaseModel


class ChunkMetadata(BaseModel):
    content: str
    source: str
    chunk_id: int


class HybridRAGPipeline:
    """
    Hybrid RAG Pipeline combining BM25 keyword retrieval with FAISS dense semantic retrieval.
    
    Features:
    - Semantic chunking based on embedding similarity
    - Parallel BM25 (keyword) and FAISS (dense) retrieval
    - Reciprocal Rank Fusion (RRF) for result combining
    - Weighted score fusion as fallback
    - Reranking with embedding similarity
    """
    
    def __init__(self, embedding_model_name: str = "sentence-transformers/all-MiniLM-L6-v2", 
                 kb_path: str = "knowledge_base"):
        self.embedding_model = SentenceTransformer(embedding_model_name)
        self.embedding_dim = self.embedding_model.get_sentence_embedding_dimension()
        self.kb_path = kb_path
        
        # FAISS index for dense retrieval
        self.faiss_index = None
        
        # BM25 engine for keyword retrieval
        self.bm25_engine = None
        self.bm25_corpus = []
        
        # Chunks storage
        self.chunks: List[ChunkMetadata] = []
        self.metadata_store: Dict[int, Dict] = {}
        
        # Persistence paths
        self.faiss_index_path = "vector_db/faiss_index.bin"
        self.metadata_path = "vector_db/metadata.json"
        self.bm25_corpus_path = "vector_db/bm25_corpus.json"
        
        # Hybrid search configuration
        self.hybrid_weights = {"bm25": 0.5, "dense": 0.5}  # Default 50/50
        self.rrf_k = 60  # For RRF fusion
        
        self._load_or_build_index()
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text for BM25: lowercase, remove non-alphanumeric except hyphens, split."""
        text = text.lower()
        tokens = re.findall(r'[\w\-]+', text)
        return [t for t in tokens if t]
    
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
            
            chunk_text = " ".join(current_chunk)
            if len(chunk_text) > chunk_size and len(current_chunk) > 1:
                chunk_embedding = np.mean(current_embeddings[:-1], axis=0)
                last_embedding = current_embeddings[-1]
                
                similarity = np.dot(chunk_embedding, last_embedding) / (
                    np.linalg.norm(chunk_embedding) * np.linalg.norm(last_embedding) + 1e-8
                )
                
                if similarity < threshold:
                    chunks.append(" ".join(current_chunk[:-1]))
                    current_chunk = [sentence]
                    current_embeddings = [embedding]
        
        if current_chunk:
            chunks.append(" ".join(current_chunk))
        
        return chunks
    
    def _split_into_sentences(self, text: str) -> List[str]:
        """Split text into sentences by common delimiters."""
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]
    
    def load_kb(self):
        """Load all KB documents and build FAISS + BM25 indices."""
        kb_dir = Path(self.kb_path)
        kb_files = list(kb_dir.glob("*.txt"))
        
        if not kb_files:
            raise FileNotFoundError(f"No KB files found in {self.kb_path}")
        
        all_embeddings = []
        bm25_corpus = []
        chunk_id = 0
        
        for kb_file in kb_files:
            with open(kb_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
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
                    
                    # Dense embedding for FAISS
                    embedding = self.embedding_model.encode(chunk_text, convert_to_tensor=True)
                    all_embeddings.append(embedding.cpu().numpy())
                    
                    # BM25 tokenization
                    tokens = self._tokenize(chunk_text)
                    bm25_corpus.append(tokens)
                    
                    chunk_id += 1
        
        # Build FAISS index
        embeddings_array = np.array(all_embeddings).astype('float32')
        self.faiss_index = faiss.IndexFlatL2(self.embedding_dim)
        self.faiss_index.add(embeddings_array)
        
        # Build BM25 engine
        self.bm25_corpus = bm25_corpus
        self.bm25_engine = BM25Okapi(bm25_corpus)
        
        # Save all indices and metadata
        os.makedirs("vector_db", exist_ok=True)
        faiss.write_index(self.faiss_index, self.faiss_index_path)
        with open(self.metadata_path, 'w') as f:
            json.dump(self.metadata_store, f, indent=2)
        with open(self.bm25_corpus_path, 'w') as f:
            json.dump(bm25_corpus, f, indent=2)
        
        print(f"✓ Hybrid Index Built: {len(self.chunks)} chunks")
        print(f"  - FAISS: Dense embeddings indexed")
        print(f"  - BM25: Keyword index built")
        return len(self.chunks)
    
    def _load_or_build_index(self):
        """Load existing indices or build new ones."""
        indices_exist = (
            os.path.exists(self.faiss_index_path) and 
            os.path.exists(self.metadata_path) and
            os.path.exists(self.bm25_corpus_path)
        )
        
        if indices_exist:
            self.faiss_index = faiss.read_index(self.faiss_index_path)
            with open(self.metadata_path, 'r') as f:
                self.metadata_store = json.load(f)
            with open(self.bm25_corpus_path, 'r') as f:
                self.bm25_corpus = json.load(f)
            
            self.chunks = [ChunkMetadata(**v) for k, v in sorted(
                self.metadata_store.items(), key=lambda x: int(x[0])
            )]
            self.bm25_engine = BM25Okapi(self.bm25_corpus)
            print(f"✓ Loaded Hybrid Index: {len(self.chunks)} chunks (FAISS + BM25)")
        else:
            print("Building new Hybrid Index...")
            self.load_kb()
    
    def _retrieve_bm25(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """Retrieve top-k results using BM25 (keyword matching)."""
        if self.bm25_engine is None:
            return []
        
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []
        
        scores = self.bm25_engine.get_scores(query_tokens)
        top_indices = np.argsort(scores)[::-1][:top_k]
        
        results = [(int(idx), float(scores[idx])) for idx in top_indices if scores[idx] > 0]
        return results
    
    def _retrieve_dense(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """Retrieve top-k results using FAISS (semantic matching)."""
        if self.faiss_index is None:
            return []
        
        query_embedding = self.embedding_model.encode(query, convert_to_tensor=False)
        query_embedding = query_embedding.reshape(1, -1).astype('float32')
        
        distances, indices = self.faiss_index.search(query_embedding, min(top_k, len(self.chunks)))
        
        results = []
        for idx, distance in zip(indices[0], distances[0]):
            if idx >= 0:
                similarity = 1 / (1 + distance)
                results.append((int(idx), float(similarity)))
        
        return results
    
    def _rrf_fusion(self, bm25_results: List[Tuple[int, float]], 
                    dense_results: List[Tuple[int, float]]) -> Dict[int, float]:
        """
        Reciprocal Rank Fusion (RRF):
        RRF Score = Σ 1/(k + rank)
        where k is typically 60, and rank is 1-indexed position in result list.
        """
        rrf_scores = defaultdict(float)
        
        for rank, (chunk_id, _) in enumerate(bm25_results, start=1):
            rrf_scores[chunk_id] += 1 / (self.rrf_k + rank)
        
        for rank, (chunk_id, _) in enumerate(dense_results, start=1):
            rrf_scores[chunk_id] += 1 / (self.rrf_k + rank)
        
        return rrf_scores
    
    def _weighted_fusion(self, bm25_results: List[Tuple[int, float]], 
                        dense_results: List[Tuple[int, float]]) -> Dict[int, float]:
        """
        Weighted Score Fusion:
        final_score = w1 * norm_bm25 + w2 * norm_dense
        """
        fusion_scores = defaultdict(lambda: {"bm25": 0, "dense": 0})
        
        if bm25_results:
            max_bm25_score = max(score for _, score in bm25_results) or 1
            for chunk_id, score in bm25_results:
                fusion_scores[chunk_id]["bm25"] = score / max_bm25_score
        
        if dense_results:
            max_dense_score = max(score for _, score in dense_results) or 1
            for chunk_id, score in dense_results:
                fusion_scores[chunk_id]["dense"] = score / max_dense_score
        
        final_scores = {}
        for chunk_id, scores in fusion_scores.items():
            final_scores[chunk_id] = (
                self.hybrid_weights["bm25"] * scores["bm25"] +
                self.hybrid_weights["dense"] * scores["dense"]
            )
        
        return final_scores
    
    def retrieve(self, query: str, top_k: int = 3, fusion_method: str = "rrf") -> List[Tuple[str, float, str]]:
        """
        Hybrid retrieval: BM25 + FAISS + Fusion
        
        Args:
            query: User query
            top_k: Number of results to return
            fusion_method: "rrf" or "weighted"
        
        Returns:
            List of (chunk_text, score, source_file)
        """
        if self.faiss_index is None or self.bm25_engine is None:
            return []
        
        retrieval_k = max(top_k * 2, 5)
        
        bm25_results = self._retrieve_bm25(query, top_k=retrieval_k)
        dense_results = self._retrieve_dense(query, top_k=retrieval_k)
        
        if fusion_method == "rrf":
            fused_scores = self._rrf_fusion(bm25_results, dense_results)
        else:
            fused_scores = self._weighted_fusion(bm25_results, dense_results)
        
        sorted_results = sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        results = []
        for chunk_id, score in sorted_results:
            metadata = self.metadata_store[str(chunk_id)]
            results.append((
                metadata['content'],
                float(score),
                metadata['source']
            ))
        
        return results
    
    def retrieve_with_scores(self, query: str, top_k: int = 3, fusion_method: str = "rrf") -> List[Dict]:
        """
        Debug version: returns detailed scores (BM25, dense, fused) for inspection.
        """
        if self.faiss_index is None or self.bm25_engine is None:
            return []
        
        retrieval_k = max(top_k * 2, 5)
        
        bm25_results = self._retrieve_bm25(query, top_k=retrieval_k)
        dense_results = self._retrieve_dense(query, top_k=retrieval_k)
        
        bm25_dict = {chunk_id: score for chunk_id, score in bm25_results}
        dense_dict = {chunk_id: score for chunk_id, score in dense_results}
        
        if fusion_method == "rrf":
            fused_scores = self._rrf_fusion(bm25_results, dense_results)
        else:
            fused_scores = self._weighted_fusion(bm25_results, dense_results)
        
        sorted_results = sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        detailed_results = []
        for chunk_id, fused_score in sorted_results:
            metadata = self.metadata_store[str(chunk_id)]
            detailed_results.append({
                "content": metadata['content'],
                "source": metadata['source'],
                "bm25_score": bm25_dict.get(chunk_id, 0),
                "dense_score": dense_dict.get(chunk_id, 0),
                "fused_score": float(fused_score),
                "chunk_id": chunk_id
            })
        
        return detailed_results
    
    def rerank(self, query: str, candidates: List[Tuple[str, float, str]], 
              top_k: int = 2) -> List[Tuple[str, float, str]]:
        """
        Rerank candidates using embedding similarity.
        """
        if not candidates:
            return []
        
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


# Initialize globally for backward compatibility
hybrid_rag_pipeline = HybridRAGPipeline()
rag_pipeline = hybrid_rag_pipeline  # Alias for backward compatibility
