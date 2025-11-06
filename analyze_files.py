"""
File Analysis Script
Analyzes project files and provides statistics
"""

import os
from pathlib import Path
from collections import defaultdict

def analyze_project_files():
    """Analyze project files and statistics"""

    stats = defaultdict(lambda: {'count': 0, 'size': 0})
    total_files = 0
    total_size = 0

    # Folders to exclude from analysis
    exclude_dirs = {'.git', '__pycache__', 'node_modules'}

    print("Analyzing files...")
    print("=" * 70)

    for root, dirs, files in os.walk("."):
        # Skip excluded folders
        dirs[:] = [d for d in dirs if d not in exclude_dirs]

        for file in files:
            total_files += 1
            file_path = Path(root) / file

            try:
                size = file_path.stat().st_size
                total_size += size

                # Statistics by extension
                ext = file_path.suffix or "no_ext"
                stats[ext]['count'] += 1
                stats[ext]['size'] += size

                # Check specific patterns
                if '__pycache__' in str(file_path):
                    stats['__pycache__']['count'] += 1
                    stats['__pycache__']['size'] += size

                # venv311 분석
                if 'venv311' in str(file_path):
                    stats['[venv311]']['count'] += 1
                    stats['[venv311]']['size'] += size

            except:
                pass

    # Print results
    print("\n" + "=" * 70)
    print("File Analysis Results")
    print("=" * 70)
    print(f"Total files: {total_files:,}")
    print(f"Total size: {total_size / (1024**2):.2f} MB")

    print("\nTop 20 file types by count:")
    sorted_stats = sorted(stats.items(), key=lambda x: x[1]['count'], reverse=True)[:20]

    for ext, info in sorted_stats:
        size_mb = info['size'] / (1024**2)
        pct = (info['count'] / total_files * 100) if total_files > 0 else 0
        print(f"  {ext:20} : {info['count']:8,} files ({pct:5.1f}%) - {size_mb:10.2f} MB")

    # Estimate deletable files
    deletable = 0
    deletable_size = 0

    deletable_patterns = ['.pyc', '.pyo', '.pyd', '.log', '.tmp', '.cache', '__pycache__']

    for pattern in deletable_patterns:
        if pattern in stats:
            deletable += stats[pattern]['count']
            deletable_size += stats[pattern]['size']

    print(f"\n" + "=" * 70)
    print(f"Estimated deletable files:")
    print(f"  Files: {deletable:,}")
    print(f"  Size: {deletable_size / (1024**2):.2f} MB")

    # venv311 통계
    if '[venv311]' in stats:
        venv_count = stats['[venv311]']['count']
        venv_size = stats['[venv311]']['size'] / (1024**2)
        print(f"\nvenv311 statistics:")
        print(f"  Files: {venv_count:,}")
        print(f"  Size: {venv_size:.2f} MB")
        print(f"  [INFO] venv311 will be preserved (essential for running the system)")

    print("\n" + "=" * 70)

    return stats

if __name__ == "__main__":
    analyze_project_files()
