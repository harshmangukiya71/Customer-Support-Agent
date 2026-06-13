"""
Test suite for Hybrid RAG Pipeline (BM25 + FAISS + RRF Fusion)
This can be run independently to test the implementation without full setup
"""

import json
import sys
from typing import List, Dict, Tuple
from collections import defaultdict

# Mock version for testing without dependencies
class MockHybridRAGTester:
    """Demonstrates hybrid RAG behavior without requiring installed dependencies"""
    
    def __init__(self):
        self.kb_chunks = [
            {
                "id": 0,
                "content": "401 Unauthorized errors occur when access tokens are invalid or expired.",
                "source": "authentication.txt",
                "keywords": ["401", "unauthorized", "token", "invalid", "expired"]
            },
            {
                "id": 1,
                "content": "Refresh tokens should be used to obtain new access tokens.",
                "source": "authentication.txt",
                "keywords": ["refresh", "token", "access", "new"]
            },
            {
                "id": 2,
                "content": "API keys can be regenerated from the developer portal.",
                "source": "authentication.txt",
                "keywords": ["api", "key", "regenerate", "developer", "portal"]
            },
            {
                "id": 3,
                "content": "OAuth 2.0 is a secure authentication protocol for API access.",
                "source": "authentication.txt",
                "keywords": ["oauth", "2.0", "authentication", "protocol", "api", "secure"]
            },
            {
                "id": 4,
                "content": "JWT tokens contain encoded claims about the user and must be validated.",
                "source": "authentication.txt",
                "keywords": ["jwt", "token", "claims", "user", "validate", "encoded"]
            },
            {
                "id": 5,
                "content": "Invoice-12345 is currently pending payment. Contact billing for assistance.",
                "source": "billing.txt",
                "keywords": ["invoice", "12345", "payment", "pending", "billing"]
            },
        ]
        self.rrf_k = 60
        self.hybrid_weights = {"bm25": 0.5, "dense": 0.5}
    
    def _tokenize(self, text: str) -> List[str]:
        """Simple tokenization: lowercase, split on whitespace"""
        return text.lower().split()
    
    def _bm25_search(self, query_tokens: List[str], top_k: int = 5) -> List[Tuple[int, float]]:
        """Mock BM25 search: score based on keyword matches"""
        scores = {}
        
        for chunk in self.kb_chunks:
            chunk_id = chunk["id"]
            chunk_keywords = chunk["keywords"]
            
            # Simple scoring: count matching keywords
            matches = sum(1 for token in query_tokens if token in chunk_keywords)
            score = matches / len(chunk_keywords) if chunk_keywords else 0
            
            if score > 0:
                scores[chunk_id] = score
        
        # Sort and return top-k
        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_results[:top_k]
    
    def _semantic_search(self, query: str, top_k: int = 5) -> List[Tuple[int, float]]:
        """Mock dense search: simple substring matching"""
        scores = {}
        query_lower = query.lower()
        
        for chunk in self.kb_chunks:
            chunk_id = chunk["id"]
            content = chunk["content"].lower()
            
            # Scoring: how much of the query appears in the chunk
            match_count = sum(1 for word in query.split() if word.lower() in content)
            score = match_count / len(query.split()) if query.split() else 0
            
            if score > 0:
                scores[chunk_id] = score
        
        sorted_results = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_results[:top_k]
    
    def _rrf_fusion(self, bm25_results: List[Tuple[int, float]], 
                    dense_results: List[Tuple[int, float]]) -> Dict[int, float]:
        """RRF Score = Σ 1/(k + rank)"""
        rrf_scores = defaultdict(float)
        
        for rank, (chunk_id, _) in enumerate(bm25_results, start=1):
            rrf_scores[chunk_id] += 1 / (self.rrf_k + rank)
        
        for rank, (chunk_id, _) in enumerate(dense_results, start=1):
            rrf_scores[chunk_id] += 1 / (self.rrf_k + rank)
        
        return rrf_scores
    
    def _weighted_fusion(self, bm25_results: List[Tuple[int, float]], 
                        dense_results: List[Tuple[int, float]]) -> Dict[int, float]:
        """Weighted fusion: 0.5 * norm_bm25 + 0.5 * norm_dense"""
        fusion_scores = defaultdict(lambda: {"bm25": 0, "dense": 0})
        
        if bm25_results:
            max_bm25 = max(score for _, score in bm25_results) or 1
            for chunk_id, score in bm25_results:
                fusion_scores[chunk_id]["bm25"] = score / max_bm25
        
        if dense_results:
            max_dense = max(score for _, score in dense_results) or 1
            for chunk_id, score in dense_results:
                fusion_scores[chunk_id]["dense"] = score / max_dense
        
        final_scores = {}
        for chunk_id, scores in fusion_scores.items():
            final_scores[chunk_id] = (
                self.hybrid_weights["bm25"] * scores["bm25"] +
                self.hybrid_weights["dense"] * scores["dense"]
            )
        
        return final_scores
    
    def retrieve(self, query: str, top_k: int = 3, fusion_method: str = "rrf") -> List[Dict]:
        """Hybrid retrieval with fusion"""
        retrieval_k = max(top_k * 2, 5)
        
        # Tokenize for BM25
        query_tokens = self._tokenize(query)
        
        # Run both searches
        bm25_results = self._bm25_search(query_tokens, top_k=retrieval_k)
        dense_results = self._semantic_search(query, top_k=retrieval_k)
        
        print(f"\n📊 Hybrid Retrieval for: '{query}'")
        print(f"   Fusion Method: {fusion_method.upper()}")
        print(f"\n   BM25 Results (Keywords: {query_tokens}):")
        for chunk_id, score in bm25_results[:3]:
            print(f"     - Chunk {chunk_id}: {score:.4f}")
        
        print(f"\n   Dense Results (Semantic):")
        for chunk_id, score in dense_results[:3]:
            print(f"     - Chunk {chunk_id}: {score:.4f}")
        
        # Fuse results
        if fusion_method == "rrf":
            fused_scores = self._rrf_fusion(bm25_results, dense_results)
        else:
            fused_scores = self._weighted_fusion(bm25_results, dense_results)
        
        # Sort and prepare results
        sorted_results = sorted(fused_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]
        
        print(f"\n   Fused Results ({fusion_method.upper()}):")
        final_results = []
        for chunk_id, fused_score in sorted_results:
            chunk = next(c for c in self.kb_chunks if c["id"] == chunk_id)
            bm25_score = next((s for cid, s in bm25_results if cid == chunk_id), 0)
            dense_score = next((s for cid, s in dense_results if cid == chunk_id), 0)
            
            print(f"\n   ✓ Chunk {chunk_id} (Source: {chunk['source']})")
            print(f"     BM25: {bm25_score:.4f}, Dense: {dense_score:.4f}, Fused: {fused_score:.4f}")
            print(f"     Content: {chunk['content']}")
            
            final_results.append({
                "chunk_id": chunk_id,
                "content": chunk["content"],
                "source": chunk["source"],
                "bm25_score": bm25_score,
                "dense_score": dense_score,
                "fused_score": fused_score
            })
        
        return final_results


