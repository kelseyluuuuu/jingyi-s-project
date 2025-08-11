#!/usr/bin/env python3
"""
Simple test script for the Q&A Pipeline components
Tests basic functionality without requiring ML models
"""

import sys
from pathlib import Path

# Add current directory to Python path
sys.path.append(str(Path(__file__).parent))

from Document_Processor import BusinessDocumentProcessor
from Main_Pipeline_Configuration import PipelineConfig


def test_document_processor():
    """Test the document processor with basic functionality"""
    print("🧪 Testing Document Processor...")
    
    try:
        # Create simple config
        config = PipelineConfig(
            chunk_size=100,
            chunk_overlap=20
        )
        
        # Initialize processor
        processor = BusinessDocumentProcessor(config)
        print("   ✓ Document Processor initialized")
        
        # Test with example document
        example_doc = Path("example_document.txt")
        if example_doc.exists():
            # Process document
            chunks = processor.process_document(example_doc)
            print(f"   ✓ Document processed into {len(chunks)} chunks")
            
            # Show first chunk
            if chunks:
                first_chunk = chunks[0]
                print(f"   ✓ First chunk preview: {first_chunk.content[:50]}...")
                print(f"   ✓ Chunk metadata: {first_chunk.meta}")
            
            return True
        else:
            print("   ❌ Example document not found")
            return False
            
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_config():
    """Test configuration loading"""
    print("\n🧪 Testing Configuration...")
    
    try:
        config = PipelineConfig(
            chunk_size=500,
            chunk_overlap=100,
            max_questions_per_chunk=3
        )
        
        print(f"   ✓ Config created: chunk_size={config.chunk_size}")
        print(f"   ✓ Config created: chunk_overlap={config.chunk_overlap}")
        print(f"   ✓ Config created: max_questions={config.max_questions_per_chunk}")
        
        return True
        
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def main():
    """Run simple tests"""
    print("🚀 Simple Q&A Pipeline Test")
    print("=" * 40)
    
    # Test configuration
    config_ok = test_config()
    
    # Test document processor
    processor_ok = test_document_processor()
    
    # Summary
    print("\n" + "=" * 40)
    print("TEST SUMMARY")
    print("=" * 40)
    
    if config_ok:
        print("✓ Configuration: OK")
    else:
        print("❌ Configuration: Failed")
    
    if processor_ok:
        print("✓ Document Processor: OK")
    else:
        print("❌ Document Processor: Failed")
    
    if config_ok and processor_ok:
        print("\n🎉 Basic tests passed! Core components are working.")
        print("\nNext steps:")
        print("1. Install dependencies: pip install -r requirements.txt")
        print("2. Run full test: python test_pipeline.py")
    else:
        print("\n❌ Some tests failed. Check the error messages above.")


if __name__ == "__main__":
    main()

