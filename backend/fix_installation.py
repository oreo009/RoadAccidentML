#!/usr/bin/env python
"""
Fix script for Python 3.14 compatibility issues with pandas
Run this if you get pandas installation errors
"""

import subprocess
import sys
import platform

def run_command(cmd, description):
    """Run a shell command and report status"""
    print(f"\n🔧 {description}...")
    print(f"   Command: {cmd}")
    result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    if result.returncode == 0:
        print(f"   ✓ Success")
        return True
    else:
        print(f"   ✗ Failed")
        print(f"   Error: {result.stderr[:200]}")
        return False

def main():
    print("=" * 70)
    print("BACKEND FIX SCRIPT - Python 3.14 Compatibility")
    print("=" * 70)
    
    # Check Python version
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}"
    print(f"\nPython version: {python_version}")
    print(f"OS: {platform.system()}")
    
    # Step 1: Upgrade pip
    print("\n" + "=" * 70)
    print("Step 1: Upgrade pip to latest version")
    print("=" * 70)
    
    if platform.system() == "Windows":
        run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip")
    else:
        run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip")
    
    # Step 2: Clear pip cache
    print("\n" + "=" * 70)
    print("Step 2: Clear pip cache")
    print("=" * 70)
    
    run_command(f"{sys.executable} -m pip cache purge", "Clearing pip cache")
    
    # Step 3: Install requirements with pre-built wheels
    print("\n" + "=" * 70)
    print("Step 3: Install requirements (with updated versions)")
    print("=" * 70)
    
    success = run_command(
        f"{sys.executable} -m pip install -r requirements.txt --prefer-binary",
        "Installing requirements with pre-built wheels"
    )
    
    if success:
        print("\n" + "=" * 70)
        print("✓ INSTALLATION SUCCESSFUL!")
        print("=" * 70)
        print("\nYou can now start the backend with:")
        print(f"  {sys.executable} -m uvicorn app.main:app --reload")
        return 0
    else:
        print("\n" + "=" * 70)
        print("✗ INSTALLATION FAILED")
        print("=" * 70)
        print("\nAlternative solutions:")
        print("1. Use Python 3.11 or 3.12 instead:")
        print("   - Uninstall Python 3.14")
        print("   - Install Python 3.11 or 3.12")
        print("   - Create new virtual environment")
        print("")
        print("2. Try installing individual packages:")
        print(f"   {sys.executable} -m pip install pandas==2.2.0 --no-cache-dir --prefer-binary")
        print("")
        print("3. Use conda instead of pip:")
        print("   conda create -n accident-api python=3.11")
        print("   conda activate accident-api")
        print("   conda install -r requirements.txt")
        return 1

if __name__ == "__main__":
    sys.exit(main())
