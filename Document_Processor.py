import logging
from pathlib import Path
from typing import List, Dict, Any
import pandas as pd
from docx import Document
import PyPDF2
import io
import re
import unicodedata

from haystack import Document
from Quality_Filter import ChunkQualityFilter, QualityThresholds

logger = logging.getLogger(__name__)


class BusinessDocumentProcessor:
    """Processes business and data analysis documents for Q&A generation"""

    def __init__(self, config):
        self.config = config
        self.quality_filter = ChunkQualityFilter()

    def load_document(self, file_path: Path) -> str:
        """Load document content based on file format"""
        file_path = Path(file_path)

        if file_path.suffix.lower() == ".pdf":
            return self._load_pdf(file_path)
        elif file_path.suffix.lower() == ".docx":
            return self._load_docx(file_path)
        elif file_path.suffix.lower() == ".txt":
            return self._load_txt(file_path)
        elif file_path.suffix.lower() in [".xlsx", ".csv"]:
            return self._load_tabular(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_path.suffix}")

    def _load_pdf(self, file_path: Path) -> str:
        """Extract text from PDF files"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            logger.error(f"Error loading PDF {file_path}: {e}")
            raise

    def _load_docx(self, file_path: Path) -> str:
        """Extract text from DOCX files"""
        try:
            doc = Document(file_path)
            text = ""
            for paragraph in doc.paragraphs:
                text += paragraph.text + "\n"
            return text
        except Exception as e:
            logger.error(f"Error loading DOCX {file_path}: {e}")
            raise

    def _load_txt(self, file_path: Path) -> str:
        """Load text files"""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except Exception as e:
            logger.error(f"Error loading TXT {file_path}: {e}")
            raise

    def _load_tabular(self, file_path: Path) -> str:
        """Convert tabular data to text"""
        try:
            if file_path.suffix.lower() == ".xlsx":
                df = pd.read_excel(file_path)
            else:
                df = pd.read_csv(file_path)

            # Convert to text representation
            text = f"Dataset with {len(df)} rows and {len(df.columns)} columns.\n\n"
            text += "Columns: " + ", ".join(df.columns.tolist()) + "\n\n"
            text += "Sample data:\n" + df.head().to_string()

            return text
        except Exception as e:
            logger.error(f"Error loading tabular file {file_path}: {e}")
            raise

    def _chunk_text(self, text: str, file_path: Path) -> List[Document]:
        """Split text into chunks and create Haystack Document objects"""
        # Clean text
        text = re.sub(r'\s+', ' ', text).strip()
        
        # Detect if text contains Chinese characters
        has_chinese = self._contains_chinese(text)
        
        if has_chinese:
            # For Chinese text, use character-based chunking
            chunks = self._chunk_chinese_text(text, file_path)
        else:
            # For non-Chinese text, use word-based chunking
            chunks = self._chunk_english_text(text, file_path)
        
        return chunks
    
    def _contains_chinese(self, text: str) -> bool:
        """Check if text contains Chinese characters using Unicode ranges"""
        # CJK Unified Ideographs + Extensions A and Compatibility Ideographs
        return re.search(r"[\u3400-\u4DBF\u4E00-\u9FFF\uF900-\uFAFF]", text) is not None
    
    def _chunk_chinese_text(self, text: str, file_path: Path) -> List[Document]:
        """Chunk Chinese text by characters (more appropriate for Chinese)"""
        chunks = []
        
        # Remove extra whitespace but preserve Chinese text structure
        text = re.sub(r'[ \t\n\r]+', ' ', text).strip()
        
        # For Chinese, we can use character count instead of word count
        multiplier = getattr(self.config, 'chinese_chunk_multiplier', 2.0)
        char_chunk_size = int(self.config.chunk_size * multiplier)  # Chinese chars are more dense
        char_overlap = int(self.config.chunk_overlap * multiplier)
        
        for i in range(0, len(text), char_chunk_size - char_overlap):
            chunk_text = text[i:i + char_chunk_size]
            
            if chunk_text.strip():
                # Create Haystack Document
                doc = Document(
                    content=chunk_text,
                    meta={
                        "source": str(file_path),
                        "file_type": file_path.suffix,
                        "chunk_id": f"chunk_{len(chunks) + 1}",
                        "start_char": i,
                        "end_char": min(i + char_chunk_size, len(text)),
                        "language": "chinese",
                        "chunk_type": "character_based"
                    }
                )
                chunks.append(doc)
        
        return chunks
    
    def _chunk_english_text(self, text: str, file_path: Path) -> List[Document]:
        """Chunk English text by words"""
        chunks = []
        
        # Split into words
        words = text.split()
        
        # Create chunks with overlap
        for i in range(0, len(words), self.config.chunk_size - self.config.chunk_overlap):
            chunk_words = words[i:i + self.config.chunk_size]
            chunk_text = ' '.join(chunk_words)
            
            if chunk_text.strip():
                # Create Haystack Document
                doc = Document(
                    content=chunk_text,
                    meta={
                        "source": str(file_path),
                        "file_type": file_path.suffix,
                        "chunk_id": f"chunk_{len(chunks) + 1}",
                        "start_word": i,
                        "end_word": min(i + self.config.chunk_size, len(words)),
                        "language": "english",
                        "chunk_type": "word_based"
                    }
                )
                chunks.append(doc)
        
        return chunks

    def _deduplicate(self, chunks: List[Document]) -> List[Document]:
        seen = set()
        unique = []
        for d in chunks:
            key = (d.content.strip()[:200], d.meta.get("language"))
            if key in seen:
                continue
            seen.add(key)
            unique.append(d)
        return unique

    def _filter_low_quality(self, chunks: List[Document]) -> List[Document]:
        filtered = []
        for d in chunks:
            ok, _ = self.quality_filter.is_acceptable(d)
            if ok:
                filtered.append(d)
        return filtered

    def _limit_chunks(self, chunks: List[Document]) -> List[Document]:
        cap = getattr(self.config, "max_chunks_per_document", 100)
        if len(chunks) <= cap:
            return chunks
        return chunks[:cap]

    def process_document(self, file_path: Path) -> List[Document]:
        """Process document and return chunks"""
        logger.info(f"Processing document: {file_path}")
        content = self.load_document(file_path)
        chunks = self._chunk_text(content, file_path)
        # Deduplicate
        chunks = self._deduplicate(chunks)
        # Filter low-quality
        chunks = self._filter_low_quality(chunks)
        # Cap
        chunks = self._limit_chunks(chunks)
        logger.info(f"Created {len(chunks)} chunks from {file_path}")
        return chunks