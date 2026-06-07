import spacy
from collections import Counter
import re

import spacy
from collections import Counter
import re

class KeywordExtractor:
    def __init__(self):
        """Initialize the keyword extractor with spaCy model."""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            self.spacy_available = True
        except (OSError, ImportError):
            print("spaCy not available, using basic keyword extraction.")
            self.spacy_available = False
            self.nlp = None

    def extract_keywords(self, text, top_n=20):
        """
        Extract important keywords from text using spaCy or basic method.

        Args:
            text (str): Input text
            top_n (int): Number of top keywords to return

        Returns:
            list: List of tuples (keyword, score)
        """
        if self.spacy_available:
            # Process text with spaCy
            doc = self.nlp(text.lower())

            # Extract nouns, proper nouns, and adjectives as potential keywords
            keywords = []
            for token in doc:
                if token.pos_ in ['NOUN', 'PROPN', 'ADJ'] and not token.is_stop and len(token.text) > 2:
                    keywords.append(token.lemma_)

            # Count frequency
            keyword_freq = Counter(keywords)

            # Score keywords based on frequency and position
            scored_keywords = []
            sentences = list(doc.sents)

            for keyword, freq in keyword_freq.items():
                # Bonus for keywords appearing early in text
                position_bonus = 0
                for i, sent in enumerate(sentences[:3]):  # First 3 sentences
                    if keyword in sent.text.lower():
                        position_bonus += (3 - i) * 0.5

                # Bonus for proper nouns (likely important concepts)
                proper_noun_bonus = 1.5 if any(token.text.lower() == keyword and token.pos_ == 'PROPN'
                                             for token in doc) else 1.0

                score = freq + position_bonus * proper_noun_bonus
                scored_keywords.append((keyword, score))

            # Sort by score and return top_n
            scored_keywords.sort(key=lambda x: x[1], reverse=True)
            return scored_keywords[:top_n]
        else:
            # Basic keyword extraction using regex and frequency
            words = re.findall(r'\b\w+\b', text.lower())
            stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this', 'that', 'these', 'those'}
            keywords = [word for word in words if len(word) > 2 and word not in stop_words]
            keyword_freq = Counter(keywords)
            scored_keywords = [(kw, freq) for kw, freq in keyword_freq.most_common(top_n)]
            return scored_keywords

    def extract_named_entities(self, text):
        """
        Extract named entities from text.

        Args:
            text (str): Input text

        Returns:
            dict: Dictionary of entity types and their mentions
        """
        if self.spacy_available:
            doc = self.nlp(text)
            entities = {}

            for ent in doc.ents:
                if ent.label_ not in entities:
                    entities[ent.label_] = []
                if ent.text not in entities[ent.label_]:
                    entities[ent.label_].append(ent.text)

            return entities
        else:
            return {"PERSON": [], "ORG": [], "GPE": []}  # Empty fallback

    def get_important_sentences(self, text, keywords, top_n=10):
        """
        Extract important sentences based on keyword density.

        Args:
            text (str): Input text
            keywords (list): List of keywords
            top_n (int): Number of sentences to return

        Returns:
            list: List of important sentences
        """
        if self.spacy_available:
            doc = self.nlp(text)
            sentences = list(doc.sents)

            # Calculate keyword density for each sentence
            sentence_scores = []
            keyword_set = set(kw.lower() for kw, _ in keywords)

            for sent in sentences:
                sent_text = sent.text.lower()
                keyword_count = sum(1 for kw in keyword_set if kw in sent_text)
                density = keyword_count / len(sent) if len(sent) > 0 else 0
                sentence_scores.append((sent.text.strip(), density))

            # Sort by density and return top sentences
            sentence_scores.sort(key=lambda x: x[1], reverse=True)
            return [sent for sent, _ in sentence_scores[:top_n]]
        else:
            # Basic sentence splitting
            sentences = re.split(r'[.!?]+', text)
            sentences = [s.strip() for s in sentences if s.strip()]
            return sentences[:top_n]