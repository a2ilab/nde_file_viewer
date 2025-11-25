"""
HDF5 file handling utilities.

Provides data extraction and processing for HDF5/NDE files.
"""
from __future__ import annotations

from typing import Any, Optional, Tuple, Union
from pathlib import Path

import h5py
import numpy as np
from numpy.typing import NDArray


class HDF5Handler:
    """Handler for HDF5/NDE file operations."""

    def __init__(self) -> None:
        self._file: Optional[h5py.File] = None
        self._file_path: Optional[Path] = None

    @property
    def file(self) -> Optional[h5py.File]:
        """Get current HDF5 file object."""
        return self._file

    @property
    def file_path(self) -> Optional[Path]:
        """Get current file path."""
        return self._file_path

    @property
    def is_open(self) -> bool:
        """Check if a file is currently open."""
        return self._file is not None

    def open(self, file_path: Union[str, Path]) -> None:
        """
        Open an HDF5/NDE file.

        Args:
            file_path: Path to the HDF5/NDE file.

        Raises:
            IOError: If file cannot be opened.
        """
        self.close()
        self._file_path = Path(file_path)
        self._file = h5py.File(self._file_path, "r")

    def close(self) -> None:
        """Close the current file if open."""
        if self._file is not None:
            self._file.close()
            self._file = None
            self._file_path = None

    def get_item(self, path: str) -> Union[h5py.Group, h5py.Dataset, h5py.File]:
        """
        Get an item from the HDF5 file by path.

        Args:
            path: HDF5 path (e.g., "/group/dataset").

        Returns:
            The HDF5 group, dataset, or file object.
        """
        if self._file is None:
            raise RuntimeError("No file is open")

        if path == "/":
            return self._file
        return self._file[path]

    @staticmethod
    def is_compound_dtype(dataset: h5py.Dataset) -> bool:
        """Check if dataset has compound (struct) dtype."""
        return dataset.dtype.names is not None

    @staticmethod
    def get_compound_field_data(
        dataset: h5py.Dataset,
        field_name: Optional[str] = None
    ) -> Tuple[Optional[NDArray[Any]], Optional[str]]:
        """
        Extract numeric field from compound dtype dataset.

        Args:
            dataset: HDF5 dataset with compound dtype.
            field_name: Specific field name, or None for auto-select.

        Returns:
            Tuple of (data array, field name) or (None, None) if not found.
        """
        dtype = dataset.dtype
        if dtype.names is None:
            return None, None

        # Auto-select first numeric field
        if field_name is None:
            for name in dtype.names:
                field_dtype = dtype.fields[name][0]
                if np.issubdtype(field_dtype, np.number):
                    field_name = name
                    break

        if field_name is None:
            return None, None

        data = dataset[:]
        return data[field_name], field_name

    @staticmethod
    def get_plot_data_1d(
        dataset: h5py.Dataset,
        max_points: int = 10000
    ) -> Tuple[NDArray[Any], str]:
        """
        Get 1D data for line plot.

        Args:
            dataset: HDF5 dataset.
            max_points: Maximum number of points to return.

        Returns:
            Tuple of (data array, title suffix).
        """
        shape = dataset.shape
        title_suffix = ""

        # Handle compound dtype
        if HDF5Handler.is_compound_dtype(dataset):
            data, field_name = HDF5Handler.get_compound_field_data(dataset)
            if data is not None:
                if data.ndim > 1:
                    data = data.flatten()
                return data, f"[{field_name}]"
            raise ValueError("No numeric field in compound dtype")

        # Handle different dimensions
        if len(shape) >= 3:
            data = dataset[0, 0, :]
            title_suffix = "[0, 0, :]"
        elif len(shape) == 2:
            data = dataset[0, :]
            title_suffix = "[0, :]"
        else:
            data = dataset[:]

        # Downsample if needed
        if len(data) > max_points:
            step = len(data) // max_points
            data = data[::step]
            title_suffix += f" (1/{step} sampled)"

        return data.flatten(), title_suffix

    @staticmethod
    def get_plot_data_2d(
        dataset: h5py.Dataset,
        max_dim: int = 1000
    ) -> Tuple[NDArray[Any], str]:
        """
        Get 2D data for heatmap.

        Args:
            dataset: HDF5 dataset.
            max_dim: Maximum dimension size.

        Returns:
            Tuple of (2D data array, title suffix).
        """
        shape = dataset.shape
        title_suffix = ""

        # Handle compound dtype
        if HDF5Handler.is_compound_dtype(dataset):
            data, field_name = HDF5Handler.get_compound_field_data(dataset)
            if data is not None:
                return data, f"[{field_name}]"
            raise ValueError("No numeric field in compound dtype")

        # Handle different dimensions
        if len(shape) >= 3:
            data = dataset[0, :, :]
            title_suffix = "[0, :, :]"
        elif len(shape) == 2:
            r = min(shape[0], max_dim)
            c = min(shape[1], max_dim)
            data = dataset[:r, :c]
            if r < shape[0] or c < shape[1]:
                title_suffix = f"[:{r}, :{c}]"
        elif len(shape) == 1:
            size = min(int(np.sqrt(shape[0])), max_dim)
            data = dataset[:size * size].reshape(size, size)
        else:
            data = np.array([[dataset[()]]])

        return data, title_suffix

    @staticmethod
    def format_size(size_bytes: int) -> str:
        """Format byte size to human-readable string."""
        for unit in ["B", "KB", "MB", "GB"]:
            if size_bytes < 1024:
                if unit == "B":
                    return f"{size_bytes} {unit}"
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"

    @staticmethod
    def format_shape(shape: Tuple[int, ...]) -> str:
        """Format shape tuple as string."""
        if not shape:
            return "scalar"
        return " × ".join(map(str, shape))
