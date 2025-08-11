#!/usr/bin/env python3
"""
Question Answer Generation Pipeline using Haystack Framework
Automatically extracts Q&A pairs from business and data-analysis documents
"""

import logging
import argparse
from pathlib import Path
from typing import List, Dict, Any
import json
from datetime import datetime

from Document_Processor import BusinessDocumentProcessor
from Question_Generator import QuestionGenerator
from Answer_Generator import AnswerGenerator
from Main_Pipeline_Configuration import PipelineConfig

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class QAGenerationPipeline:
    """Main pipeline for generating Q&A pairs from documents"""
    
    def __init__(self, config: PipelineConfig):
        self.config = config
        self.document_processor = BusinessDocumentProcessor(config)
        self.question_generator = QuestionGenerator(config)
        self.answer_generator = AnswerGenerator(config)
        
    def process_documents(self, document_paths: List[Path]) -> List[Dict[str, Any]]:
        """Process multiple documents and generate Q&A pairs"""
        all_qa_pairs = []
        for doc_path in document_paths:
            try:
                logger.info(f"Processing document: {doc_path}")
                
                # Process document into chunks
                document_chunks = self.document_processor.process_document(doc_path)
                
                # Generate questions for each chunk
                questions = self.question_generator.generate_questions(document_chunks)
                
                # Generate answers for each question
                qa_pairs = self.answer_generator.generate_answers(questions, document_chunks)
                
                all_qa_pairs.extend(qa_pairs)
                
                logger.info(f"Generated {len(qa_pairs)} Q&A pairs from {doc_path}")
                
            except Exception as e:
                logger.error(f"Error processing document {doc_path}: {e}")
                continue
                
        return all_qa_pairs
    
    def save_results(self, qa_pairs: List[Dict[str, Any]], output_path: Path = None):
        """Save Q&A pairs to output file"""
        if output_path is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = self.config.output_directory / f"qa_pairs_{timestamp}.json"
        
        # Ensure output directory exists
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Prepare output data
        output_data = {
            "metadata": {
                "generated_at": datetime.now().isoformat(),
                "total_qa_pairs": len(qa_pairs),
                "pipeline_config": {
                    "chunk_size": self.config.chunk_size,
                    "chunk_overlap": self.config.chunk_overlap,
                    "max_questions_per_chunk": self.config.max_questions_per_chunk
                }
            },
            "qa_pairs": qa_pairs
        }
        
        # Save to file
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Results saved to: {output_path}")
        return output_path


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Q&A Generation Pipeline")
    parser.add_argument("documents", nargs="+", help="Paths to documents to process")
    parser.add_argument("--output", "-o", help="Output file path")
    parser.add_argument("--chunk-size", type=int, default=1000, help="Document chunk size")
    parser.add_argument("--chunk-overlap", type=int, default=200, help="Chunk overlap")
    parser.add_argument("--max-questions", type=int, default=3, help="Max questions per chunk")
    
    args = parser.parse_args()
    
    # Create configuration
    config = PipelineConfig(
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
        max_questions_per_chunk=args.max_questions
    )
    
    # Initialize pipeline
    pipeline = QAGenerationPipeline(config)
    
    # Process documents
    document_paths = [Path(p) for p in args.documents]
    
    # Validate document paths
    valid_paths = []
    for doc_path in document_paths:
        if doc_path.exists():
            valid_paths.append(doc_path)
        else:
            logger.warning(f"Document not found: {doc_path}")
    
    if not valid_paths:
        logger.error("No valid documents found")
        return
    
    # Generate Q&A pairs
    logger.info(f"Starting Q&A generation for {len(valid_paths)} documents")
    qa_pairs = pipeline.process_documents(valid_paths)
    
    # Save results
    output_path = Path(args.output) if args.output else None
    saved_path = pipeline.save_results(qa_pairs, output_path)
    
    # Print summary
    print(f"\n{'='*50}")
    print(f"Q&A Generation Complete!")
    print(f"{'='*50}")
    print(f"Documents processed: {len(valid_paths)}")
    print(f"Total Q&A pairs generated: {len(qa_pairs)}")
    print(f"Results saved to: {saved_path}")
    
    # Show sample Q&A pairs
    if qa_pairs:
        print(f"\nSample Q&A pairs:")
        print(f"{'-'*50}")
        for i, qa in enumerate(qa_pairs[:3]):  # Show first 3
            print(f"{i+1}. Q: {qa['question']}")
            print(f"   A: {qa['answer'][:100]}...")
            print(f"   Type: {qa['question_type']} | Confidence: {qa['confidence']}")
            print()


if __name__ == "__main__":
    main()
