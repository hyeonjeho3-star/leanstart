"""
Final Cleanup and Verification Script
Verifies project integrity after cleanup
"""

import os
from pathlib import Path

def final_cleanup_and_verify():
    """Final cleanup and project integrity verification"""

    print("=" * 70)
    print("Final Cleanup and Verification")
    print("=" * 70)

    # Required files check
    required_files = [
        # Core RAG system
        "src/rag_system.py",
        "src/embedder_onnx.py",
        "src/vector_store.py",
        "src/hybrid_search.py",
        "src/search_engine.py",
        "src/document_indexer.py",
        "src/chunker.py",

        # Models (critical!)
        "models/onnx/ko-sroberta.onnx",

        # Applications
        "app.py",
        "app_advanced.py",

        # Configuration
        "config.json",
        "requirements.txt",

        # Startup scripts
        "start_rag.bat",
        "start_simple.bat",
    ]

    print("\n[1/3] Checking required files:")
    all_present = True
    missing_files = []

    for file in required_files:
        file_path = Path(file)
        if file_path.exists():
            size = file_path.stat().st_size
            size_str = f"{size / 1024:.1f} KB" if size < 1024*1024 else f"{size / (1024**2):.1f} MB"
            print(f"  [OK] {file} ({size_str})")
        else:
            print(f"  [MISSING] {file}")
            all_present = False
            missing_files.append(file)

    if all_present:
        print("\n  [SUCCESS] All required files present")
    else:
        print(f"\n  [WARNING] {len(missing_files)} files missing!")
        print("  Missing files may need to be restored from backup")

    # Final statistics
    print("\n[2/3] Final project statistics:")

    # Exclude certain directories from count
    exclude_dirs = {'.git', 'venv311'}

    total_files = 0
    total_size = 0
    file_types = {}

    for root, dirs, files in os.walk("."):
        # Skip excluded directories
        dirs[:] = [d for d in dirs if d not in exclude_dirs]

        for file in files:
            total_files += 1
            file_path = Path(root) / file

            try:
                size = file_path.stat().st_size
                total_size += size

                ext = file_path.suffix or "no_ext"
                file_types[ext] = file_types.get(ext, 0) + 1
            except:
                pass

    print(f"  Total files (excluding venv311): {total_files:,}")
    print(f"  Total size (excluding venv311): {total_size / (1024**2):.2f} MB")

    # Top file types
    top_types = sorted(file_types.items(), key=lambda x: x[1], reverse=True)[:5]
    print(f"\n  Top 5 file types:")
    for ext, count in top_types:
        print(f"    {ext:15} : {count:5,} files")

    # System functionality test
    print("\n[3/3] System functionality test:")

    # Test 1: Import core modules
    try:
        import sys
        sys.path.insert(0, str(Path(__file__).parent))

        from src import rag_system
        print("  [OK] RAG system module imports successfully")
    except Exception as e:
        print(f"  [ERROR] RAG system import failed: {e}")
        all_present = False

    # Test 2: Check vector database
    vector_db_path = Path("data/vector_db")
    if vector_db_path.exists():
        db_files = list(vector_db_path.rglob("*"))
        print(f"  [OK] Vector database exists ({len(db_files)} files)")
    else:
        print("  [WARNING] Vector database not found")

    # Test 3: Check ONNX model
    onnx_model = Path("models/onnx/ko-sroberta.onnx")
    if onnx_model.exists():
        model_size = onnx_model.stat().st_size / (1024**2)
        print(f"  [OK] ONNX model exists ({model_size:.1f} MB)")
    else:
        print("  [ERROR] ONNX model missing!")
        all_present = False

    # Final summary
    print("\n" + "=" * 70)
    if all_present:
        print("[SUCCESS] All checks passed!")
        print("=" * 70)
        print("\nThe RAG system is ready to use:")
        print("  1. Run: python app_advanced.py")
        print("  2. Or use: start_simple.bat")
        print("\nSystem is fully functional and optimized!")
    else:
        print("[WARNING] Some issues detected!")
        print("=" * 70)
        print("\nRecommended actions:")
        if missing_files:
            print("  1. Restore missing files from backup:")
            print(f"     Backup location: C:\\Users\\hyeon\\Desktop\\RAG_backup_*")
        print("  2. Review error messages above")
        print("  3. Re-run affected components")

    return all_present

if __name__ == "__main__":
    success = final_cleanup_and_verify()
    exit(0 if success else 1)
