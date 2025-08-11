# Question Answer Generation Pipeline

A simple yet powerful pipeline built with the Haystack framework to automatically extract Q&A pairs from business and data-analysis documents.

## Features

- **Multi-format Support**: Handles PDF, DOCX, TXT, Excel, and CSV files
- **Multi-language Support**: **Full Chinese language support** with automatic detection
- **Intelligent Chunking**: Breaks documents into manageable chunks with configurable overlap
- **Language-optimized Processing**: Character-based chunking for Chinese, word-based for English
- **ML-powered Q&A Generation**: Uses transformer models to generate contextual questions and answers
- **Fallback Mechanisms**: Template-based generation when ML models are unavailable
- **Configurable Pipeline**: Easy-to-modify parameters for different use cases
- **Structured Output**: JSON format with metadata and confidence scores

## Architecture

The pipeline consists of three main components:

1. **Document Processor** (`Document_Processor.py`): Handles document loading and chunking
2. **Question Generator** (`Question_Generator.py`): Creates analytical questions from document chunks
3. **Answer Generator** (`Answer_Generator.py`): Generates contextual answers for each question

## Installation

### Quick Start (Recommended)

**macOS/Linux:**
```bash
./install.sh
```

**Windows:**
```cmd
install.bat
```

### Manual Installation

1. Clone or download the project files
2. Create a virtual environment (recommended):
   ```bash
   python3 -m venv qa_env
   source qa_env/bin/activate  # macOS/Linux
   # or
   qa_env\Scripts\activate.bat  # Windows
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Quick Start

### Basic Usage

Process a single document:
```bash
python main.py example_document.txt
```

Process multiple documents:
```bash
python main.py document1.pdf document2.docx report.xlsx
```

### Advanced Options

```bash
python main.py documents/ \
    --chunk-size 800 \
    --chunk-overlap 150 \
    --max-questions 5 \
    --output results.json
```

### Parameters

- `--chunk-size`: Number of words per document chunk (default: 1000)
- `--chunk-overlap`: Overlap between chunks in words (default: 200)
- `--max-questions`: Maximum questions per chunk (default: 3)
- `--output`: Custom output file path

## Example Output

The pipeline generates structured Q&A pairs:

```json
{
  "metadata": {
    "generated_at": "2024-01-15T10:30:00",
    "total_qa_pairs": 12,
    "pipeline_config": {
      "chunk_size": 1000,
      "chunk_overlap": 200,
      "max_questions_per_chunk": 3
    }
  },
  "qa_pairs": [
    {
      "question": "What are the key factors affecting revenue growth?",
      "answer": "Based on the analysis, the key factors contributing to this are: Our Q4 2023 performance analysis reveals significant improvements in key business metrics, with revenue growth of 15% year-over-year...",
      "question_type": "analytical",
      "confidence": 0.8,
      "source": "example_document.txt",
      "chunk_id": "chunk_1"
    }
  ]
}
```

## Supported Document Types

- **PDF**: Text extraction using PyPDF2
- **DOCX**: Microsoft Word documents
- **TXT**: Plain text files
- **Excel**: XLSX and CSV files
- **CSV**: Comma-separated values

## Language Support

### **English Documents**
- Word-based chunking
- Standard Q&A generation
- ML model support

### **Chinese Documents** 🇨🇳
- **Automatic language detection**
- Character-based chunking (more appropriate for Chinese)
- **8 specialized Chinese question templates**
- Chinese answer generation
- **Optimized for business and data analysis documents**

*For detailed Chinese language support, see [CHINESE_SUPPORT.md](CHINESE_SUPPORT.md)*

## Configuration

Modify `Main_Pipeline_Configuration.py` to adjust:

- Document processing parameters
- Model configurations
- Quality thresholds
- Output settings

## Customization

### Adding New Document Types

Extend the `BusinessDocumentProcessor` class:

```python
def _load_custom_format(self, file_path: Path) -> str:
    # Your custom loading logic here
    pass
```

### Custom Question Templates

Modify the `_generate_template_questions` method in `Question_Generator.py`:

```python
templates = [
    "What are the implications of {term}?",
    "How can we optimize {term}?",
    # Add your custom templates
]
```

### Answer Generation Logic

Customize the `Answer_Generator.py` to implement domain-specific answer generation strategies.

## Troubleshooting

### Common Issues

1. **Import Errors**: 
   - If you get `ModuleNotFoundError: No module named 'haystack.nodes'`, make sure you're using Haystack version 1.21.0 or higher
   - Run: `pip install --upgrade haystack`

2. **Model Loading Errors**: The pipeline automatically falls back to template-based generation
3. **Memory Issues**: Reduce chunk size for large documents
4. **File Format Errors**: Ensure documents are in supported formats

### Testing Your Installation

1. **Basic Test** (no ML models required):
   ```bash
   python3 simple_test.py
   ```

2. **Full Test** (requires ML models):
   ```bash
   python3 test_pipeline.py
   ```

3. **Demo** (interactive examples):
   ```bash
   python3 demo.py
   ```

### Performance Tips

- Use smaller chunk sizes for faster processing
- Reduce overlap for memory efficiency
- Process documents in batches for large datasets

## Dependencies

- **Haystack**: Core framework for document processing
- **Transformers**: Hugging Face models for Q&A generation
- **PyTorch**: Deep learning backend
- **Pandas**: Data manipulation for tabular files
- **python-docx**: Microsoft Word document processing
- **PyPDF2**: PDF text extraction

## License

This project is provided as-is for educational and research purposes.

## Contributing

Feel free to extend the pipeline with:
- New document format support
- Enhanced question generation strategies
- Better answer quality assessment
- Integration with external APIs