def main():
    print("=" * 80)
    print("Hybrid RAG Pipeline Test Suite")
    print("=" * 80)
    
    tester = MockHybridRAGTester()
    
    # Test 1: Exact keyword match (BM25 advantage)
    print("\n\n" + "=" * 80)
    print("TEST 1: Exact Keyword Match (BM25 should dominate)")
    print("=" * 80)
    results = tester.retrieve(
        query="401 unauthorized errors",
        top_k=3,
        fusion_method="rrf"
    )
    
    # Test 2: Semantic match (Dense advantage)
    print("\n\n" + "=" * 80)
    print("TEST 2: Semantic Query (Dense should help)")
    print("=" * 80)
    results = tester.retrieve(
        query="How do I authenticate with API",
        top_k=3,
        fusion_method="rrf"
    )
    
    # Test 3: Product ID search
    print("\n\n" + "=" * 80)
    print("TEST 3: Product ID Search")
    print("=" * 80)
    results = tester.retrieve(
        query="Invoice 12345 billing issue",
        top_k=3,
        fusion_method="rrf"
    )
    
    # Test 4: Weighted fusion
    print("\n\n" + "=" * 80)
    print("TEST 4: Weighted Fusion Comparison")
    print("=" * 80)
    print("\n--- RRF Fusion ---")
    rrf_results = tester.retrieve(
        query="401 token refresh",
        top_k=3,
        fusion_method="rrf"
    )
    
    print("\n\n--- Weighted Fusion ---")
    weighted_results = tester.retrieve(
        query="401 token refresh",
        top_k=3,
        fusion_method="weighted"
    )
    
    # Test 5: Score analysis
    print("\n\n" + "=" * 80)
    print("TEST 5: Detailed Score Analysis")
    print("=" * 80)
    results = tester.retrieve(
        query="refresh token OAuth",
        top_k=5,
        fusion_method="rrf"
    )
    
    print("\n\n📊 Score Breakdown:")
    print(f"{'Chunk ID':<10} {'Source':<20} {'BM25':<8} {'Dense':<8} {'Fused':<8}")
    print("-" * 54)
    for r in results:
        print(f"{r['chunk_id']:<10} {r['source']:<20} {r['bm25_score']:<8.4f} {r['dense_score']:<8.4f} {r['fused_score']:<8.4f}")
    
    # Summary
    print("\n\n" + "=" * 80)
    print("TEST SUMMARY")
    print("=" * 80)
    print("""
✅ BM25 Strengths:
   - Exact keyword matching (401, OAuth, JWT, Invoice-12345)
   - Product/Contract ID retrieval
   - Technical terminology

✅ Dense Strengths:
   - Semantic paraphrasing (e.g., "How do I login?" → authentication)
   - Conceptual similarity
   - Synonym matching

✅ RRF Fusion:
   - Combines both advantages
   - Treats BM25 and dense results equally
   - Robust to different score distributions
   - Formula: RRF = Σ 1/(k + rank)

✅ Weighted Fusion:
   - Simple score combination
   - Easily tunable weights
   - Faster computation

📝 Next Steps:
   1. Run actual backend with real embeddings
   2. Benchmark on customer support queries
   3. Tune hybrid_weights based on KB characteristics
   4. Monitor latency impact
   5. Consider CrossEncoder reranking for production
    """)


if __name__ == "__main__":
    main()
