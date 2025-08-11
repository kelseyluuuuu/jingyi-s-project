#!/usr/bin/env python3
"""
Demo script showing how to use the Q&A Generation Pipeline programmatically
"""

import sys
from pathlib import Path
import json

# Add current directory to Python path
sys.path.append(str(Path(__file__).parent))

from Document_Processor import BusinessDocumentProcessor
from Question_Generator import QuestionGenerator
from Answer_Generator import AnswerGenerator
from Main_Pipeline_Configuration import PipelineConfig


def create_custom_config():
    """Create a custom configuration for the demo"""
    return PipelineConfig(
        chunk_size=600,  # Smaller chunks for demo
        chunk_overlap=100,
        max_questions_per_chunk=2,
        max_answer_length=300
    )


def demo_single_document():
    """Demonstrate processing a single document"""
    print("🎯 Demo: Single Document Processing")
    print("=" * 50)
    
    config = create_custom_config()
    
    # Initialize components
    doc_processor = BusinessDocumentProcessor(config)
    question_gen = QuestionGenerator(config)
    answer_gen = AnswerGenerator(config)
    
    # Process example document
    example_doc = Path("example_document.txt")
    if not example_doc.exists():
        print("❌ Example document not found. Please run the pipeline first.")
        return
    
    print(f"📄 Processing: {example_doc.name}")
    
    # Step 1: Document Processing
    print("\n1️⃣ Document Processing...")
    chunks = doc_processor.process_document(example_doc)
    print(f"   ✓ Created {len(chunks)} chunks")
    
    # Step 2: Question Generation
    print("\n2️⃣ Question Generation...")
    questions = question_gen.generate_questions(chunks)
    print(f"   ✓ Generated {len(questions)} questions")
    
    # Step 3: Answer Generation
    print("\n3️⃣ Answer Generation...")
    qa_pairs = answer_gen.generate_answers(questions, chunks)
    print(f"   ✓ Created {len(qa_pairs)} Q&A pairs")
    
    return qa_pairs


def demo_custom_questions():
    """Demonstrate custom question generation"""
    print("\n🎯 Demo: Custom Question Generation")
    print("=" * 50)
    
    config = create_custom_config()
    doc_processor = BusinessDocumentProcessor(config)
    
    # Process document
    example_doc = Path("example_document.txt")
    if not example_doc.exists():
        return
    
    chunks = doc_processor.process_document(example_doc)
    
    # Custom question templates
    custom_templates = [
        "What is the business impact of {term}?",
        "How can we improve {term}?",
        "What are the risks associated with {term}?",
        "What strategies should we implement for {term}?"
    ]
    
    # Extract key terms from first chunk
    content = chunks[0].content.lower()
    words = content.split()
    key_terms = [word for word in words if len(word) > 5 and word.isalpha()][:3]
    
    print("🔍 Key terms extracted:", ", ".join(key_terms))
    print("\n📝 Custom questions generated:")
    
    for i, template in enumerate(custom_templates):
        for term in key_terms:
            question = template.format(term=term)
            print(f"   {i+1}. {question}")


def demo_output_formats():
    """Demonstrate different output formats"""
    print("\n🎯 Demo: Output Format Options")
    print("=" * 50)
    
    qa_pairs = demo_single_document()
    if not qa_pairs:
        return
    
    # JSON output
    print("\n📊 JSON Output:")
    json_output = {
        "metadata": {
            "total_qa_pairs": len(qa_pairs),
            "generated_at": "2024-01-15T10:30:00"
        },
        "qa_pairs": qa_pairs
    }
    print(json.dumps(json_output, indent=2)[:300] + "...")
    
    # CSV-style output
    print("\n📋 CSV-style Output:")
    print("Question,Answer,Type,Confidence")
    for qa in qa_pairs[:3]:  # Show first 3
        question = qa['question'].replace(',', ';')
        answer = qa['answer'].replace(',', ';')[:50]
        print(f"{question},{answer},{qa['question_type']},{qa['confidence']}")


def demo_batch_processing():
    """Demonstrate batch processing capabilities"""
    print("\n🎯 Demo: Batch Processing Simulation")
    print("=" * 50)
    
    config = create_custom_config()
    doc_processor = BusinessDocumentProcessor(config)
    
    # Simulate multiple documents
    documents = [
        ("financial_report.txt", "Financial performance analysis for Q4 2023..."),
        ("market_analysis.txt", "Market trends and competitive landscape..."),
        ("operational_metrics.txt", "Key performance indicators and benchmarks...")
    ]
    
    print("📚 Processing multiple documents:")
    
    for doc_name, content in documents:
        print(f"\n   📄 {doc_name}")
        
        # Create temporary document
        temp_doc = Path(f"temp_{doc_name}")
        with open(temp_doc, 'w') as f:
            f.write(content)
        
        try:
            chunks = doc_processor.process_document(temp_doc)
            print(f"      ✓ {len(chunks)} chunks created")
            
            # Clean up
            temp_doc.unlink()
            
        except Exception as e:
            print(f"      ❌ Error: {e}")


def main():
    """Run all demos"""
    print("🚀 Q&A Generation Pipeline Demo")
    print("=" * 60)
    
    try:
        # Demo 1: Single document processing
        demo_single_document()
        
        # Demo 2: Custom question generation
        demo_custom_questions()
        
        # Demo 3: Output formats
        demo_output_formats()
        
        # Demo 4: Batch processing
        demo_batch_processing()
        
        print("\n" + "=" * 60)
        print("🎉 Demo completed successfully!")
        print("\n💡 Next steps:")
        print("   1. Install dependencies: pip install -r requirements.txt")
        print("   2. Test the pipeline: python test_pipeline.py")
        print("   3. Run with your documents: python main.py your_document.pdf")
        
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        print("Please check that all dependencies are installed and files are present.")


if __name__ == "__main__":
    main()

