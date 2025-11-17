#!/usr/bin/env python3
"""
Environment checker for Ahrefs Turnstile Solver
Verifies all required dependencies are available
"""

import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check Python version"""
    version = sys.version_info
    print(f"✓ Python version: {version.major}.{version.minor}.{version.micro}")
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("  ⚠ Warning: Python 3.8+ recommended")
        return False
    return True

def check_module(module_name, import_name=None):
    """Check if a Python module is installed"""
    if import_name is None:
        import_name = module_name
    try:
        __import__(import_name)
        print(f"✓ {module_name} installed")
        return True
    except ImportError:
        print(f"✗ {module_name} NOT installed")
        return False

def check_chrome():
    """Check if Chrome/Chromium is installed"""
    chrome_paths = [
        '/usr/bin/google-chrome',
        '/usr/bin/chromium',
        '/usr/bin/chromium-browser',
        '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
        'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe',
    ]

    for path in chrome_paths:
        if Path(path).exists():
            print(f"✓ Chrome found: {path}")
            try:
                # Try to get version
                result = subprocess.run(
                    [path, '--version'],
                    capture_output=True,
                    text=True,
                    timeout=2
                )
                if result.returncode == 0:
                    version = result.stdout.strip()
                    print(f"  Version: {version}")
            except:
                pass
            return True

    # Try running chrome command
    try:
        result = subprocess.run(
            ['which', 'google-chrome'],
            capture_output=True,
            text=True,
            timeout=2
        )
        if result.returncode == 0:
            chrome_path = result.stdout.strip()
            print(f"✓ Chrome found: {chrome_path}")
            return True
    except:
        pass

    print("✗ Chrome/Chromium NOT found")
    print("  Install Chrome from: https://www.google.com/chrome/")
    return False

def main():
    print("="*80)
    print("Ahrefs Turnstile Solver - Environment Check")
    print("="*80)
    print()

    all_good = True

    # Check Python
    print("Checking Python...")
    if not check_python_version():
        all_good = False
    print()

    # Check required modules
    print("Checking Python packages...")
    required_modules = [
        ('selenium', 'selenium'),
        ('requests', 'requests'),
        ('websockets', 'websockets'),
        ('undetected-chromedriver', 'undetected_chromedriver'),
    ]

    for module_name, import_name in required_modules:
        if not check_module(module_name, import_name):
            all_good = False
    print()

    # Check Chrome
    print("Checking Chrome/Chromium...")
    if not check_chrome():
        all_good = False
    print()

    # Final result
    print("="*80)
    if all_good:
        print("✓ All checks passed! You're ready to use the Ahrefs Turnstile Solver")
        print("\nRun: python3 test_ahrefs_solver.py")
    else:
        print("✗ Some checks failed. Please install missing dependencies:")
        print("\n  Python packages:")
        print("    pip3 install selenium requests websockets")
        print("\n  Chrome browser:")
        print("    https://www.google.com/chrome/")
    print("="*80)

    return 0 if all_good else 1

if __name__ == '__main__':
    sys.exit(main())
