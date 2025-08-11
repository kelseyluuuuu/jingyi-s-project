# 🚀 Quick Start Guide

Get your Q&A Pipeline running in 5 minutes!

## ⚡ Super Quick Start

### 1. Run the Installer
```bash
# macOS/Linux
./install.sh

# Windows
install.bat
```

### 2. Test It Works
```bash
python3 simple_test.py
```

### 3. Process Your First Document
```bash
python3 main.py example_document.txt
```

## 🎯 What You Get

- **4 chunks** from your document
- **12 Q&A pairs** automatically generated
- **JSON output** with metadata and confidence scores
- **Multiple formats** supported (PDF, DOCX, TXT, Excel, CSV)

## 📁 File Structure

```
QA/
├── main.py                    # 🎮 Main pipeline script
├── Document_Processor.py      # 📄 Document loading & chunking
├── Question_Generator.py      # ❓ Question generation
├── Answer_Generator.py        # 💡 Answer generation
├── simple_test.py            # 🧪 Basic functionality test
├── test_pipeline.py          # 🔬 Full pipeline test
├── demo.py                   # 🎪 Interactive demo
├── install.sh                # 🐧 macOS/Linux installer
├── install.bat               # 🪟 Windows installer
├── requirements.txt          # 📦 Dependencies
└── example_document.txt      # 📋 Sample document
```

## 🎮 Usage Examples

### Basic Usage
```bash
python3 main.py document.pdf
```

### Advanced Options
```bash
python3 main.py documents/ \
    --chunk-size 800 \
    --chunk-overlap 150 \
    --max-questions 5 \
    --output results.json
```

### Batch Processing
```bash
python3 main.py *.pdf *.docx
```

## 🔧 Customization

### Adjust Chunk Size
```python
config = PipelineConfig(
    chunk_size=500,      # Words per chunk
    chunk_overlap=100    # Overlap between chunks
)
```

### Change Question Types
```python
question_types = [
    "analytical", "comparative", "causal",
    "predictive", "descriptive", "evaluative"
]
```

## 🚨 Troubleshooting

### Import Error?
```bash
pip install --upgrade haystack
```

### Memory Issues?
```bash
python3 main.py document.pdf --chunk-size 500
```

### Need Help?
```bash
python3 demo.py
```

## 🎉 You're Ready!

Your Q&A Pipeline is now working! Process business documents, financial reports, market analyses, and more to automatically generate insightful Q&A pairs.

**Next Steps:**
1. Try with your own documents
2. Customize the question templates
3. Integrate with your existing workflows
4. Scale up for batch processing

---

*Need more help? Check the full README.md for detailed documentation.*

