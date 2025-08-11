import logging
from typing import List, Dict, Any
from transformers import pipeline, AutoTokenizer, AutoModelForSeq2SeqLM
import torch

from haystack import Document

logger = logging.getLogger(__name__)


class AnswerGenerator:
    """Generates analytical answers for questions"""

    def __init__(self, config):
        self.config = config
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # Initialize answer generation model
        self._setup_models()

    def _setup_models(self):
        """Setup answer generation models"""
        try:
            # For answer generation, we can use T5 or similar models
            self.answer_model_name = "google/flan-t5-base"
            self.tokenizer = AutoTokenizer.from_pretrained(self.answer_model_name)
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            self.model = AutoModelForSeq2SeqLM.from_pretrained(self.answer_model_name)

            # Move to device
            self.model.to(self.device)

            logger.info(f"Answer generation model loaded: {self.answer_model_name}")

        except Exception as e:
            logger.error(f"Error loading answer generation model: {e}")
            self.model = None
            self.tokenizer = None

    def generate_answers(self, questions: List[Dict[str, Any]],
                         document_chunks: List[Document]) -> List[Dict[str, Any]]:
        """Generate answers for questions"""
        qa_pairs = []

        for question in questions:
            # Find relevant document chunk
            chunk = self._find_relevant_chunk(question, document_chunks)

            if chunk:
                answer = self._generate_answer_for_question(question, chunk)
                qa_pairs.append({
                    "question": question["question"],
                    "answer": answer,
                    "question_type": question["question_type"],
                    "confidence": question["confidence"],
                    "source": question["source"],
                    "chunk_id": question["chunk_id"]
                })

        return qa_pairs

    def _find_relevant_chunk(self, question: Dict[str, Any],
                             chunks: List[Document]) -> Document:
        """Find the most relevant document chunk for a question"""
        # Simple matching by chunk_id for now
        # Can be enhanced with semantic similarity
        for chunk in chunks:
            if chunk.meta.get("chunk_id") == question["chunk_id"]:
                return chunk
        return None

    def _generate_answer_for_question(self, question: Dict[str, Any],
                                      chunk: Document) -> str:
        """Generate answer for a specific question"""
        if self.model is None:
            return self._generate_template_answer(question, chunk)
        else:
            return self._generate_ml_answer(question, chunk)

    def _generate_ml_answer(self, question: Dict[str, Any],
                            chunk: Document) -> str:
        """Generate answer using ML model"""
        try:
            is_chinese = chunk.meta.get("language") == "chinese"
            prompt = (
                f"问题: {question['question']}\n上下文: {chunk.content[:800]}"
                if is_chinese
                else f"Question: {question['question']}\nContext: {chunk.content[:800]}"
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
                max_length=self.config.max_answer_length,
                do_sample=True,
                temperature=0.7,
                pad_token_id=self.tokenizer.pad_token_id
            )
            answer = self.tokenizer.decode(outputs[0], skip_special_tokens=True).strip()
            if not answer:
                return self._generate_template_answer(question, chunk)
            return answer
        except Exception as e:
            logger.error(f"Error generating ML answer: {e}")
            return self._generate_template_answer(question, chunk)

    def _generate_template_answer(self, question: Dict[str, Any],
                                  chunk: Document) -> str:
        """Generate template-based answer as fallback"""
        question_text = question["question"].lower()
        content = chunk.content
        
        # Check if this is Chinese text
        is_chinese = chunk.meta.get("language") == "chinese"

        # Generate different types of answers based on question type and language
        if is_chinese:
            if question["question_type"] == "causal":
                return f"根据分析，主要影响因素包括：{content[:200]}..."
            elif question["question_type"] == "comparative":
                return f"要比较这些要素，我们需要分析：{content[:200]}..."
            elif question["question_type"] == "predictive":
                return f"未来趋势表明：{content[:200]}..."
            elif question["question_type"] == "evaluative":
                return f"评估标准包括：{content[:200]}..."
            else:
                return f"分析显示：{content[:200]}..."
        else:
            if question["question_type"] == "causal":
                return f"Based on the analysis, the key factors contributing to this are: {content[:200]}..."
            elif question["question_type"] == "comparative":
                return f"To compare these elements, we need to analyze: {content[:200]}..."
            elif question["question_type"] == "predictive":
                return f"Future trends suggest: {content[:200]}..."
            elif question["question_type"] == "evaluative":
                return f"Evaluation criteria include: {content[:200]}..."
            else:
                return f"Analysis shows: {content[:200]}..."