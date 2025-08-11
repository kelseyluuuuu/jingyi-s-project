# 🇨🇳 Chinese Language Support

Your Q&A Generation Pipeline now fully supports Chinese documents! This guide explains how to use the pipeline with Chinese business and data analysis documents.

## ✨ Features

### 🔍 **Automatic Language Detection**
- Automatically detects Chinese vs. English text
- Applies appropriate processing strategies for each language
- No manual configuration required

### 📝 **Chinese-Optimized Chunking**
- **Character-based chunking** for Chinese text (more appropriate than word-based)
- **Configurable density multiplier** for Chinese text (default: 2.0x)
- **Smart overlap** to maintain context between chunks

### ❓ **Chinese Question Templates**
- **8 specialized Chinese question templates** covering:
  - 主要影响因素 (Key factors)
  - 业务表现影响 (Business impact)
  - 趋势观察 (Trend observation)
  - 决策影响 (Decision implications)
  - 优化策略 (Optimization strategies)
  - 关键因素 (Critical factors)
  - 发展前景 (Development prospects)
  - 现状评估 (Current status assessment)

### 💡 **Chinese Answer Generation**
- **Language-aware responses** in Chinese
- **Contextual answers** based on document content
- **Template-based fallback** for reliable results

## 🚀 Quick Start with Chinese Documents

### 1. **Process Chinese Document**
```bash
python3 main.py chinese_example.txt
```

### 2. **Test Chinese Support**
```bash
python3 test_chinese.py
```

### 3. **Customize for Chinese**
```python
config = PipelineConfig(
    chunk_size=200,                    # Smaller for Chinese
    chinese_chunk_multiplier=2.0,      # Chinese text density
    prefer_template_questions_for_chinese=True  # Better results
)
```

## 📊 Configuration Options

### **Chinese-Specific Settings**
```python
@dataclass
class PipelineConfig:
    # Chinese text processing
    chinese_chunk_multiplier: float = 2.0
    prefer_template_questions_for_chinese: bool = True
    
    # Standard settings
    chunk_size: int = 1000
    chunk_overlap: int = 200
```

### **Recommended Settings for Chinese**
```python
# For dense Chinese business documents
config = PipelineConfig(
    chunk_size=300,        # Smaller chunks
    chunk_overlap=75,      # Moderate overlap
    chinese_chunk_multiplier=2.5,  # Higher density
    prefer_template_questions_for_chinese=True
)
```

## 🔧 How It Works

### **1. Language Detection**
```python
def _contains_chinese(self, text: str) -> bool:
    """Check if text contains Chinese characters"""
    for char in text:
        if unicodedata.name(char, '').startswith('CJK'):
            return True
    return False
```

### **2. Chinese Chunking Strategy**
- **Character-based**: Splits by character count (not words)
- **Density adjustment**: Chinese text is ~2x more dense than English
- **Context preservation**: Maintains semantic coherence

### **3. Chinese Question Generation**
- **Template-based approach**: More reliable for Chinese
- **Key term extraction**: Identifies important Chinese concepts
- **Contextual questions**: Based on document content

## 📁 Supported Chinese Document Types

### **Text Files (.txt)**
- ✅ UTF-8 encoding
- ✅ Simplified Chinese (简体中文)
- ✅ Traditional Chinese (繁體中文)
- ✅ Mixed Chinese-English content

### **Word Documents (.docx)**
- ✅ Chinese text extraction
- ✅ Preserves formatting
- ✅ Handles complex layouts

### **PDF Files (.pdf)**
- ✅ Chinese text extraction
- ✅ Multi-page support
- ✅ Table and chart text

### **Excel Files (.xlsx, .csv)**
- ✅ Chinese column headers
- ✅ Chinese cell content
- ✅ Mixed language data

## 🎯 Example Output

### **Chinese Q&A Pairs**
```json
{
  "question": "数字化转型的主要影响因素是什么？",
  "answer": "根据分析，主要影响因素包括：我们2023年第四季度的绩效分析显示，关键业务指标有显著改善...",
  "question_type": "analytical",
  "language": "chinese",
  "confidence": 0.8
}
```

### **Chinese Chunk Metadata**
```json
{
  "language": "chinese",
  "chunk_type": "character_based",
  "start_char": 0,
  "end_char": 400,
  "chunk_id": "chunk_1"
}
```

## 🚨 Best Practices

### **1. Document Preparation**
- Use **UTF-8 encoding** for text files
- Ensure **proper Chinese fonts** in Word/PDF
- **Clean formatting** for better processing

### **2. Chunk Size Optimization**
- **Smaller chunks** for dense Chinese text
- **Higher overlap** for context preservation
- **Test with sample documents** first

### **3. Question Quality**
- **Template questions** work better for Chinese
- **Customize templates** for your domain
- **Validate output** for accuracy

## 🔍 Troubleshooting

### **Common Issues**

1. **Encoding Problems**
   ```bash
   # Ensure UTF-8 encoding
   file -i your_document.txt
   ```

2. **Poor Chunking**
   ```python
   # Adjust Chinese chunk multiplier
   config.chinese_chunk_multiplier = 3.0
   ```

3. **Question Quality**
   ```python
   # Force template questions for Chinese
   config.prefer_template_questions_for_chinese = True
   ```

### **Performance Tips**
- **Reduce chunk size** for large Chinese documents
- **Use template questions** for faster processing
- **Batch process** multiple documents

## 🌟 Advanced Features

### **Custom Chinese Templates**
```python
chinese_templates = [
    "关于{term}，我们需要考虑哪些关键因素？",
    "{term}的发展前景如何？",
    "如何评估{term}的当前状况？",
    # Add your custom templates
]
```

### **Domain-Specific Chinese Questions**
```python
# Financial domain
financial_templates = [
    "{term}的财务表现如何？",
    "{term}对盈利能力有什么影响？",
    "如何优化{term}的成本结构？"
]
```

## 📚 Examples

### **Sample Chinese Documents**
- `chinese_example.txt` - Business performance report
- Create your own Chinese documents
- Test with various content types

### **Test Scripts**
- `test_chinese.py` - Comprehensive Chinese testing
- `simple_test.py` - Basic functionality test
- `demo.py` - Interactive examples

## 🎉 You're Ready!

Your Q&A pipeline now supports Chinese documents with:
- ✅ **Automatic language detection**
- ✅ **Chinese-optimized processing**
- ✅ **High-quality Chinese Q&A generation**
- ✅ **Flexible configuration options**

**Start processing your Chinese documents today!**

---

*Need help? Check the main README.md or run `python3 test_chinese.py`*

