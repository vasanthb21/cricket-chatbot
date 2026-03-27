import json
import logging
import os
import ssl
import numpy as np

# NLTK and sklearn
import nltk
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# Bypass SSL issue on some Windows machines for NLTK download
try:
    _create_unverified_https_context = ssl._create_unverified_context
except AttributeError:
    pass
else:
    ssl._create_default_https_context = _create_unverified_https_context

nltk.download('punkt', quiet=True)
nltk.download('punkt_tab', quiet=True)
nltk.download('stopwords', quiet=True)
nltk.download('wordnet', quiet=True)
nltk.download('omw-1.4', quiet=True)

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")

class NLPEngine:
    def __init__(self, kb_path: str):
        self.kb_path = kb_path
        self.kb_data = []
        self.corpus = []
        self.vectorizer = None
        self.tfidf_matrix = None
        
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        self.load_knowledge_base()
        
    def load_knowledge_base(self):
        if not os.path.exists(self.kb_path):
            logging.error(f"Knowledge base not found at {self.kb_path}")
            return
            
        with open(self.kb_path, 'r', encoding='utf-8') as f:
            self.kb_data = json.load(f)
            
        logging.info(f"Loaded {len(self.kb_data)} chunks from knowledge base.")
        
        # Build corpus by concatenating topic, subtopic, and content
        self.corpus = []
        for item in self.kb_data:
            text = f"{item['topic']} {item['subtopic']} {item['content']}"
            preprocessed_text = self.preprocess(text)
            self.corpus.append(preprocessed_text)
            
        # Train TF-IDF vectorizer
        if self.corpus:
            self.vectorizer = TfidfVectorizer()
            self.tfidf_matrix = self.vectorizer.fit_transform(self.corpus)
            logging.info("TF-IDF Vectorizer initialized.")

    def preprocess(self, text: str) -> str:
        """Tokenize, lowercase, remove stopwords and lemmatize."""
        tokens = word_tokenize(text.lower())
        lemmatized_tokens = [self.lemmatizer.lemmatize(word) for word in tokens if word.isalnum() and word not in self.stop_words]
        return " ".join(lemmatized_tokens)

    def get_response(self, query: str, threshold: float = 0.15) -> str:
        if not self.vectorizer or not self.tfidf_matrix is not None:
            return "Knowledge base is still initializing. Please try again later."
            
        preprocessed_query = self.preprocess(query)
        query_vec = self.vectorizer.transform([preprocessed_query])
        
        similarities = cosine_similarity(query_vec, self.tfidf_matrix).flatten()
        best_match_idx = np.argmax(similarities)
        best_score = similarities[best_match_idx]
        
        logging.info(f"Query: '{query}' | Best Score: {best_score}")
        
        if best_score < threshold:
             return "I'm sorry, I couldn't find an answer to your question in my cricket knowledge base."
             
        best_chunk = self.kb_data[best_match_idx]
        
        # Format response
        content = best_chunk['content']
        # Truncate content if it's exceptionally long to keep chat format reasonable
        if len(content) > 1000:
            content = content[:997] + "..."
            
        response = f"**{best_chunk['topic']} - {best_chunk['subtopic']}**\n\n{content}"
        source = best_chunk.get('source')
        if source:
            response += f"\n\n*(Source: {source})*"
            
        return response
