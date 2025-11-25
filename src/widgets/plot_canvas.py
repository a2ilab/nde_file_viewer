"""
Matplotlib canvas widget for data visualization.

Provides embedded matplotlib plots with VS Code dark theme styling.
"""
from __future__ import annotations

from typing import Optional, TYPE_CHECKING

import numpy as np
from numpy.typing import NDArray
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure
from matplotlib.colorbar import Colorbar

if TYPE_CHECKING:
    from matplotlib.axes import Axes


class PlotCanvas(FigureCanvasQTAgg):
    """Matplotlib canvas with VS Code dark theme."""

    # Theme colors
    BG_COLOR = "#1E1E1E"
    GRID_COLOR = "#3C3C3C"
    TEXT_COLOR = "#CCCCCC"
    ACCENT_COLOR = "#007ACC"
    AXIS_COLOR = "#808080"

    def __init__(self, parent: Optional[object] = None) -> None:
        """
        Initialize plot canvas.

        Args:
            parent: Parent widget.
        """
        self.fig = Figure(figsize=(8, 6), dpi=100, facecolor=self.BG_COLOR)
        self.axes: Axes = self.fig.add_subplot(111)
        self._colorbar: Optional[Colorbar] = None

        super().__init__(self.fig)
        self.setParent(parent)
        self._apply_theme()

    def _apply_theme(self) -> None:
        """Apply VS Code dark theme to axes."""
        self.fig.set_facecolor(self.BG_COLOR)
        self.axes.set_facecolor(self.BG_COLOR)

        for spine in self.axes.spines.values():
            spine.set_color(self.GRID_COLOR)

        self.axes.tick_params(colors=self.AXIS_COLOR, labelsize=9)
        self.axes.xaxis.label.set_color(self.TEXT_COLOR)
        self.axes.yaxis.label.set_color(self.TEXT_COLOR)
        self.axes.title.set_color(self.TEXT_COLOR)
        self.axes.grid(True, color=self.GRID_COLOR, alpha=0.5, linewidth=0.5)

    def _reset(self) -> None:
        """Reset axes and remove colorbar."""
        if self._colorbar is not None:
            self._colorbar.remove()
            self._colorbar = None

        self.fig.clear()
        self.axes = self.fig.add_subplot(111)
        self._apply_theme()

    def clear(self) -> None:
        """Clear the plot."""
        self._reset()
        self.draw()

    def plot_line(
        self,
        data: NDArray[np.floating],
        title: str = ""
    ) -> None:
        """
        Create a 1D line plot.

        Args:
            data: 1D array of values.
            title: Plot title.
        """
        self._reset()

        self.axes.plot(data, color=self.ACCENT_COLOR, linewidth=1.2)

        if title:
            self.axes.set_title(title, fontsize=11)
        self.axes.set_xlabel("Index", fontsize=10)
        self.axes.set_ylabel("Value", fontsize=10)

        self.fig.tight_layout(pad=1.5)
        self.draw()

    def plot_heatmap(
        self,
        data: NDArray[np.floating],
        title: str = ""
    ) -> None:
        """
        Create a 2D heatmap.

        Args:
            data: 2D array of values.
            title: Plot title.
        """
        self._reset()

        im = self.axes.imshow(data, aspect="auto", cmap="viridis")

        if title:
            self.axes.set_title(title, fontsize=11)

        # Add colorbar with dark theme
        self._colorbar = self.fig.colorbar(im, ax=self.axes)
        self._colorbar.ax.yaxis.set_tick_params(color=self.AXIS_COLOR)
        self._colorbar.outline.set_edgecolor(self.GRID_COLOR)
        for label in self._colorbar.ax.yaxis.get_ticklabels():
            label.set_color(self.AXIS_COLOR)
            label.set_fontsize(9)

        self.fig.tight_layout(pad=1.5)
        self.draw()

    def plot_image(
        self,
        data: NDArray[np.floating],
        title: str = ""
    ) -> None:
        """
        Display data as an image.

        Args:
            data: 2D or 3D array (grayscale or RGB).
            title: Plot title.
        """
        self._reset()

        if len(data.shape) == 2:
            self.axes.imshow(data, cmap="gray")
        else:
            self.axes.imshow(data)

        if title:
            self.axes.set_title(title, fontsize=11)

        self.axes.axis("off")
        self.fig.tight_layout(pad=0.5)
        self.draw()
