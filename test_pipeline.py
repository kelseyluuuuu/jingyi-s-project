#!/usr/bin/env python3
"""
Test script for the Q&A Generation Pipeline
"""

import sys
from pathlib import Path

# Add current directory to Python path
sys.path.append(str(Path(__file__).parent))

from Document_Processor import BusinessDocumentProcessor
from Question_Generator import QuestionGenerator
from Answer_Generator import AnswerGenerator
from Main_Pipeline_Configuration import PipelineConfig


def test_pipeline_components():
    """Test individual pipeline components"""
    print("Testing Q&A Pipeline Components...")
    print("=" * 50)
    
    # Create configuration
    config = PipelineConfig(
        chunk_size=500,
        chunk_overlap=100,
        max_questions_per_chunk=2
    )
    
    try:
        # Test Document Processor
        print("1. Testing Document Processor...")
        doc_processor = BusinessDocumentProcessor(config)
        print("   ✓ Document Processor initialized successfully")
        
        # Test Question Generator
        print("2. Testing Question Generator...")
        question_gen = QuestionGenerator(config)
        print("   ✓ Question Generator initialized successfully")
        
        # Test Answer Generator
        print("3. Testing Answer Generator...")
        answer_gen = AnswerGenerator(config)
        print("   ✓ Answer Generator initialized successfully")
        
        print("\nAll components initialized successfully!")
        return True
        
    except Exception as e:
        print(f"   ✗ Error: {e}")
        return False


def test_document_processing():
    """Test document processing with example document"""
    print("\nTesting Document Processing...")
    print("=" * 50)
    
    config = PipelineConfig(chunk_size=300, chunk_overlap=50)
    doc_processor = BusinessDocumentProcessor(config)
    
    # Test with example document
    example_doc = Path("example_document.txt")
    if example_doc.exists():
        try:
            chunks = doc_processor.process_document(example_doc)
            print(f"✓ Document processed into {len(chunks)} chunks")
            
            # Show first chunk
            if chunks:
                first_chunk = chunks[0]
                print(f"   First chunk preview: {first_chunk.content[:100]}...")
                print(f"   Chunk metadata: {first_chunk.meta}")
            
            return chunks
        except Exception as e:
            print(f"✗ Error processing document: {e}")
            return None
    else:
        print("✗ Example document not found")
        return None


def test_question_generation(chunks):
    """Test question generation"""
    if not chunks:
        return None
        
    print("\nTesting Question Generation...")
    print("=" * 50)
    
    config = PipelineConfig(max_questions_per_chunk=2)
    question_gen = QuestionGenerator(config)
    
    try:
        questions = question_gen.generate_questions(chunks[:2])  # Test with first 2 chunks
        print(f"✓ Generated {len(questions)} questions")
        
        # Show sample questions
        for i, q in enumerate(questions[:3]):
            print(f"   Q{i+1}: {q['question']}")
            print(f"      Type: {q['question_type']}, Confidence: {q['confidence']}")
        
        return questions
    except Exception as e:
        print(f"✗ Error generating questions: {e}")
        return None


def test_answer_generation(questions, chunks):
    """Test answer generation"""
    if not questions or not chunks:
        return None
        
    print("\nTesting Answer Generation...")
    print("=" * 50)
    
    config = PipelineConfig(max_answer_length=200)
    answer_gen = AnswerGenerator(config)
    
    try:
        qa_pairs = answer_gen.generate_answers(questions[:3], chunks)  # Test with first 3 questions
        print(f"✓ Generated {len(qa_pairs)} Q&A pairs")
        
        # Show sample Q&A pairs
        for i, qa in enumerate(qa_pairs[:2]):
            print(f"   Q&A {i+1}:")
            print(f"      Q: {qa['question']}")
            print(f"      A: {qa['answer'][:100]}...")
        
        return qa_pairs
    except Exception as e:
        print(f"✗ Error generating answers: {e}")
        return None


def main():
    """Run all tests"""
    print("Q&A Pipeline Component Tests")
    print("=" * 60)
    
    # Test component initialization
    if not test_pipeline_components():
        print("\n❌ Component initialization failed. Check dependencies.")
        return
    
    # Test document processing
    chunks = test_document_processing()
    
    # Test question generation
    questions = test_question_generation(chunks)
    
    # Test answer generation
    qa_pairs = test_answer_generation(questions, chunks)
    
    # Summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    
    if chunks:
        print(f"✓ Document Processing: {len(chunks)} chunks created")
    else:
        print("✗ Document Processing: Failed")
    
    if questions:
        print(f"✓ Question Generation: {len(questions)} questions created")
    else:
        print("✗ Question Generation: Failed")
    
    if qa_pairs:
        print(f"✓ Answer Generation: {len(qa_pairs)} Q&A pairs created")
    else:
        print("✗ Answer Generation: Failed")
    
    if chunks and questions and qa_pairs:
        print("\n🎉 All tests passed! Pipeline is ready to use.")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run the pipeline: python main.py example_document.txt")
    else:
        print("\n❌ Some tests failed. Check the error messages above.")


if __name__ == "__main__":
    main()

