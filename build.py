#!/usr/bin/env python3
"""
NDE File Viewer - One-Click Build Script

Usage: python build.py

This script performs the following steps:
1. Clean previous build artifacts
2. Run PyInstaller with build.spec
3. Create ZIP archive in dist folder
"""

import os
import shutil
import subprocess
import sys
import zipfile
from datetime import datetime
from pathlib import Path

# Configuration
APP_NAME = "NDE File Viewer"
VERSION = "1.0.0"
SPEC_FILE = "build.spec"


def print_header(message: str) -> None:
    """Print a formatted header message."""
    print("\n" + "=" * 60)
    print(f" {message}")
    print("=" * 60)


def print_step(step: int, message: str) -> None:
    """Print a step message."""
    print(f"\n[{step}] {message}...")


def clean_build_artifacts() -> None:
    """Remove previous build artifacts."""
    print_step(1, "Cleaning previous build artifacts")

    dirs_to_clean = ["build", "dist", "__pycache__"]
    files_to_clean = ["*.pyc", "*.pyo"]

    for dir_name in dirs_to_clean:
        dir_path = Path(dir_name)
        if dir_path.exists():
            print(f"    Removing {dir_name}/")
            shutil.rmtree(dir_path)

    # Clean __pycache__ in subdirectories
    for pycache in Path(".").rglob("__pycache__"):
        if ".venv" not in str(pycache):
            print(f"    Removing {pycache}")
            shutil.rmtree(pycache)

    print("    Done!")


def check_dependencies() -> bool:
    """Check if required dependencies are installed."""
    print_step(2, "Checking dependencies")

    try:
        import PyInstaller
        print(f"    PyInstaller version: {PyInstaller.__version__}")
    except ImportError:
        print("    ERROR: PyInstaller not found!")
        print("    Install with: pip install pyinstaller")
        return False

    try:
        import PySide6
        print(f"    PySide6 version: {PySide6.__version__}")
    except ImportError:
        print("    ERROR: PySide6 not found!")
        return False

    print("    All dependencies OK!")
    return True


def run_pyinstaller() -> bool:
    """Run PyInstaller with the spec file."""
    print_step(3, "Running PyInstaller")

    spec_path = Path(SPEC_FILE)
    if not spec_path.exists():
        print(f"    ERROR: {SPEC_FILE} not found!")
        return False

    cmd = [sys.executable, "-m", "PyInstaller", "--clean", str(spec_path)]
    print(f"    Command: {' '.join(cmd)}")

    try:
        result = subprocess.run(
            cmd,
            check=True,
            capture_output=False,
        )
        print("    PyInstaller completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"    ERROR: PyInstaller failed with exit code {e.returncode}")
        return False


def verify_build() -> Path | None:
    """Verify that the build was successful."""
    print_step(4, "Verifying build")

    exe_path = Path("dist") / f"{APP_NAME}.exe"

    if not exe_path.exists():
        print(f"    ERROR: {exe_path} not found!")
        return None

    size_mb = exe_path.stat().st_size / (1024 * 1024)
    print(f"    Found: {exe_path}")
    print(f"    Size: {size_mb:.2f} MB")

    return exe_path


def create_zip_archive(exe_path: Path) -> Path | None:
    """Create a ZIP archive of the executable."""
    print_step(5, "Creating ZIP archive")

    timestamp = datetime.now().strftime("%Y%m%d")
    zip_name = f"{APP_NAME.replace(' ', '_')}_v{VERSION}_{timestamp}.zip"
    zip_path = Path("dist") / zip_name

    try:
        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
            # Add the executable
            zf.write(exe_path, exe_path.name)
            print(f"    Added: {exe_path.name}")

        zip_size_mb = zip_path.stat().st_size / (1024 * 1024)
        print(f"    Created: {zip_path}")
        print(f"    Size: {zip_size_mb:.2f} MB")

        return zip_path
    except Exception as e:
        print(f"    ERROR: Failed to create ZIP: {e}")
        return None


def print_summary(exe_path: Path, zip_path: Path | None) -> None:
    """Print build summary."""
    print_header("BUILD COMPLETE")
    print(f"\n  Application: {APP_NAME}")
    print(f"  Version: {VERSION}")
    print(f"\n  Output files:")
    print(f"    - {exe_path}")
    if zip_path:
        print(f"    - {zip_path}")
    print(f"\n  Ready for distribution!")


def main() -> int:
    """Main build function."""
    print_header(f"Building {APP_NAME} v{VERSION}")

    # Change to script directory
    os.chdir(Path(__file__).parent)
    print(f"\nWorking directory: {Path.cwd()}")

    # Step 1: Clean
    clean_build_artifacts()

    # Step 2: Check dependencies
    if not check_dependencies():
        return 1

    # Step 3: Run PyInstaller
    if not run_pyinstaller():
        return 1

    # Step 4: Verify build
    exe_path = verify_build()
    if not exe_path:
        return 1

    # Step 5: Create ZIP
    zip_path = create_zip_archive(exe_path)

    # Summary
    print_summary(exe_path, zip_path)

    return 0


if __name__ == "__main__":
    sys.exit(main())
