import logging
from typing import List, Dict, Any
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import torch
import unicodedata

from haystack import Document

logger = logging.getLogger(__name__)


class QuestionGenerator:
    """Generates analytical questions from document chunks"""

    def __init__(self, config):
        self.config = config
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # Initialize question generation model
        self._setup_models()

    def _setup_models(self):
        """Setup question generation models"""
        try:
            # For question generation, we can use T5 or similar models
            self.question_model_name = "google/flan-t5-base"
            self.tokenizer = AutoTokenizer.from_pretrained(self.question_model_name)
            # Ensure pad token exists
            if self.tokenizer.pad_token is None:
                # Use eos token as pad if missing
                self.tokenizer.pad_token = self.tokenizer.eos_token
            self.model = AutoModelForSeq2SeqLM.from_pretrained(self.question_model_name)

            # Move to device
            self.model.to(self.device)

            logger.info(f"Question generation model loaded: {self.question_model_name}")

        except Exception as e:
            logger.error(f"Error loading question generation model: {e}")
            # Fallback to simpler approach
            self.model = None
            self.tokenizer = None

    def generate_questions(self, document_chunks: List[Document]) -> List[Dict[str, Any]]:
        """Generate questions for each document chunk"""
        all_questions = []

        for chunk in document_chunks:
            chunk_questions = self._generate_questions_for_chunk(chunk)
            all_questions.extend(chunk_questions)

        return all_questions

    def _generate_questions_for_chunk(self, chunk: Document) -> List[Dict[str, Any]]:
        """Generate questions for a single document chunk"""
        questions = []

        # Check if this is Chinese text
        is_chinese = chunk.meta.get("language") == "chinese"
        
        # For Chinese documents, prefer template questions (more reliable)
        if is_chinese and hasattr(self.config, 'prefer_template_questions_for_chinese') and self.config.prefer_template_questions_for_chinese:
            questions = self._generate_template_questions(chunk)
        elif self.model is None:
            # Fallback: generate template-based questions
            questions = self._generate_template_questions(chunk)
        else:
            # Use ML model to generate questions
            questions = self._generate_ml_questions(chunk)

        return questions

    def _generate_ml_questions(self, chunk: Document) -> List[Dict[str, Any]]:
        """Generate questions using ML model"""
        questions = []

        try:
            is_chinese = chunk.meta.get("language") == "chinese"
            prompt = (
                f"请基于以下业务文档内容生成分析思路问题: {chunk.content[:500]}"
                if is_chinese
                else f"Generate analytical questions about this business content: {chunk.content[:500]}"
            )
            inputs = self.tokenizer(
                prompt,
                return_tensors="pt",
                max_length=512,
                truncation=True,
                padding=True
            ).to(self.device)
            outputs = self.model.generate(
                inputs["input_ids"],
                attention_mask=inputs.get("attention_mask"),
                max_length=100,
                num_return_sequences=min(3, self.config.max_questions_per_chunk),
                do_sample=True,
                temperature=0.7,
                pad_token_id=self.tokenizer.pad_token_id
            )
            for output in outputs:
                question_text = self.tokenizer.decode(output, skip_special_tokens=True).strip()
                if question_text:
                    questions.append({
                        "question": question_text,
                        "chunk_id": chunk.meta.get("chunk_id", ""),
                        "source": chunk.meta.get("source", ""),
                        "question_type": self._classify_question_type(question_text),
                        "confidence": 0.8,
                        "language": "chinese" if is_chinese else "english"
                    })
            if not questions:
                # fallback if generation empty
                questions = self._generate_template_questions(chunk)
        except Exception as e:
            logger.error(f"Error generating ML questions: {e}")
            questions = self._generate_template_questions(chunk)
        return questions

    def _generate_template_questions(self, chunk: Document) -> List[Dict[str, Any]]:
        """Generate template-based questions as fallback"""
        questions = []

        # Check if this is Chinese text
        is_chinese = chunk.meta.get("language") == "chinese"
        
        # Extract key terms and concepts
        content = chunk.content.lower()
        key_terms = self._extract_key_terms(content, is_chinese)

        # Generate template questions based on language
        if is_chinese:
            templates = [
                "{term}的主要影响因素是什么？",
                "{term}如何影响业务表现？",
                "在{term}方面可以观察到哪些趋势？",
                "{term}对决策制定有什么影响？",
                "如何优化{term}以获得更好的结果？",
                "关于{term}，我们需要考虑哪些关键因素？",
                "{term}的发展前景如何？",
                "如何评估{term}的当前状况？"
            ]
        else:
            templates = [
                "What are the key factors affecting {term}?",
                "How does {term} impact business performance?",
                "What trends can be observed in {term}?",
                "What are the implications of {term} for decision making?",
                "How can we optimize {term} for better results?"
            ]

        for template in templates:
            for term in key_terms[:2]:  # Limit to avoid too many questions
                question_text = template.format(term=term)
                questions.append({
                    "question": question_text,
                    "chunk_id": chunk.meta.get("chunk_id", ""),
                    "source": chunk.meta.get("source", ""),
                    "question_type": self._classify_question_type(question_text),
                    "confidence": 0.6,  # Lower confidence for template questions
                    "language": "chinese" if is_chinese else "english"
                })

        return questions[:self.config.max_questions_per_chunk]

    def _extract_key_terms(self, content: str, is_chinese: bool = False) -> List[str]:
        """Extract key terms from content"""
        if is_chinese:
            # For Chinese text, extract characters and character combinations
            # Chinese doesn't have spaces between words, so we need different approach
            chars = list(content)
            # Filter out punctuation and common characters
            key_chars = [char for char in chars if unicodedata.name(char, '').startswith('CJK')]
            
            # Create 2-3 character combinations (common in Chinese)
            key_terms = []
            for i in range(len(key_chars) - 1):
                if i + 2 <= len(key_chars):
                    term = ''.join(key_chars[i:i+2])
                    if len(term) >= 2:
                        key_terms.append(term)
            
            # Return most frequent terms
            from collections import Counter
            return [term for term, _ in Counter(key_terms).most_common(8)]
        else:
            # For English text, use word-based extraction
            words = content.split()
            # Filter common words and short terms
            key_terms = [word for word in words if len(word) > 4 and word.isalpha()]
            # Return most frequent terms
            from collections import Counter
            return [term for term, _ in Counter(key_terms).most_common(10)]

    def _classify_question_type(self, question: str) -> str:
        """Classify the type of question"""
        question_lower = question.lower()

        if any(word in question_lower for word in ["why", "cause", "reason"]):
            return "causal"
        elif any(word in question_lower for word in ["compare", "difference", "versus"]):
            return "comparative"
        elif any(word in question_lower for word in ["predict", "forecast", "future"]):
            return "predictive"
        elif any(word in question_lower for word in ["evaluate", "assess", "rate"]):
            return "evaluative"
        elif any(word in question_lower for word in ["what", "describe", "explain"]):
            return "descriptive"
        else:
            return "analytical"