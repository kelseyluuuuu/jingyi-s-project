from dataclasses import dataclass
from typing import List, Optional
from pathlib import Path


@dataclass
class PipelineConfig:
    """Configuration for the Q&A Generation Pipeline"""

    # Document processing
    supported_formats: List[str] = None
    max_document_length: int = 10000
    chunk_size: int = 600
    chunk_overlap: int = 200
    
    # Language-specific settings
    chinese_chunk_multiplier: float = 2.0  # Chinese text is more dense
    prefer_template_questions_for_chinese: bool = True  # Better for Chinese

    # Question generation
    question_generation_model: str = "microsoft/DialoGPT-medium"
    max_questions_per_chunk: int = 4
    question_types: List[str] = None

    # Answer generation
    answer_generation_model: str = "gpt2"
    max_answer_length: int = 500

    # Quality thresholds
    min_question_quality: float = 0.6
    min_answer_relevance: float = 0.7

    # Output settings
    output_format: str = "json"
    output_directory: Path = Path("output")

    # Limits
    max_chunks_per_document: int = 100

    def __post_init__(self):
        if self.supported_formats is None:
            self.supported_formats = [".pdf", ".docx", ".txt", ".xlsx", ".csv"]

        if self.question_types is None:
            self.question_types = [
                "analytical", "comparative", "causal",
                "predictive", "descriptive", "evaluative"
            ]

        self.output_directory.mkdir(exist_ok=True)