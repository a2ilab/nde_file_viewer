# NDE File Viewer

A VS Code-style HDF5/NDE file viewer built with PySide6.

![Python](https://img.shields.io/badge/Python-3.10+-blue.svg)
![PySide6](https://img.shields.io/badge/PySide6-6.5+-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## Features

- HDF5/NDE file browsing with tree view
- Dataset visualization with matplotlib
- Dark theme (VS Code style)
- Attribute inspection panel
- Array data preview

## Screenshot

<!-- Add your screenshot here -->
<!-- ![Screenshot](docs/screenshot.png) -->

## Installation

### Prerequisites

- Python 3.10 or higher
- pip (Python package manager)

### Setup

```bash
# Clone the repository
git clone https://github.com/YOUR_USERNAME/ndeFileViewer.git
cd ndeFileViewer

# Create virtual environment (recommended)
python -m venv .venv

# Activate virtual environment
# Windows
.venv\Scripts\activate
# Linux/macOS
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## Usage

```bash
python main.py
```

## Project Structure

```
ndeFileViewer/
├── main.py                 # Application entry point
├── version.py              # Version information
├── requirements.txt        # Runtime dependencies
├── requirements_build.txt  # Build dependencies
├── build.py                # Build script
├── build.spec              # PyInstaller configuration
├── src/
│   ├── __init__.py
│   ├── app.py              # Main window
│   ├── core/
│   │   └── hdf5_handler.py # HDF5 file handling
│   ├── styles/
│   │   └── vscode_dark.py  # Dark theme styles
│   └── widgets/
│       └── plot_canvas.py  # Matplotlib canvas
└── resources/
    └── app_icon.ico        # Application icon
```

## Building Executable (Windows)

### Quick Build

```bash
# Install build dependencies
pip install -r requirements_build.txt

# Run build script
python build.py
```

### Output

```
dist/
├── NDE File Viewer.exe           # Standalone executable (~79 MB)
└── NDE_File_Viewer_v1.0.0_*.zip  # Distribution archive
```

### Manual Build

```bash
pip install pyinstaller
pyinstaller --clean build.spec
```

## Dependencies

| Package | Version | Description |
|---------|---------|-------------|
| PySide6 | >= 6.5.0 | Qt for Python |
| h5py | >= 3.9.0 | HDF5 file support |
| numpy | >= 1.24.0 | Numerical computing |
| matplotlib | >= 3.7.0 | Data visualization |
| qtawesome | >= 1.2.0 | Icon fonts |

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request
