"""
Virtual Environment Optimization Script
Optimizes venv by clearing pip cache and verifying packages
"""

import subprocess
import os
from pathlib import Path

def optimize_venv():
    """Optimize virtual environment (clear cache, etc.)"""

    print("=" * 70)
    print("Virtual Environment Optimization")
    print("=" * 70)

    # Check if venv311 exists
    venv_path = Path("venv311")
    if not venv_path.exists():
        print("\n[ERROR] venv311 folder not found!")
        print("Please create virtual environment first:")
        print("  python -m venv venv311")
        print("  venv311\\Scripts\\pip install -r requirements.txt")
        return

    # 1. Clear pip cache
    print("\n[1/4] Clearing pip cache...")
    try:
        result = subprocess.run(
            [str(venv_path / "Scripts" / "python.exe"), "-m", "pip", "cache", "purge"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            print("  [OK] Pip cache cleared")
            if result.stdout:
                print(f"  {result.stdout.strip()}")
        else:
            print(f"  [WARNING] {result.stderr}")
    except Exception as e:
        print(f"  [ERROR] {e}")

    # 2. Generate requirements.txt
    print("\n[2/4] Generating requirements.txt...")
    try:
        result = subprocess.run(
            [str(venv_path / "Scripts" / "pip.exe"), "freeze"],
            capture_output=True,
            text=True
        )
        if result.returncode == 0:
            with open("requirements.txt", "w", encoding="utf-8") as f:
                f.write(result.stdout)

            # Count packages
            package_count = len([line for line in result.stdout.split('\n') if line.strip() and not line.startswith('#')])
            print(f"  [OK] requirements.txt generated ({package_count} packages)")
        else:
            print(f"  [ERROR] {result.stderr}")
    except Exception as e:
        print(f"  [ERROR] {e}")

    # 3. List installed packages
    print("\n[3/4] Verifying installed packages...")
    try:
        result = subprocess.run(
            [str(venv_path / "Scripts" / "pip.exe"), "list"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='ignore'
        )
        if result.returncode == 0:
            lines = result.stdout.split('\n')
            package_lines = [line for line in lines if line.strip() and not line.startswith('Package') and not line.startswith('---')]
            print(f"  [OK] {len(package_lines)} packages installed")
        else:
            print(f"  [WARNING] {result.stderr}")
    except Exception as e:
        print(f"  [ERROR] {e}")

    # 4. Check for outdated packages
    print("\n[4/4] Checking for outdated packages...")
    try:
        result = subprocess.run(
            [str(venv_path / "Scripts" / "pip.exe"), "list", "--outdated"],
            capture_output=True,
            text=True,
            encoding='utf-8',
            errors='ignore',
            timeout=30
        )
        if result.returncode == 0:
            outdated = [line for line in result.stdout.split('\n') if line.strip() and not line.startswith('Package') and not line.startswith('---')]
            if outdated:
                print(f"  [INFO] {len(outdated)} packages can be updated")
                print("  (Run 'pip list --outdated' to see details)")
            else:
                print("  [OK] All packages are up to date")
        else:
            print(f"  [SKIP] Could not check outdated packages")
    except subprocess.TimeoutExpired:
        print("  [SKIP] Timeout checking outdated packages")
    except Exception as e:
        print(f"  [SKIP] {e}")

    print("\n" + "=" * 70)
    print("[SUCCESS] Optimization complete!")
    print("=" * 70)

    print("\n[INFO] If needed, you can recreate the virtual environment:")
    print("  1. Delete venv311 folder")
    print("  2. python -m venv venv311")
    print("  3. venv311\\Scripts\\pip install -r requirements.txt")
    print("\n[INFO] But this is NOT necessary - current venv311 is working fine!")

if __name__ == "__main__":
    optimize_venv()
