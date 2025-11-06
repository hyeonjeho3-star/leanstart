"""
Safe File Cleanup Script
Safely removes unnecessary files while preserving core functionality
"""

import os
import shutil
from pathlib import Path

def safe_cleanup(dry_run=True):
    """
    Safe file cleanup

    Args:
        dry_run: If True, only simulate without actual deletion
    """

    deleted_files = 0
    deleted_size = 0

    # Patterns to delete (safe items only)
    delete_patterns = [
        # Python cache
        "**/__pycache__",
        "**/*.pyc",
        "**/*.pyo",
        "**/*.pyd",

        # Test cache
        ".pytest_cache",
        "**/.coverage",
        "htmlcov",

        # Log files
        "*.log",
        "logs/*.log",

        # Temp files
        "*.tmp",
        "temp*",
        "tmp*",

        # IDE files
        ".idea",
        ".vscode",
        "*.swp",

        # Build artifacts
        "build/",
        "dist/",
        "*.egg-info",

        # Jupyter
        "**/.ipynb_checkpoints",

        # OS files
        "Thumbs.db",
        ".DS_Store",
    ]

    print(f"{'[SIMULATION]' if dry_run else '[ACTUAL DELETION]'} Mode")
    print("=" * 70)

    for pattern in delete_patterns:
        for path in Path(".").glob(pattern):
            try:
                # Don't touch venv311 folder
                if 'venv311' in str(path):
                    continue

                # Protect models/onnx/*.onnx files
                if 'models' in str(path) and 'onnx' in str(path) and path.suffix == '.onnx':
                    continue

                # Protect data/vector_db
                if 'data' in str(path) and 'vector_db' in str(path):
                    continue

                # Calculate size
                if path.is_file():
                    size = path.stat().st_size
                    deleted_size += size
                    deleted_files += 1

                    if not dry_run:
                        path.unlink()
                    print(f"  Delete: {path} ({size / 1024:.1f} KB)")

                elif path.is_dir():
                    # Calculate directory size
                    dir_size = sum(f.stat().st_size for f in path.rglob('*') if f.is_file())
                    dir_file_count = sum(1 for _ in path.rglob('*') if _.is_file())
                    deleted_size += dir_size
                    deleted_files += dir_file_count

                    if not dry_run:
                        shutil.rmtree(path)
                    print(f"  Delete: {path}/ ({dir_size / (1024**2):.1f} MB, {dir_file_count} files)")

            except Exception as e:
                print(f"  [WARNING] Error: {path} - {e}")

    print("\n" + "=" * 70)
    print(f"{'Scheduled for deletion' if dry_run else 'Deletion complete'}:")
    print(f"  Files: {deleted_files:,}")
    print(f"  Total size: {deleted_size / (1024**2):.2f} MB")

    if dry_run:
        print("\nTo actually delete: python cleanup_safe.py --execute")

    return deleted_files, deleted_size

if __name__ == "__main__":
    import sys

    # Check command line arguments
    execute = "--execute" in sys.argv

    if execute:
        print("\n" + "=" * 70)
        print(" WARNING: This will permanently delete files!")
        print("=" * 70)
        response = input("Are you sure you want to proceed? (yes/no): ")
        if response.lower() == 'yes':
            safe_cleanup(dry_run=False)
        else:
            print("Cancelled.")
    else:
        safe_cleanup(dry_run=True)
