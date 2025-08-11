#!/usr/bin/env python3
"""
Test script for Chinese document processing in the Q&A Pipeline
"""

import sys
from pathlib import Path

# Add current directory to Python path
sys.path.append(str(Path(__file__).parent))

from Document_Processor import BusinessDocumentProcessor
from Question_Generator import QuestionGenerator
from Answer_Generator import AnswerGenerator
from Main_Pipeline_Configuration import PipelineConfig


def test_chinese_document_processing():
    """Test Chinese document processing capabilities"""
    print("🧪 Testing Chinese Document Processing...")
    print("=" * 50)
    
    try:
        # Create configuration optimized for Chinese text
        config = PipelineConfig(
            chunk_size=200,  # Smaller chunks for Chinese (more dense)
            chunk_overlap=50,
            max_questions_per_chunk=3
        )
        
        # Initialize processor
        processor = BusinessDocumentProcessor(config)
        print("   ✓ Document Processor initialized")
        
        # Test with Chinese document
        chinese_doc = Path("chinese_example.txt")
        if chinese_doc.exists():
            # Process document
            chunks = processor.process_document(chinese_doc)
            print(f"   ✓ Chinese document processed into {len(chunks)} chunks")
            
            # Check chunk metadata
            for i, chunk in enumerate(chunks[:2]):  # Show first 2 chunks
                print(f"   ✓ Chunk {i+1}:")
                print(f"      Language: {chunk.meta.get('language', 'unknown')}")
                print(f"      Type: {chunk.meta.get('chunk_type', 'unknown')}")
                print(f"      Preview: {chunk.content[:50]}...")
            
            return chunks
        else:
            print("   ❌ Chinese example document not found")
            return None
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return None


def test_chinese_question_generation(chunks):
    """Test Chinese question generation"""
    if not chunks:
        return None
        
    print("\n🧪 Testing Chinese Question Generation...")
    print("=" * 50)
    
    try:
        config = PipelineConfig(max_questions_per_chunk=3)
        question_gen = QuestionGenerator(config)
        
        # Generate questions for Chinese chunks
        questions = question_gen.generate_questions(chunks[:2])
        print(f"   ✓ Generated {len(questions)} questions")
        
        # Show sample questions
        for i, q in enumerate(questions[:3]):
            print(f"   Q{i+1}: {q['question']}")
            print(f"      Language: {q.get('language', 'unknown')}")
            print(f"      Type: {q['question_type']}")
        
        return questions
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return None


def test_chinese_answer_generation(questions, chunks):
    """Test Chinese answer generation"""
    if not questions or not chunks:
        return None
        
    print("\n🧪 Testing Chinese Answer Generation...")
    print("=" * 50)
    
    try:
        config = PipelineConfig(max_answer_length=200)
        answer_gen = AnswerGenerator(config)
        
        # Generate answers for Chinese questions
        qa_pairs = answer_gen.generate_answers(questions[:3], chunks)
        print(f"   ✓ Generated {len(qa_pairs)} Q&A pairs")
        
        # Show sample Q&A pairs
        for i, qa in enumerate(qa_pairs[:2]):
            print(f"   Q&A {i+1}:")
            print(f"      Q: {qa['question']}")
            print(f"      A: {qa['answer'][:100]}...")
        
        return qa_pairs
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return None


def test_language_detection():
    """Test language detection functionality"""
    print("\n🧪 Testing Language Detection...")
    print("=" * 50)
    
    try:
        config = PipelineConfig(chunk_size=100, chunk_overlap=20)
        processor = BusinessDocumentProcessor(config)
        
        # Test English document
        english_doc = Path("example_document.txt")
        if english_doc.exists():
            english_chunks = processor.process_document(english_doc)
            if english_chunks:
                lang = english_chunks[0].meta.get('language', 'unknown')
                print(f"   ✓ English document detected as: {lang}")
        
        # Test Chinese document
        chinese_doc = Path("chinese_example.txt")
        if chinese_doc.exists():
            chinese_chunks = processor.process_document(chinese_doc)
            if chinese_chunks:
                lang = chinese_chunks[0].meta.get('language', 'unknown')
                print(f"   ✓ Chinese document detected as: {lang}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def main():
    """Run Chinese language tests"""
    print("🚀 Chinese Language Q&A Pipeline Test")
    print("=" * 60)
    
    # Test language detection
    lang_ok = test_language_detection()
    
    # Test Chinese document processing
    chunks = test_chinese_document_processing()
    
    # Test Chinese question generation
    questions = test_chinese_question_generation(chunks)
    
    # Test Chinese answer generation
    qa_pairs = test_chinese_answer_generation(questions, chunks)
    
    # Summary
    print("\n" + "=" * 60)
    print("CHINESE LANGUAGE TEST SUMMARY")
    print("=" * 60)
    
    if lang_ok:
        print("✓ Language Detection: OK")
    else:
        print("❌ Language Detection: Failed")
    
    if chunks:
        print(f"✓ Chinese Document Processing: {len(chunks)} chunks created")
    else:
        print("❌ Chinese Document Processing: Failed")
    
    if questions:
        print(f"✓ Chinese Question Generation: {len(questions)} questions created")
    else:
        print("❌ Chinese Question Generation: Failed")
    
    if qa_pairs:
        print(f"✓ Chinese Answer Generation: {len(qa_pairs)} Q&A pairs created")
    else:
        print("❌ Chinese Answer Generation: Failed")
    
    if lang_ok and chunks and questions and qa_pairs:
        print("\n🎉 All Chinese language tests passed!")
        print("\n✅ Your pipeline now supports Chinese documents!")
        print("\nNext steps:")
        print("1. Try with your Chinese documents")
        print("2. Customize Chinese question templates")
        print("3. Adjust chunk sizes for Chinese text density")
    else:
        print("\n❌ Some Chinese language tests failed. Check the error messages above.")


if __name__ == "__main__":
    main()

