# Quick Start: GPU-Accelerated Embeddings

## TL;DR

```bash
# 1. Use GPU embedder (already converted)
python -c "from src.embedder_onnx import ONNXEmbedder; e = ONNXEmbedder(); print(e.encode('테스트').shape)"

# 2. Run benchmark
python benchmark_cpu_vs_gpu.py

# 3. Update your code
# Change: from src.embedder import Embedder
# To:     from src.embedder_onnx import ONNXEmbedder
```

## Performance at a Glance

| Operation | CPU | GPU | Speedup |
|-----------|-----|-----|---------|
| 100 chunks | 4.86s | 1.47s | **3.3x** |
| 1000 chunks | ~88s | ~27s | **3.3x** |

## Basic Usage

### Initialize

```python
from src.embedder_onnx import ONNXEmbedder

embedder = ONNXEmbedder(use_gpu=True)
# Active provider: CUDAExecutionProvider ✓
```

### Encode Text

```python
# Single text
embedding = embedder.encode("2024년 매출액")
# Output: (768,)

# Multiple texts
embeddings = embedder.encode([
    "매출이 증가했습니다",
    "영업이익이 성장했습니다"
])
# Output: (2, 768)
```

### Search

```python
query = "수익이 늘었나요?"
candidates = [
    "매출이 20% 증가했습니다",
    "직원을 채용했습니다",
    "오늘 날씨가 좋습니다"
]

results = embedder.find_most_similar(query, candidates, top_k=2)
for idx, text, score in results:
    print(f"{text}: {score:.3f}")
```

## Integration Examples

### Replace CPU Embedder

```python
# Before (CPU version)
from src.embedder import Embedder
embedder = Embedder(model_name='ko-sroberta', device='cpu')
embeddings = embedder.encode(texts)

# After (GPU version)
from src.embedder_onnx import ONNXEmbedder
embedder = ONNXEmbedder(use_gpu=True)
embeddings = embedder.encode(texts)  # Same API!
```

### E2E Pipeline

```python
from src.document_loader import load_pdf
from src.chunker import split_text
from src.embedder_onnx import ONNXEmbedder

# Load & chunk
text = load_pdf("document.pdf")
chunks = split_text(text, chunk_size=500)

# GPU-accelerated embedding
embedder = ONNXEmbedder(use_gpu=True)
embeddings = embedder.encode(chunks)  # Fast!
```

## Configuration

### Batch Size (Default: 32)

```python
# Larger batch = faster (if enough VRAM)
embedder = ONNXEmbedder(batch_size=64)

# Smaller batch = less memory
embedder = ONNXEmbedder(batch_size=16)
```

### CPU Fallback

```python
# Automatically uses CPU if GPU unavailable
embedder = ONNXEmbedder(use_gpu=False)
```

## Troubleshooting

### Check GPU Status

```python
embedder = ONNXEmbedder(use_gpu=True)
info = embedder.get_model_info()
print(info['active_provider'])
# Should show: CUDAExecutionProvider
```

### Verify ONNX Model Exists

```bash
ls models/onnx/
# Should see: ko-sroberta.onnx (442.7 MB)
```

If missing, run:
```bash
python convert_to_onnx.py
```

## Performance Tips

1. **Batch operations** - Process multiple texts together
   ```python
   # Good: Single call
   embeddings = embedder.encode(many_texts)

   # Bad: Many calls
   for text in many_texts:
       embedding = embedder.encode(text)
   ```

2. **Reuse embedder** - Don't recreate for each operation
   ```python
   # Good: One instance
   embedder = ONNXEmbedder()
   for batch in batches:
       embedder.encode(batch)

   # Bad: Multiple instances
   for batch in batches:
       embedder = ONNXEmbedder()  # Slow!
       embedder.encode(batch)
   ```

3. **Monitor GPU usage**
   ```bash
   nvidia-smi -l 1  # Watch GPU utilization
   ```

## Files Reference

| File | Purpose |
|------|---------|
| `src/embedder_onnx.py` | GPU embedder class |
| `models/onnx/ko-sroberta.onnx` | Converted ONNX model |
| `models/onnx/tokenizer_config.json` | Tokenizer config |
| `benchmark_cpu_vs_gpu.py` | Performance testing |

## Next Steps

1. ✅ GPU working → Use `ONNXEmbedder` in production
2. 📝 Update `test_e2e_pipeline.py` to use GPU
3. 🚀 Build ChromaDB integration (Stage 1)
4. 🔍 Implement semantic search with GPU embeddings

---

**Need more details?** See `GPU_OPTIMIZATION_RESULTS.md`
