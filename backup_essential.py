"""
Essential Files Backup Script
Backs up all critical RAG system files before cleanup
"""

import shutil
import os
from datetime import datetime
from pathlib import Path

def backup_essential_files():
    """Back up core files only"""

    # Create backup folder
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = f"C:\\Users\\hyeon\\Desktop\\RAG_backup_{timestamp}"
    os.makedirs(backup_dir, exist_ok=True)

    # Essential files/folders to preserve
    essential_items = [
        # Source code
        "src/",
        "app.py",
        "app_advanced.py",

        # Models (IMPORTANT!)
        "models/onnx/ko-sroberta.onnx",
        "models/tokenizer/",

        # Data (IMPORTANT!)
        "data/vector_db/",
        "data/raw/",

        # Configuration files
        "config.json",
        ".env",
        "requirements.txt",

        # Test scripts
        "test_*.py",
        "analyze_*.py",

        # Documentation
        "*.md",

        # Startup scripts
        "*.bat",
    ]

    print(f"Backup started: {backup_dir}")
    print("=" * 70)

    backed_up_count = 0

    for item in essential_items:
        source_path = Path(item)

        # Handle wildcards
        if "*" in item:
            for file in Path(".").glob(item):
                if file.exists():
                    dest = Path(backup_dir) / file.name
                    try:
                        if file.is_dir():
                            shutil.copytree(file, dest, dirs_exist_ok=True)
                        else:
                            shutil.copy2(file, dest)
                        print(f"  [OK] Backed up: {file}")
                        backed_up_count += 1
                    except Exception as e:
                        print(f"  [ERROR] Failed to backup {file}: {e}")
        else:
            if source_path.exists():
                dest = Path(backup_dir) / item
                try:
                    if source_path.is_dir():
                        shutil.copytree(source_path, dest, dirs_exist_ok=True)
                    else:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(source_path, dest)
                    print(f"  [OK] Backed up: {item}")
                    backed_up_count += 1
                except Exception as e:
                    print(f"  [ERROR] Failed to backup {item}: {e}")
            else:
                print(f"  [SKIP] Not found: {item}")

    # Save backup info
    info_file = Path(backup_dir) / "backup_info.txt"
    with open(info_file, "w", encoding="utf-8") as f:
        f.write(f"Backup Date/Time: {datetime.now()}\n")
        f.write(f"Original Path: {os.getcwd()}\n")
        f.write(f"Items Backed Up: {backed_up_count}\n")
        f.write(f"\nEssential Items List:\n")
        for item in essential_items:
            f.write(f"  - {item}\n")

    print("\n" + "=" * 70)
    print(f"[SUCCESS] Backup Complete: {backup_dir}")
    print(f"Items backed up: {backed_up_count}")
    print(f"\nBackup location: {backup_dir}")

    return backup_dir

if __name__ == "__main__":
    backup_dir = backup_essential_files()
