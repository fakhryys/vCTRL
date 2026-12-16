# -*- coding: utf-8 -*-
"""
Trigger overlay window showing LT/RT values.
"""

import tkinter as tk
import ctypes
import logging

from ..constants import GWL_EXSTYLE, WS_EX_LAYERED, WS_EX_TRANSPARENT

logger = logging.getLogger(__name__)


class TriggerOverlay:
    """Transparent overlay window displaying LT/RT trigger bars."""
    
    def __init__(self):
        self._window = None
        self._visible = False
        self._lt_canvas = None
        self._rt_canvas = None
        self._lt_bar = None
        self._rt_bar = None
        self._lt_text = None
        self._rt_text = None
        self._lt_value_canvas = None
        self._rt_value_canvas = None
        self._lt_value = 0.0
        self._rt_value = 0.0
        self._orientation = "landscape"
        self._position = "top-left"
    
    def show(self, orientation: str = "landscape", position: str = "top-left"):
        """Show the trigger overlay.
        
        Args:
            orientation: Either "landscape" (horizontal) or "portrait" (vertical)
            position: One of "top-left", "bottom-left", "top-right", "bottom-right"
        """
        if self._window:
            if self._orientation != orientation or self._position != position:
                # Orientation changed, hide and recreate
                self.hide()
            else:
                return
        
        self._orientation = orientation
        self._position = position
        self._visible = True
        self._window = tk.Toplevel()
        self._window.title("Triggers")
        self._window.attributes("-topmost", True)
        self._window.attributes("-transparentcolor", "black")
        self._window.overrideredirect(True)
        
        if orientation == "landscape":
            self._create_landscape_layout(position)
        else:
            self._create_portrait_layout(position)
        
        self.update_values(self._lt_value, self._rt_value)
        
        self._window.update_idletasks()
        
        try:
            hwnd = ctypes.windll.user32.FindWindowW(None, "Triggers")
            if hwnd:
                styles = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
                styles = styles | WS_EX_LAYERED | WS_EX_TRANSPARENT
                ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE, styles)
            else:
                logger.warning("Could not find trigger overlay window handle")
        except Exception as e:
            logger.error(f"Failed to make trigger overlay click-through: {e}")
    
    def _create_landscape_layout(self, position: str):
        """Create horizontal layout at specified position."""
        label_width = 30
        bar_width = 260
        value_width = 40
        bar_height = 16
        spacing = 8
        margin = 20
        total_width = label_width + bar_width + value_width
        total_height = (bar_height * 2) + spacing
        
        # Calculate position based on setting
        screen_width = ctypes.windll.user32.GetSystemMetrics(0)
        screen_height = ctypes.windll.user32.GetSystemMetrics(1)
        
        if position == "top-left":
            x, y = margin, margin
        elif position == "bottom-left":
            x, y = margin, screen_height - total_height - margin
        elif position == "top-right":
            x, y = screen_width - total_width - margin, margin
        else:  # bottom-right
            x, y = screen_width - total_width - margin, screen_height - total_height - margin
        
        self._window.geometry(f"{total_width}x{total_height}+{x}+{y}")
        self._window.config(bg="black")
        
        lt_frame = tk.Frame(self._window, bg="black")
        lt_frame.pack(pady=(0, spacing))
        
        lt_label_canvas = tk.Canvas(lt_frame, width=label_width, height=bar_height,
                                    bg="black", highlightthickness=0)
        lt_label_canvas.pack(side="left")
        lt_label_canvas.create_text(
            5, bar_height // 2, text="LT",
            fill="white", anchor="w", font=("Arial", 11, "bold")
        )
        
        self._lt_canvas = tk.Canvas(lt_frame, width=bar_width, height=bar_height,
                                    bg="black", highlightthickness=0)
        self._lt_canvas.pack(side="left")
        
        self._lt_canvas.create_rectangle(
            0, 0, bar_width, bar_height, fill="", outline="white", width=2
        )
        self._lt_bar = self._lt_canvas.create_rectangle(
            2, 2, 2, bar_height - 2, fill="white", outline=""
        )
        
        self._lt_value_canvas = tk.Canvas(lt_frame, width=value_width, height=bar_height,
                                         bg="black", highlightthickness=0)
        self._lt_value_canvas.pack(side="left")
        self._lt_text = self._lt_value_canvas.create_text(
            5, bar_height // 2, text="0",
            fill="white", anchor="w", font=("Arial", 11, "bold")
        )
        
        rt_frame = tk.Frame(self._window, bg="black")
        rt_frame.pack()
        
        rt_label_canvas = tk.Canvas(rt_frame, width=label_width, height=bar_height,
                                    bg="black", highlightthickness=0)
        rt_label_canvas.pack(side="left")
        rt_label_canvas.create_text(
            5, bar_height // 2, text="RT",
            fill="white", anchor="w", font=("Arial", 11, "bold")
        )
        
        self._rt_canvas = tk.Canvas(rt_frame, width=bar_width, height=bar_height,
                                    bg="black", highlightthickness=0)
        self._rt_canvas.pack(side="left")
        
        self._rt_canvas.create_rectangle(
            0, 0, bar_width, bar_height, fill="", outline="white", width=2
        )
        self._rt_bar = self._rt_canvas.create_rectangle(
            2, 2, 2, bar_height - 2, fill="white", outline=""
        )
        
        self._rt_value_canvas = tk.Canvas(rt_frame, width=value_width, height=bar_height,
                                         bg="black", highlightthickness=0)
        self._rt_value_canvas.pack(side="left")
        self._rt_text = self._rt_value_canvas.create_text(
            5, bar_height // 2, text="0",
            fill="white", anchor="w", font=("Arial", 11, "bold")
        )
    
    def _create_portrait_layout(self, position: str):
        """Create vertical layout at specified position."""
        label_width = 30
        bar_width = 16
        bar_height = 260
        value_height = 24
        spacing = 12
        margin = 20
        total_width = (label_width * 2) + (bar_width * 2) + spacing
        total_height = value_height + bar_height + label_width  # value, bar, and label
        
        # Calculate position based on setting
        screen_width = ctypes.windll.user32.GetSystemMetrics(0)
        screen_height = ctypes.windll.user32.GetSystemMetrics(1)
        
        if position == "top-left":
            x, y = margin, margin
        elif position == "bottom-left":
            x, y = margin, screen_height - total_height - margin
        elif position == "top-right":
            x, y = screen_width - total_width - margin, margin
        else:  # bottom-right
            x, y = screen_width - total_width - margin, screen_height - total_height - margin
        
        self._window.geometry(f"{total_width}x{total_height}+{x}+{y}")
        self._window.config(bg="black")
        
        # Determine if position is at top or bottom
        is_top_position = position in ("top-left", "top-right")
        
        main_frame = tk.Frame(self._window, bg="black")
        main_frame.pack()
        
        # LT column
        lt_column = tk.Frame(main_frame, bg="black")
        lt_column.pack(side="left", padx=(0, spacing))
        
        if is_top_position:
            # Top position: Label -> Bar -> Value
            lt_label_canvas = tk.Canvas(lt_column, width=label_width, height=value_height,
                                        bg="black", highlightthickness=0)
            lt_label_canvas.pack()
            lt_label_canvas.create_text(
                label_width // 2, value_height // 2, text="LT",
                fill="white", anchor="center", font=("Arial", 11, "bold")
            )
        else:
            # Bottom position: Value at top
            self._lt_value_canvas = tk.Canvas(lt_column, width=label_width, height=value_height,
                                             bg="black", highlightthickness=0)
            self._lt_value_canvas.pack()
            self._lt_text = self._lt_value_canvas.create_text(
                label_width // 2, value_height // 2, text="0",
                fill="white", anchor="center", font=("Arial", 11, "bold")
            )
        
        # Bar in middle (always)
        self._lt_canvas = tk.Canvas(lt_column, width=bar_width, height=bar_height,
                                    bg="black", highlightthickness=0)
        self._lt_canvas.pack()
        
        self._lt_canvas.create_rectangle(
            0, 0, bar_width, bar_height, fill="", outline="white", width=2
        )
        # Portrait bars fill from bottom to top
        self._lt_bar = self._lt_canvas.create_rectangle(
            2, bar_height - 2, bar_width - 2, bar_height - 2, fill="white", outline=""
        )
        
        if is_top_position:
            # Top position: Value at bottom
            self._lt_value_canvas = tk.Canvas(lt_column, width=label_width, height=value_height,
                                             bg="black", highlightthickness=0)
            self._lt_value_canvas.pack()
            self._lt_text = self._lt_value_canvas.create_text(
                label_width // 2, value_height // 2, text="0",
                fill="white", anchor="center", font=("Arial", 11, "bold")
            )
        else:
            # Bottom position: Label at bottom
            lt_label_canvas = tk.Canvas(lt_column, width=label_width, height=value_height,
                                        bg="black", highlightthickness=0)
            lt_label_canvas.pack()
            lt_label_canvas.create_text(
                label_width // 2, value_height // 2, text="LT",
                fill="white", anchor="center", font=("Arial", 11, "bold")
            )
        
        # RT column
        rt_column = tk.Frame(main_frame, bg="black")
        rt_column.pack(side="left")
        
        if is_top_position:
            # Top position: Label -> Bar -> Value
            rt_label_canvas = tk.Canvas(rt_column, width=label_width, height=value_height,
                                        bg="black", highlightthickness=0)
            rt_label_canvas.pack()
            rt_label_canvas.create_text(
                label_width // 2, value_height // 2, text="RT",
                fill="white", anchor="center", font=("Arial", 11, "bold")
            )
        else:
            # Bottom position: Value at top
            self._rt_value_canvas = tk.Canvas(rt_column, width=label_width, height=value_height,
                                             bg="black", highlightthickness=0)
            self._rt_value_canvas.pack()
            self._rt_text = self._rt_value_canvas.create_text(
                label_width // 2, value_height // 2, text="0",
                fill="white", anchor="center", font=("Arial", 11, "bold")
            )
        
        # Bar in middle (always)
        self._rt_canvas = tk.Canvas(rt_column, width=bar_width, height=bar_height,
                                    bg="black", highlightthickness=0)
        self._rt_canvas.pack()
        
        self._rt_canvas.create_rectangle(
            0, 0, bar_width, bar_height, fill="", outline="white", width=2
        )
        # Portrait bars fill from bottom to top
        self._rt_bar = self._rt_canvas.create_rectangle(
            2, bar_height - 2, bar_width - 2, bar_height - 2, fill="white", outline=""
        )
        
        if is_top_position:
            # Top position: Value at bottom
            self._rt_value_canvas = tk.Canvas(rt_column, width=label_width, height=value_height,
                                             bg="black", highlightthickness=0)
            self._rt_value_canvas.pack()
            self._rt_text = self._rt_value_canvas.create_text(
                label_width // 2, value_height // 2, text="0",
                fill="white", anchor="center", font=("Arial", 11, "bold")
            )
        else:
            # Bottom position: Label at bottom
            rt_label_canvas = tk.Canvas(rt_column, width=label_width, height=value_height,
                                        bg="black", highlightthickness=0)
            rt_label_canvas.pack()
            rt_label_canvas.create_text(
                label_width // 2, value_height // 2, text="RT",
                fill="white", anchor="center", font=("Arial", 11, "bold")
            )
    
    def hide(self):
        """Hide the trigger overlay."""
        if self._window:
            self._window.destroy()
            self._window = None
            self._lt_canvas = None
            self._rt_canvas = None
        self._visible = False
    
    def update_values(self, lt: float, rt: float):
        """Update trigger bar values (0.0 to 1.0)."""
        self._lt_value = lt
        self._rt_value = rt
        
        if not self._visible or not self._lt_canvas:
            return
        
        border = 2
        
        if self._orientation == "landscape":
            bar_width = 260
            bar_height = 16
            
            lt_width = int((bar_width - border * 2) * lt) + border
            self._lt_canvas.coords(self._lt_bar, border, border, lt_width, bar_height - border)
            self._lt_value_canvas.itemconfig(self._lt_text, text=str(round(lt * 100)))
            
            rt_width = int((bar_width - border * 2) * rt) + border
            self._rt_canvas.coords(self._rt_bar, border, border, rt_width, bar_height - border)
            self._rt_value_canvas.itemconfig(self._rt_text, text=str(round(rt * 100)))
        else:  # portrait
            bar_width = 16
            bar_height = 260
            
            # Portrait bars fill from bottom to top
            lt_height = int((bar_height - border * 2) * lt)
            lt_y = bar_height - border - lt_height
            self._lt_canvas.coords(self._lt_bar, border, lt_y, bar_width - border, bar_height - border)
            self._lt_value_canvas.itemconfig(self._lt_text, text=str(round(lt * 100)))
            
            rt_height = int((bar_height - border * 2) * rt)
            rt_y = bar_height - border - rt_height
            self._rt_canvas.coords(self._rt_bar, border, rt_y, bar_width - border, bar_height - border)
            self._rt_value_canvas.itemconfig(self._rt_text, text=str(round(rt * 100)))
    
    def is_visible(self) -> bool:
        """Check if trigger overlay is currently visible."""
        return self._visible
    
    def set_orientation(self, orientation: str):
        """Change the orientation of the trigger overlay.
        
        Args:
            orientation: Either "landscape" or "portrait"
        """
        if orientation not in ("landscape", "portrait"):
            return
        
        if self._orientation == orientation:
            return
        
        self._orientation = orientation
        
        # If currently visible, recreate with new orientation
        if self._visible:
            self.hide()
            self.show(orientation, self._position)
    
    def set_position(self, position: str):
        """Change the position of the trigger overlay.
        
        Args:
            position: One of "top-left", "bottom-left", "top-right", "bottom-right"
        """
        if position not in ("top-left", "bottom-left", "top-right", "bottom-right"):
            return
        
        if self._position == position:
            return
        
        self._position = position
        
        # If currently visible, recreate with new position
        if self._visible:
            self.hide()
            self.show(self._orientation, position)

