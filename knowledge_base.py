import json
import os
import numpy as np
import faiss
from sentence_transformers import SentenceTransformer
import re

class SHLCatalogKB:
    def __init__(self, catalog_path="catalog.json", model_name='all-MiniLM-L6-v2'):
        print(f"Initializing Knowledge Base with model {model_name}...")
        self.model = SentenceTransformer(model_name)
        with open(catalog_path, 'r') as f:
            self.catalog = json.load(f)
        
        self.index = None
        self.embeddings = []
        self._build_index()
        print("Knowledge Base initialized.")

    def _build_index(self):
        """Create FAISS index from catalog data."""
        texts = []
        for item in self.catalog:
            # Create a rich text string for each assessment
            text = f"{item['name']}. {item.get('description', '')}. "
            text += f"Types: {', '.join(item.get('keys', []))}. "
            text += f"Test code: {item.get('test_type', '')}. "
            text += f"Duration: {item.get('duration', '')}."
            texts.append(text)
        
        # Encode all texts
        self.embeddings = self.model.encode(texts, normalize_embeddings=True)
        
        # Create FAISS index
        dimension = self.embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dimension) # Inner Product on normalized vectors = Cosine Similarity
        self.index.add(self.embeddings.astype('float32'))

    def search(self, query: str, top_k: int = 10):
        """Perform hybrid search (Semantic + Keyword)."""
        # 1. Semantic Search
        query_emb = self.model.encode([query], normalize_embeddings=True)
        distances, indices = self.index.search(query_emb.astype('float32'), min(top_k * 2, len(self.catalog)))
        
        semantic_results = []
        for dist, idx in zip(distances[0], indices[0]):
            if idx != -1:
                item = self.catalog[idx].copy()
                item['score'] = float(dist)
                semantic_results.append(item)

        # 2. Keyword Search (for exact technology/product names)
        keyword_results = []
        query_lower = query.lower()
        words = re.findall(r'\w+', query_lower)
        
        for item in self.catalog:
            name_lower = item['name'].lower()
            desc_lower = item.get('description', '').lower()
            
            # Direct name match boost
            match_score = 0
            if any(word in name_lower for word in words if len(word) > 2):
                match_score += 0.5
            if any(word in desc_lower for word in words if len(word) > 2):
                match_score += 0.2
            
            if match_score > 0:
                # Check if already in semantic results
                exists = False
                for s_item in semantic_results:
                    if s_item['url'] == item['url']:
                        s_item['score'] += match_score
                        exists = True
                        break
                
                if not exists:
                    item['score'] = match_score
                    keyword_results.append(item)

        # Combine and sort
        combined = semantic_results + keyword_results
        # Deduplicate
        seen_urls = set()
        final_list = []
        for item in sorted(combined, key=lambda x: x['score'], reverse=True):
            if item['url'] not in seen_urls:
                seen_urls.add(item['url'])
                final_list.append(item)
        
        return final_list[:top_k]

if __name__ == "__main__":
    kb = SHLCatalogKB()
    results = kb.search("Java developer with AWS skills")
    for r in results:
        print(f"{r['name']} (Score: {r['score']:.2f})")
