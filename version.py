"""
NDE File Viewer - Version Information

This module contains version info for both Python and Windows executable.
"""

# Version info
VERSION = "1.0.0"
VERSION_TUPLE = (1, 0, 0, 0)

# Application info
APP_NAME = "NDE File Viewer"
APP_DESCRIPTION = "A VS Code-style HDF5/NDE file viewer"
COMPANY_NAME = ""
COPYRIGHT = "Copyright (c) 2024"

# Windows version info for PyInstaller
WIN_VERSION_INFO = f"""
VSVersionInfo(
  ffi=FixedFileInfo(
    filevers={VERSION_TUPLE},
    prodvers={VERSION_TUPLE},
    mask=0x3f,
    flags=0x0,
    OS=0x40004,
    fileType=0x1,
    subtype=0x0,
    date=(0, 0)
  ),
  kids=[
    StringFileInfo(
      [
        StringTable(
          '040904B0',
          [
            StringStruct('CompanyName', '{COMPANY_NAME}'),
            StringStruct('FileDescription', '{APP_DESCRIPTION}'),
            StringStruct('FileVersion', '{VERSION}'),
            StringStruct('InternalName', 'NDEFileViewer'),
            StringStruct('LegalCopyright', '{COPYRIGHT}'),
            StringStruct('OriginalFilename', 'NDE File Viewer.exe'),
            StringStruct('ProductName', '{APP_NAME}'),
            StringStruct('ProductVersion', '{VERSION}'),
          ]
        )
      ]
    ),
    VarFileInfo([VarStruct('Translation', [1033, 1200])])
  ]
)
"""


def get_version() -> str:
    """Return the version string."""
    return VERSION


def get_version_tuple() -> tuple:
    """Return the version as a tuple."""
    return VERSION_TUPLE


if __name__ == "__main__":
    print(f"{APP_NAME} v{VERSION}")
