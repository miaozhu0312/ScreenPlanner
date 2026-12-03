import ctypes
import calendar
from datetime import datetime
import json
import math
import os
import subprocess
import sys
import tkinter as tk
import tkinter.font as tkfont
import time
from ctypes import wintypes
from pathlib import Path

# Set per-monitor DPI awareness before Tk creates any windows.
try:
    ctypes.windll.user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except Exception:
    pass

SPI_GETWORKAREA = 0x0030
SPI_SETWORKAREA = 0x002F
SPIF_SENDCHANGE = 0x0002
ABM_NEW = 0x00000000
ABM_REMOVE = 0x00000001
ABM_QUERYPOS = 0x00000002
ABM_SETPOS = 0x00000003
ABE_RIGHT = 2
ABE_BOTTOM = 3
WM_APP = 0x8000
SWP_NOACTIVATE = 0x0010
SWP_SHOWWINDOW = 0x0040
SWP_FRAMECHANGED = 0x0020
HWND_TOPMOST = ctypes.c_void_p(-1)
HWND_NOTOPMOST = ctypes.c_void_p(-2)
SW_RESTORE = 9
SW_MAXIMIZE = 3
SW_MINIMIZE = 6
WS_VISIBLE = 0x10000000
WS_EX_TOOLWINDOW = 0x00000080
WS_MAXIMIZEBOX = 0x00010000
WS_EX_TOPMOST = 0x00000008
DWMWA_EXTENDED_FRAME_BOUNDS = 9

HANDLE_KEY = "#ff00ff"
VK_LBUTTON = 0x01

PALETTES = {
    "light": {
        # Stripe / Soft UI adapted to the fixed, milk-white workspace panels.
        "panel": "#FBFBFD", "control": "#FFFFFF", "card": "#F8F9FC",
        "divider": "#AEB6BD", "divider_muted": "#D5D9DE",
        "text": "#14213D", "text_secondary": "#42526B", "text_muted": "#718096",
        "accent": "#635BFF", "accent_soft": "#F0EFFF", "accent_alt": "#7770FF",
        "accent_third": "#C9C7FF", "crimson": "#635BFF", "brass": "#635BFF",
        "grid": "#FBFBFD", "shadow": "#E9E8FF", "shadow_soft": "#F2F1FF",
        "hover": "#F3F2FF", "hover_primary": "#554DE8",
        "handle": "#E8EBF0", "handle_outline": "#FFFFFF",
        "handle_dot": "#5F6B7A", "button_text": "#14213D", "primary_text": "#FFFFFF",
        "success": "#F0EFFF", "window_list": "#FFFFFF", "window_select": "#F0EFFF",
        "button_border": "#E2E5EC", "focus": "#8B85FF",
        "font_family": "Microsoft YaHei UI",
    },
    "dark": {
        # Film Noir palette from stylekit.top/api/design/film-noir/design.md.
        "panel": "#0A0A0A", "control": "#1A1A1A", "card": "#262626",
        "divider": "#454545", "divider_muted": "#292929",
        "text": "#F5F5F0", "text_secondary": "#D1CEC8", "text_muted": "#A6A6A1",
        "accent": "#D4AF37", "accent_soft": "#222222", "accent_alt": "#B8B2A0",
        "accent_third": "#92928E", "crimson": "#C41E3A", "brass": "#D4AF37",
        "grid": "#111111", "shadow": "#111111", "shadow_soft": "#141414",
        "hover": "#303030", "hover_primary": "#303030",
        "handle": "#C2C2BF", "handle_outline": "#DFDFD8",
        "handle_dot": "#4C4C4C", "button_text": "#F5F5F0", "primary_text": "#F5F5F0",
        "success": "#242424", "focus": "#D4AF37",
        "window_list": "#171717", "window_select": "#333333",
        "button_border": "#4A4A4A", "font_family": "Microsoft YaHei UI",
    },
}

COMPONENT_TYPES = {
    "todo": ("待办清单", "✓"),
    "calendar": ("日历", "▦"),
    "reader": ("TXT 阅读", "▤"),
    "clipboard": ("剪贴板记录", "▢"),
    "report": ("日报记录", "✎"),
}

COLOR_ROLES = {
    "panel": {"#22282d", "#F4F3EF", "#1C1D1E", "#F5F0FA", "#0A0A0A", "#FBFBFD"},
    "control": {"#2d353c", "#E6E7E5", "#292A2A", "#E9E0F4", "#1A1A1A", "#FFFFFF"},
    "card": {"#2a3238", "#FAFAF8", "#232526", "#FCF9FF", "#262626", "#F8F9FC"},
    "divider": {"#b8c0c8", "#AEB6BD", "#A9A69E", "#E23BD1", "#2E2E2E", "#C8CDD5"},
    "divider_muted": {"#737d86", "#D3D7D9", "#55554F", "#75C9D9", "#202020", "#E6E8ED"},
    "text": {"#edf1f4", "#f1f3f5", "#e0e5e9", "#e4e8eb", "#e1e5e8", "#d4dbe0",
             "#283137", "#F0EDE4", "#25182F", "#F5F5F0", "#14213D"},
    "text_secondary": {"#d4d9de", "#d9dfe4", "#4F5C64", "#D3CEBF", "#563A67", "#D1CEC8", "#42526B"},
    "text_muted": {"#c0c7cd", "#aeb7bf", "#69757C", "#AAA69D", "#766782", "#A6A6A1", "#718096"},
    "accent": {"#d4e1db", "#c7cdd2", "#208F8C", "#C5A45E", "#D92CC5", "#D4AF37", "#635BFF"},
    "accent_soft": {"#F0EFFF", "#222222"},
    "accent_alt": {"#B46B60", "#B6A675", "#19AFC3", "#B8B2A0", "#7770FF"},
    "accent_third": {"#B08743", "#8E8B81", "#7853D6", "#92928E", "#C9C7FF"},
    "grid": {"#DCC9EB", "#111111", "#FBFBFD"},
    "shadow": {"#E9E8FF"}, "shadow_soft": {"#F2F1FF"},
    "hover": {"#39434a", "#414a51", "#45575a", "#4a535a", "#D6DDDC", "#383831", "#E7D8F1", "#303030", "#F3F2FF"},
    "hover_primary": {"#554DE8"},
    "handle": {"#c3c9cf", "#D9DDE0", "#C3C1BB", "#F2E7F8", "#C2C2BF", "#E8EBF0"},
    "handle_outline": {"#e0e4e8", "#F5F6F6", "#E5E1D7", "#FFFFFF", "#DFDFD8"},
    "handle_dot": {"#626b73", "#59636B", "#5E5C55", "#633F75", "#4C4C4C"},
    "button_text": {"white", "#ffffff", "#283137", "#F0EDE4", "#25182F", "#F5F5F0", "#14213D"},
    "primary_text": {"#FFFFFF"},
    "success": {"#2d634b", "#E4F1EF", "#423B2B", "#F2E5F4", "#242424"},
    "window_list": {"#ffffff", "#FFFFFF", "#242526", "#F8F4FB", "#171717"},
    "window_select": {"#4a535a", "#DDE8E6", "#3C392F", "#EBDCF4", "#333333"},
    "button_border": {"#E2E5EC"}, "focus": {"#8B85FF"},
}

COLOR_ROLE_BY_VALUE = {
    value.casefold(): role for role, values in COLOR_ROLES.items() for value in values
}


def set_palette_globals(name):
    global PANEL_BG, CONTROL_BG, CARD_BG, DIVIDER, DIVIDER_MUTED, CRIMSON
    palette = PALETTES[name]
    PANEL_BG, CONTROL_BG, CARD_BG = palette["panel"], palette["control"], palette["card"]
    DIVIDER, DIVIDER_MUTED = palette["divider"], palette["divider_muted"]
    CRIMSON = palette["crimson"]


class RECT(ctypes.Structure):
    _fields_ = [("left", wintypes.LONG), ("top", wintypes.LONG),
                ("right", wintypes.LONG), ("bottom", wintypes.LONG)]


class MONITORINFOEXW(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("rcMonitor", RECT),
                ("rcWork", RECT), ("dwFlags", wintypes.DWORD),
                ("szDevice", wintypes.WCHAR * 32)]


class APPBARDATA(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.DWORD), ("hWnd", wintypes.HWND),
                ("uCallbackMessage", wintypes.UINT), ("uEdge", wintypes.UINT),
                ("rc", RECT), ("lParam", wintypes.LPARAM)]


class POINT(ctypes.Structure):
    _fields_ = [("x", wintypes.LONG), ("y", wintypes.LONG)]


class DesktopIconKeeper:
    """Keep Explorer from reflowing desktop icons to a neighboring monitor."""
    LVS_AUTOARRANGE = 0x0100
    LVM_GETITEMCOUNT = 0x1004
    LVM_GETITEMPOSITION = 0x1010
    LVM_SETITEMPOSITION32 = 0x1031
    PROCESS_ACCESS = 0x0008 | 0x0010 | 0x0020

    def __init__(self, monitors):
        self.monitors = monitors
        self.listview = self.find_listview()
        self.original_style = None
        self._set_auto_arrange(False)

    @staticmethod
    def find_listview():
        user32 = ctypes.windll.user32
        progman = user32.FindWindowW("Progman", None)
        view = user32.FindWindowExW(progman, 0, "SHELLDLL_DefView", None) if progman else 0
        if not view:
            found = []
            enum_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
            def check(hwnd, _):
                child = user32.FindWindowExW(hwnd, 0, "SHELLDLL_DefView", None)
                if child:
                    found.append(child)
                    return False
                return True
            callback = enum_type(check)
            user32.EnumWindows(callback, 0)
            view = found[0] if found else 0
        return user32.FindWindowExW(view, 0, "SysListView32", "FolderView") if view else 0

    def _set_auto_arrange(self, enabled):
        if not self.listview:
            return
        u = ctypes.windll.user32
        get_style = u.GetWindowLongPtrW
        set_style = u.SetWindowLongPtrW
        get_style.restype = ctypes.c_ssize_t
        get_style.argtypes = [wintypes.HWND, ctypes.c_int]
        set_style.restype = ctypes.c_ssize_t
        set_style.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
        style = get_style(self.listview, -16)
        if self.original_style is None:
            self.original_style = style
        new_style = (style | self.LVS_AUTOARRANGE) if enabled else (style & ~self.LVS_AUTOARRANGE)
        set_style(self.listview, -16, new_style)
        u.SetWindowPos(self.listview, 0, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0004 | 0x0020)

    def _remote_points(self):
        if not self.listview:
            return None
        u, k = ctypes.windll.user32, ctypes.windll.kernel32
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(self.listview, ctypes.byref(pid))
        open_process = k.OpenProcess
        open_process.restype = wintypes.HANDLE
        open_process.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        process = open_process(self.PROCESS_ACCESS, False, pid.value)
        if not process:
            return None
        alloc = k.VirtualAllocEx
        alloc.restype = ctypes.c_void_p
        alloc.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wintypes.DWORD, wintypes.DWORD]
        memory = alloc(process, None, ctypes.sizeof(POINT), 0x3000, 0x04)
        if not memory:
            k.CloseHandle(process)
            return None
        send = u.SendMessageW
        send.restype = ctypes.c_ssize_t
        send.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
        read_memory = k.ReadProcessMemory
        read_memory.restype = wintypes.BOOL
        read_memory.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
        count = int(u.SendMessageW(self.listview, self.LVM_GETITEMCOUNT, 0, 0))
        points = []
        for index in range(count):
            send(self.listview, self.LVM_GETITEMPOSITION, index, ctypes.c_ssize_t(memory).value)
            point = POINT()
            read = ctypes.c_size_t()
            if read_memory(process, memory, ctypes.byref(point), ctypes.sizeof(point), ctypes.byref(read)):
                points.append((point.x, point.y))
            else:
                points.append(None)
        k.VirtualFreeEx(process, memory, 0, 0x8000)
        k.CloseHandle(process)
        return points

    def _monitor_at(self, point, origin):
        if point is None:
            return None
        x, y = origin[0] + point[0] + 32, origin[1] + point[1] + 32
        for monitor in self.monitors:
            if (monitor["x"] <= x < monitor["x"] + monitor["width"] and
                    monitor["y"] <= y < monitor["y"] + monitor["height"]):
                return monitor["device"]
        return None

    def capture(self):
        points = self._remote_points()
        if points is None:
            return None
        r = RECT()
        ctypes.windll.user32.GetWindowRect(self.listview, ctypes.byref(r))
        origin = (r.left, r.top)
        return {"points": points, "origin": origin,
                "monitors": [self._monitor_at(p, origin) for p in points]}

    def restore_monitor_ownership(self, snapshot):
        current = self.capture()
        if not snapshot or not current or not self.listview:
            return
        moved = []
        for index, old_point in enumerate(snapshot["points"]):
            if index >= len(current["points"]):
                break
            old_monitor = snapshot["monitors"][index]
            new_monitor = current["monitors"][index]
            if old_point is None or not old_monitor:
                continue
            if old_monitor != new_monitor:
                moved.append((index, old_point))
        if moved:
            self._set_icon_positions(moved)

    def _set_icon_positions(self, positions):
        """LVM_SETITEMPOSITION32 expects a POINT pointer in Explorer's process."""
        u, k = ctypes.windll.user32, ctypes.windll.kernel32
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(self.listview, ctypes.byref(pid))
        open_process = k.OpenProcess
        open_process.restype = wintypes.HANDLE
        open_process.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        process = open_process(self.PROCESS_ACCESS, False, pid.value)
        if not process:
            return False
        alloc = k.VirtualAllocEx
        alloc.restype = ctypes.c_void_p
        alloc.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_size_t, wintypes.DWORD, wintypes.DWORD]
        memory = alloc(process, None, ctypes.sizeof(POINT), 0x3000, 0x04)
        if not memory:
            k.CloseHandle(process)
            return False
        write_memory = k.WriteProcessMemory
        write_memory.restype = wintypes.BOOL
        write_memory.argtypes = [wintypes.HANDLE, ctypes.c_void_p, ctypes.c_void_p,
                                 ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
        send = u.SendMessageW
        send.restype = ctypes.c_ssize_t
        send.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_size_t, ctypes.c_ssize_t]
        for index, (x, y) in positions:
            point = POINT(x, y)
            written = ctypes.c_size_t()
            if write_memory(process, memory, ctypes.byref(point), ctypes.sizeof(point), ctypes.byref(written)):
                send(self.listview, self.LVM_SETITEMPOSITION32, index, ctypes.c_ssize_t(memory).value)
        k.VirtualFreeEx(process, memory, 0, 0x8000)
        k.CloseHandle(process)
        return True

    def restore_style(self):
        if self.listview and self.original_style is not None:
            set_style = ctypes.windll.user32.SetWindowLongPtrW
            set_style.restype = ctypes.c_ssize_t
            set_style.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
            set_style(self.listview, -16, self.original_style)


class ScreenAlreadyManaged(Exception):
    pass


def get_monitors():
    items = []
    callback_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HMONITOR,
                                        wintypes.HDC, ctypes.POINTER(RECT), wintypes.LPARAM)

    def callback(handle, _dc, _rect, _data):
        info = MONITORINFOEXW()
        info.cbSize = ctypes.sizeof(info)
        if ctypes.windll.user32.GetMonitorInfoW(handle, ctypes.byref(info)):
            r = info.rcMonitor
            items.append({"device": info.szDevice,
                          "x": r.left, "y": r.top,
                          "width": r.right - r.left, "height": r.bottom - r.top,
                          "primary": bool(info.dwFlags & 1)})
        return True

    callback_ref = callback_type(callback)
    ctypes.windll.user32.EnumDisplayMonitors(0, 0, callback_ref, 0)
    return items


def get_work_area():
    rect = RECT()
    if not ctypes.windll.user32.SystemParametersInfoW(SPI_GETWORKAREA, 0, ctypes.byref(rect), 0):
        raise ctypes.WinError()
    return rect.left, rect.top, rect.right, rect.bottom


def set_work_area(rect):
    value = RECT(*rect)
    if not ctypes.windll.user32.SystemParametersInfoW(
            SPI_SETWORKAREA, 0, ctypes.byref(value), SPIF_SENDCHANGE):
        raise ctypes.WinError()


def configure_window_apis():
    u = ctypes.windll.user32
    u.IsWindow.argtypes = [wintypes.HWND]
    u.IsWindow.restype = wintypes.BOOL
    u.IsWindowVisible.argtypes = [wintypes.HWND]
    u.IsWindowVisible.restype = wintypes.BOOL
    u.IsZoomed.argtypes = [wintypes.HWND]
    u.IsZoomed.restype = wintypes.BOOL
    u.IsIconic.argtypes = [wintypes.HWND]
    u.IsIconic.restype = wintypes.BOOL
    u.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(RECT)]
    u.GetWindowRect.restype = wintypes.BOOL
    u.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
    u.GetWindowThreadProcessId.restype = wintypes.DWORD
    u.GetWindowTextLengthW.argtypes = [wintypes.HWND]
    u.GetWindowTextLengthW.restype = ctypes.c_int
    u.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
    u.GetWindowTextW.restype = ctypes.c_int
    u.ShowWindow.argtypes = [wintypes.HWND, ctypes.c_int]
    u.ShowWindow.restype = wintypes.BOOL
    u.SetForegroundWindow.argtypes = [wintypes.HWND]
    u.SetForegroundWindow.restype = wintypes.BOOL
    u.SetWindowPos.argtypes = [wintypes.HWND, wintypes.HWND, ctypes.c_int, ctypes.c_int,
                               ctypes.c_int, ctypes.c_int, wintypes.UINT]
    u.SetWindowPos.restype = wintypes.BOOL
    u.GetTopWindow.argtypes = [wintypes.HWND]
    u.GetTopWindow.restype = wintypes.HWND
    u.GetWindow.argtypes = [wintypes.HWND, wintypes.UINT]
    u.GetWindow.restype = wintypes.HWND
    u.GetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int]
    u.GetWindowLongPtrW.restype = ctypes.c_ssize_t
    u.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
    u.SetWindowLongPtrW.restype = ctypes.c_ssize_t


def settings_path(device=None):
    root = Path(os.environ.get("LOCALAPPDATA", Path.home())) / "ScreenPlanner"
    root.mkdir(parents=True, exist_ok=True)
    suffix = "" if not device else "_" + "".join(ch for ch in device if ch.isalnum())
    return root / f"layout{suffix}.json"


class SoftButton(tk.Canvas):
    """Canvas button with a soft pill treatment in light mode and squared noir in dark mode."""

    def __init__(self, planner, master, text, command, style="secondary", width=128, height=30, icon=None):
        self.planner = planner
        self.label = text
        self.icon = icon
        self.command = command
        self.style = style
        self.selected = False
        self.enabled = True
        self.hovered = False
        self.pressed = False
        self.theme = planner.theme_name
        super().__init__(master, width=width, height=height, bg=PALETTES[self.theme]["panel"],
                         bd=0, highlightthickness=0, takefocus=True, cursor="hand2")
        self.bind("<Configure>", lambda _e: self.redraw())
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<FocusIn>", lambda _e: self.redraw())
        self.bind("<FocusOut>", lambda _e: self.redraw())
        self.bind("<KeyPress-Return>", self._key_activate)
        self.bind("<KeyPress-space>", self._key_activate)
        self.after_idle(self.redraw)

    def set_text(self, text):
        if text != self.label:
            self.label = text
            self.redraw()

    def set_selected(self, selected):
        self.selected = bool(selected)
        self.redraw()

    def set_state(self, enabled):
        self.enabled = bool(enabled)
        self.configure(cursor="hand2" if self.enabled else "arrow")
        self.redraw()

    def set_theme(self, theme):
        self.theme = theme
        self.configure(bg=PALETTES[theme]["panel"])
        self.redraw()

    @staticmethod
    def _rounded_points(x0, y0, x1, y1, radius):
        points = []
        corners = ((x1-radius, y0+radius, -90), (x1-radius, y1-radius, 0),
                   (x0+radius, y1-radius, 90), (x0+radius, y0+radius, 180))
        for cx, cy, start in corners:
            for angle in range(start, start + 91, 15):
                rad = math.radians(angle)
                points.extend((cx + radius * math.cos(rad),
                               cy + radius * math.sin(rad)))
        return points

    def _rounded_rect(self, x0, y0, x1, y1, radius, fill, outline, width=1):
        self.create_polygon(self._rounded_points(x0, y0, x1, y1, radius), smooth=True,
                            splinesteps=18, fill=fill, outline=outline, width=width)

    def _enter(self, _event):
        self.hovered = True
        self.redraw()

    def _leave(self, _event):
        self.hovered = False
        self.redraw()

    def _press(self, _event):
        if not self.enabled:
            return "break"
        self.pressed = True
        self.focus_set()
        try:
            self.grab_set()
        except tk.TclError:
            pass
        self.redraw()
        return "break"

    def _release(self, event):
        if not self.enabled:
            return "break"
        was_pressed = self.pressed
        self.pressed = False
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.redraw()
        if was_pressed and 0 <= event.x <= self.winfo_width() and 0 <= event.y <= self.winfo_height():
            self.command()
        return "break"

    def _key_activate(self, _event):
        if self.enabled:
            self.command()
        return "break"

    def redraw(self):
        if not hasattr(self, "theme") or not self.winfo_exists():
            return
        p = PALETTES[self.theme]
        w, h = max(1, self.winfo_width()), max(1, self.winfo_height())
        self.delete("all")
        dark = self.theme == "dark"
        primary = self.style == "primary" or (self.style == "toggle" and self.selected)
        fill = p["accent"] if primary else p["control"]
        fg = p["primary_text"] if primary else p["text"]
        outline = p["accent"] if primary else p["button_border"]
        if self.style == "quick":
            fill = p["card"] if dark else p["control"]
            outline = p["accent"] if self.selected else p["button_border"]
            if self.selected:
                fill = p["card"] if dark else p["accent_soft"]
            fg = p["text"]
        if dark:
            fill = p["accent"] if self.style == "toggle" and self.selected else p["control"]
            if self.style == "quick":
                fill = p["card"] if self.selected else p["control"]
            fg = p["text"]
            outline = p["accent"] if self.selected and self.style in ("toggle", "quick") else p["button_border"]
        if not self.enabled:
            fill = p["card"]
            fg = p["text_muted"]
        elif self.hovered:
            fill = p["hover_primary"] if primary else p["hover"]
        if self.pressed:
            fill = p["hover_primary"] if primary else p["hover"]

        margin = 4 if not dark and primary else 2
        y_top = 1
        y_bottom = max(y_top + 1, h - margin - 1)
        radius = min(16 if self.style != "quick" else 12, (y_bottom - y_top) / 2) if not dark else (10 if self.style == "quick" else 2)
        if self.style == "quick" and not dark:
            self._rounded_rect(2, y_top + 2, w - 2, y_bottom + 2, radius,
                               p["shadow_soft"], p["shadow_soft"], 1)
        if not dark and primary:
            self._rounded_rect(2, y_top + 3, w - 2, y_bottom + 2, radius,
                               p["shadow_soft"], p["shadow_soft"], 1)
            self._rounded_rect(2, y_top + 1, w - 2, y_bottom, radius,
                               p["shadow"], p["shadow"], 1)
        self._rounded_rect(2, y_top, w - 2, y_bottom, radius, fill, outline, 1)
        if self.focus_get() == self:
            self._rounded_rect(1, 0, w - 1, h - 1, radius + 1, "", p["focus"], 1)

        if self.style == "quick":
            icon = self.icon or "•"
            center_y = (y_top + y_bottom) / 2
            icon_color = p["text_muted"] if not self.enabled else p["accent"]
            self.create_text(w / 2, center_y - 9, text=icon, fill=icon_color,
                             font=(p["font_family"], 15, "bold"))
            self.create_text(w / 2, center_y + 11, text=self.label, fill=fg,
                             font=(p["font_family"], 8, "bold"))
        else:
            anchor = "w" if self.style == "card" else "center"
            x = 12 if anchor == "w" else w / 2
            font = (p["font_family"], 9, "bold")
            self.create_text(x, (y_top + y_bottom) / 2, text=self.label, fill=fg,
                             font=font, anchor=anchor)


class PlannerSlider(tk.Canvas):
    """Compact themed range slider with a clear filled track and a draggable thumb."""

    def __init__(self, planner, master, variable, minimum, maximum, command, height=34):
        self.planner = planner
        self.variable = variable
        self.minimum = float(minimum)
        self.maximum = float(maximum)
        self.command = command
        self.theme = planner.theme_name
        self.dragging = False
        self.hovered = False
        super().__init__(master, height=height, bg=PALETTES[self.theme]["panel"],
                         bd=0, highlightthickness=0, takefocus=True, cursor="hand2")
        self.bind("<Configure>", lambda _e: self.redraw())
        self.bind("<Enter>", self._enter)
        self.bind("<Leave>", self._leave)
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<B1-Motion>", self._motion)
        self.bind("<ButtonRelease-1>", self._release)
        self.bind("<KeyPress-Left>", lambda _e: self._nudge(-.25))
        self.bind("<KeyPress-Down>", lambda _e: self._nudge(-.25))
        self.bind("<KeyPress-Right>", lambda _e: self._nudge(.25))
        self.bind("<KeyPress-Up>", lambda _e: self._nudge(.25))
        self.bind("<Home>", lambda _e: self._set_value(self.minimum))
        self.bind("<End>", lambda _e: self._set_value(self.maximum))
        self.after_idle(self.redraw)

    def set_theme(self, theme):
        self.theme = theme
        self.configure(bg=PALETTES[theme]["panel"])
        self.redraw()

    def _enter(self, _event):
        self.hovered = True
        self.redraw()

    def _leave(self, _event):
        self.hovered = False
        self.redraw()

    def _value_at(self, x):
        left, right = 12, max(13, self.winfo_width() - 12)
        ratio = max(0.0, min(1.0, (x - left) / (right - left)))
        raw = self.minimum + ratio * (self.maximum - self.minimum)
        value = round(raw * 20) / 20
        return max(self.minimum, min(self.maximum, value))

    def _set_value(self, value):
        value = max(self.minimum, min(self.maximum, round(float(value) * 20) / 20))
        if abs(float(self.variable.get()) - value) < .001:
            return
        self.variable.set(value)
        self.command(str(value))
        self.redraw()

    def _press(self, event):
        self.dragging = True
        self.focus_set()
        self._set_value(self._value_at(event.x))
        return "break"

    def _motion(self, event):
        if self.dragging:
            self._set_value(self._value_at(event.x))
        return "break"

    def _release(self, _event):
        if self.dragging:
            self.dragging = False
            self.planner.root.after_idle(self.planner.commit_preview)
        return "break"

    def _nudge(self, amount):
        self._set_value(float(self.variable.get()) + amount)
        self.planner.root.after_idle(self.planner.commit_preview)
        return "break"

    def redraw(self):
        if not self.winfo_exists():
            return
        p = PALETTES[self.theme]
        w, h = max(1, self.winfo_width()), max(1, self.winfo_height())
        left, right, cy = 12, max(13, w - 12), h / 2
        ratio = (float(self.variable.get()) - self.minimum) / (self.maximum - self.minimum)
        thumb_x = left + (right - left) * max(0, min(1, ratio))
        radius = 7
        self.delete("all")
        self.create_line(left, cy, right, cy, fill=p["divider_muted"], width=4, capstyle="round")
        if thumb_x > left:
            self.create_line(left, cy, thumb_x, cy, fill=p["accent"], width=4, capstyle="round")
        # A neutral, slightly raised thumb stays readable in both themes.
        self.create_oval(thumb_x-radius, cy-radius+1, thumb_x+radius, cy+radius+1,
                         fill=p["divider_muted"], outline="")
        thumb_fill = p["control"]
        thumb_outline = p["accent"] if self.hovered or self.dragging or self.focus_get() == self else p["button_border"]
        self.create_oval(thumb_x-radius, cy-radius, thumb_x+radius, cy+radius,
                         fill=thumb_fill, outline=thumb_outline, width=2)


class PlannerCheck(tk.Canvas):
    """A compact theme-aware checkbox for the to-do list."""

    def __init__(self, planner, master, variable, command):
        self.planner = planner
        self.variable = variable
        self.command = command
        self.theme = planner.theme_name
        super().__init__(master, width=19, height=19, bg=PALETTES[self.theme]["panel"],
                         bd=0, highlightthickness=0, takefocus=True, cursor="hand2")
        self.bind("<Button-1>", self.toggle)
        self.bind("<space>", self.toggle)
        self.bind("<Configure>", lambda _e: self.redraw())
        self.after_idle(self.redraw)

    def toggle(self, _event=None):
        self.variable.set(not self.variable.get())
        self.redraw()
        self.command()
        return "break"

    def set_theme(self, theme):
        self.theme = theme
        self.configure(bg=PALETTES[theme]["panel"])
        self.redraw()

    def redraw(self):
        if not self.winfo_exists():
            return
        p = PALETTES[self.theme]
        self.delete("all")
        checked = bool(self.variable.get())
        fill = p["accent"] if checked else p["control"]
        outline = p["accent"] if checked else p["divider"]
        self.create_rectangle(2, 2, 17, 17, fill=fill, outline=outline, width=1.4)
        if checked:
            self.create_line(5, 10, 8, 13, 14, 6,
                             fill=p["panel"] if self.theme == "dark" else "#FFFFFF",
                             width=2, capstyle="round", joinstyle="round")


class ScreenPlanner:
    def __init__(self, target_device=None, parent_pid=None):
        configure_window_apis()
        self.monitors = get_monitors()
        self.target = next((m for m in self.monitors if m["device"] == target_device), None) if target_device else None
        if self.target is None and target_device:
            raise RuntimeError(f"找不到显示器 {target_device}，请刷新显示器列表后重试。")
        if self.target is None:
            self.target = next((m for m in self.monitors if m["device"].upper().endswith("DISPLAY2")), None)
            if self.target is None:
                self.target = next((m for m in self.monitors if m["primary"]), self.monitors[0])
        mutex_name = "Local\\ScreenPlanner_" + "".join(
            ch for ch in self.target["device"] if ch.isalnum())
        kernel32 = ctypes.windll.kernel32
        kernel32.CreateMutexW.restype = wintypes.HANDLE
        kernel32.CreateMutexW.argtypes = [wintypes.LPVOID, wintypes.BOOL, wintypes.LPCWSTR]
        self.mutex_handle = kernel32.CreateMutexW(None, False, mutex_name)
        if kernel32.GetLastError() == 183:
            kernel32.CloseHandle(self.mutex_handle)
            raise ScreenAlreadyManaged(self.target["device"])
        self.child_mode = bool(target_device)
        self.parent_pid = parent_pid
        self.shutdown_reason = None
        self.monitor_processes = {}
        self.original_work_area = get_work_area()
        self.path = settings_path(self.target["device"] if self.child_mode else None)
        (self.width_pct, self.height_pct, self.side_split_pct, self.saved_assignments,
         self.theme_name, self.components, self.component_data, self.side_zone_count,
         self.selected_monitors) = self.load_settings()
        if self.child_mode:
            try:
                coordinator = json.loads(settings_path().read_text(encoding="utf-8"))
                self.selected_monitors = coordinator.get("selected_monitors", self.selected_monitors)
            except (OSError, ValueError, TypeError):
                pass
        self.component_widgets = []
        self.component_window_items = []
        self.calendar_offsets = {}
        self.component_scroll_canvases = []
        self.clipboard_listboxes = []
        self.last_clipboard_value = None
        self.active_reader_paths = {}
        self.reader_save_jobs = {}
        set_palette_globals(self.theme_name)
        self.drag_axis = None
        self.drag_point = None
        self.drag_offset = 0
        self.drag_after_id = None
        self.drag_poll_id = None
        self.preview_active = False
        self.active_guide_line = None
        self.appbars_registered = False
        self.side_assignments = {zone: None for zone in range(1, self.side_zone_count + 1)}
        self.window_snapshots = {}
        self.icons = DesktopIconKeeper(self.monitors)
        self.root = tk.Tk()
        self.root.withdraw()
        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.bind_all("<ButtonRelease-1>", self.end_drag, add="+")
        self.width_pct = min(self.width_pct, 84)
        self.height_pct = min(self.height_pct, 80)
        self.right = self.make_panel("right")
        self.bottom = self.make_panel("bottom")
        self.settings_panel = tk.Frame(self.bottom, bg=PANEL_BG)
        self.split_handle = self.make_handle("split")
        self.build_controls()
        self.right_handle = self.make_handle("width")
        self.bottom_handle = self.make_handle("height")
        self.drag_guide = self.make_drag_guide()
        self.right.update_idletasks()
        self.bottom.update_idletasks()
        self.right_handle.update_idletasks()
        self.bottom_handle.update_idletasks()
        self.drag_guide.update_idletasks()
        self.make_clickthrough(self.drag_guide)
        self.apply_layout()
        self.apply_theme_to_widgets()
        self.update_theme_buttons()
        self.root.after(600, self.restore_saved_assignments)
        self.root.after(1500, self.monitor_selection_tick)

    def load_settings(self):
        try:
            data = json.loads(self.path.read_text(encoding="utf-8"))
            theme = data.get("theme", "light")
            if theme not in PALETTES:
                theme = "light"
            components = data.get("components")
            if not isinstance(components, list):
                components = [
                    {"id": "component-1", "type": "todo"},
                    {"id": "component-2", "type": "calendar"},
                    {"id": "component-3", "type": "reader"},
                ]
            components = [item for item in components if isinstance(item, dict)
                          and (item.get("type") is None or item.get("type") in COMPONENT_TYPES)]
            components = components[:8] or [{"id": "component-1", "type": "todo"}]
            component_data = data.get("component_data", {})
            if not isinstance(component_data, dict):
                component_data = {}
            return (max(55, min(84, float(data.get("width", 79)))),
                    max(55, min(80, float(data.get("height", 76)))),
                    max(20, min(80, float(data.get("side_split", 50)))),
                    data.get("assignments", []), theme, components, component_data,
                    1 if int(data.get("side_zone_count", 2)) == 1 else 2,
                    data.get("selected_monitors", []))
        except Exception:
            return 79, 76, 50, [], "light", [
                {"id": "component-1", "type": "todo"},
                {"id": "component-2", "type": "calendar"},
                {"id": "component-3", "type": "reader"},
            ], {}, 2, []

    def save_settings(self):
        try:
            self.path.write_text(json.dumps({"width": round(self.width_pct, 2), "height": round(self.height_pct, 2),
                                             "side_split": self.side_split_pct,
                                             "side_zone_count": self.side_zone_count,
                                             "theme": self.theme_name,
                                             "components": self.components,
                                             "component_data": self.component_data,
                                             "selected_monitors": self.selected_monitors,
                                             "assignments": [
                                                 {"zone": zone, "hwnd": int(hwnd),
                                                  "title": self.window_snapshots.get(hwnd, {}).get("title", "")}
                                                 for zone, hwnd in self.side_assignments.items() if hwnd
                                             ]},
                                            ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass

    def build_controls(self):
        self.operation_rule = tk.Frame(self.settings_panel, bg=DIVIDER, height=1)
        self.operation_rule.pack(side="top", fill="x")
        self.operation_left_rule = tk.Frame(self.settings_panel, bg=DIVIDER, width=1)
        self.operation_left_rule.pack(side="left", fill="y")
        self.operation_content = tk.Frame(self.settings_panel, bg=PANEL_BG)
        self.operation_content.pack(side="left", fill="both", expand=True)
        self.dashboard = tk.Frame(self.operation_content, bg=PANEL_BG)
        self.settings_controls = tk.Frame(self.operation_content, bg=PANEL_BG)
        self.build_dashboard()
        self.build_settings_controls()
        self.dashboard.pack(fill="both", expand=True)
        self.rebuild_component_zones()
        self.root.bind_all("<MouseWheel>", self.scroll_component_manager, add="+")
        self.root.bind_all("<MouseWheel>", self.scroll_component_body, add="+")
        self.root.bind_all("<MouseWheel>", self.scroll_side_controls, add="+")
        self.root.after(1000, self.update_clock)
        self.root.after(600, self.poll_clipboard)
        self.root.after(250, self.keep_windows_in_zones)

    def build_dashboard(self):
        pad = 9
        header = tk.Frame(self.dashboard, bg=PANEL_BG)
        header.pack(fill="x", padx=pad, pady=(7, 4))
        tk.Label(header, text="操作区", bg=PANEL_BG, fg=PALETTES[self.theme_name]["text"],
                 font=("Microsoft YaHei UI", 10, "bold")).pack(side="left")
        self.clock_text = tk.StringVar(value="")
        tk.Label(header, textvariable=self.clock_text, bg=PANEL_BG,
                 fg=PALETTES[self.theme_name]["text_secondary"],
                 font=("Microsoft YaHei UI", 8)).pack(side="right")
        tk.Frame(self.dashboard, bg=DIVIDER_MUTED, height=1).pack(fill="x", padx=pad, pady=(0, 5))

        grid = tk.Frame(self.dashboard, bg=PANEL_BG)
        grid.pack(fill="both", expand=True, padx=6, pady=1)
        for column in range(3):
            grid.grid_columnconfigure(column, weight=1, uniform="quick")
        for row in range(2):
            grid.grid_rowconfigure(row, weight=1, uniform="quick")
        self.quick_tiles = {}
        specs = (
            ("theme", "亮色模式", "☼", self.toggle_theme, True),
            ("workspace", "工作区边界", "▣", lambda: self.show_settings("workspace"), True),
            ("side", "副工作区", "▤", lambda: self.show_settings("side"), True),
            ("components", "组件管理", "▦", lambda: self.show_settings("components"), True),
            ("displays", "显示器", "▣", lambda: self.show_settings("displays"), True),
        )
        for index, (key, label, icon, command, enabled) in enumerate(specs):
            button = SoftButton(self, grid, label, command or (lambda: None),
                                style="quick", width=100, height=56, icon=icon)
            button.grid(row=index // 3, column=index % 3, sticky="nsew", padx=3, pady=3)
            button.set_state(enabled)
            self.quick_tiles[key] = button

        self.operation_status = tk.StringVar(value="主工作区 · 1920 × 1080")
        status_row = tk.Frame(self.dashboard, bg=PANEL_BG)
        status_row.pack(fill="x", padx=pad, pady=(2, 5))
        tk.Label(status_row, textvariable=self.operation_status, bg=PANEL_BG,
                 fg=PALETTES[self.theme_name]["text_muted"], anchor="w",
                 font=("Microsoft YaHei UI", 7)).pack(side="left", fill="x", expand=True)
        SoftButton(self, status_row, "退出", self.close, style="secondary", width=48, height=23
                   ).pack(side="right")
        self.quick_detail_section = None
        self.update_theme_buttons()

    def scroll_dashboard(self, event):
        self.dashboard_body_canvas.yview_scroll(int(-event.delta / 120), "units")

    def build_settings_controls(self):
        panel = self.settings_controls
        pad = 9
        header = tk.Frame(panel, bg=PANEL_BG)
        header.pack(fill="x", padx=pad, pady=(6, 4))
        self.settings_title = tk.Label(header, text="", bg=PANEL_BG,
                                       fg=PALETTES[self.theme_name]["text"],
                                       font=("Microsoft YaHei UI", 10, "bold"))
        self.settings_title.pack(side="left")
        SoftButton(self, header, "‹ 快捷面板", self.show_dashboard, style="secondary",
                   width=94, height=25).pack(side="right")

        self.workspace_controls = tk.Frame(panel, bg=PANEL_BG)
        self.side_controls = tk.Frame(panel, bg=PANEL_BG)
        self.side_controls_shell = tk.Frame(self.side_controls, bg=PANEL_BG)
        self.side_controls_shell.pack(fill="both", expand=True, padx=2)
        self.side_controls_canvas = tk.Canvas(self.side_controls_shell, bg=PANEL_BG,
                                             highlightthickness=0, bd=0)
        side_scrollbar = self.make_component_scrollbar(
            self.side_controls_shell, self.side_controls_canvas.yview, width=10)
        self.side_controls_canvas.configure(yscrollcommand=side_scrollbar.set)
        side_scrollbar.pack(side="right", fill="y")
        self.side_controls_canvas.pack(side="left", fill="both", expand=True)
        self.side_controls_body = tk.Frame(self.side_controls_canvas, bg=PANEL_BG)
        self.side_controls_body_item = self.side_controls_canvas.create_window(
            (0, 0), window=self.side_controls_body, anchor="nw")
        self.side_controls_body.bind(
            "<Configure>", lambda _e: self.side_controls_canvas.configure(
                scrollregion=self.side_controls_canvas.bbox("all")))
        self.side_controls_canvas.bind(
            "<Configure>", lambda e: self.side_controls_canvas.itemconfigure(
                self.side_controls_body_item, width=e.width))
        self.component_controls = tk.Frame(panel, bg=PANEL_BG)
        self.display_controls = tk.Frame(panel, bg=PANEL_BG)

        tk.Label(self.workspace_controls, text="拖动滑块预览边界，松开后应用到桌面。",
                 bg=PANEL_BG, fg=PALETTES[self.theme_name]["text_muted"], anchor="w",
                 font=("Microsoft YaHei UI", 8)).pack(fill="x", padx=pad, pady=(1, 5))
        self.width_var = tk.DoubleVar(value=self.width_pct)
        self.height_var = tk.DoubleVar(value=self.height_pct)
        self.width_label = tk.StringVar()
        self.height_label = tk.StringVar()
        tk.Label(self.display_controls, text="可只选一块屏幕，也可同时选择多块。未选中的屏幕会恢复原桌面。",
                 bg=PANEL_BG, fg=PALETTES[self.theme_name]["text_muted"], anchor="w",
                 justify="left", wraplength=360,
                 font=("Microsoft YaHei UI", 8)).pack(fill="x", padx=pad, pady=(1, 7))
        self.monitor_controls = tk.Frame(self.display_controls, bg=PANEL_BG)
        self.monitor_controls.pack(fill="x", padx=pad, pady=(1, 5))
        tk.Label(self.monitor_controls, text="分区显示器（可多选）", bg=PANEL_BG,
                 fg=PALETTES[self.theme_name]["text"], anchor="w",
                 font=("Microsoft YaHei UI", 8, "bold")).pack(fill="x", pady=(0, 2))
        self.monitor_vars = {}
        valid_devices = {monitor["device"] for monitor in self.monitors}
        selected = set(self.selected_monitors) & valid_devices
        if not selected:
            selected = {self.target["device"]}
        self.selected_monitors = [monitor["device"] for monitor in self.monitors
                                  if monitor["device"] in selected]
        for monitor in self.monitors:
            line = tk.Frame(self.monitor_controls, bg=PANEL_BG)
            line.pack(fill="x", pady=1)
            var = tk.BooleanVar(value=monitor["device"] in selected)
            self.monitor_vars[monitor["device"]] = var
            description = (f"{monitor['device']} · {monitor['width']} × {monitor['height']}"
                           + (" · 主屏" if monitor["primary"] else ""))
            tk.Checkbutton(line, text=description, variable=var, anchor="w",
                           bg=PANEL_BG, fg=PALETTES[self.theme_name]["text_secondary"],
                           activebackground=PANEL_BG, activeforeground=PALETTES[self.theme_name]["text"],
                           selectcolor=PALETTES[self.theme_name]["control"], bd=0,
                           font=("Microsoft YaHei UI", 8)).pack(side="left", fill="x", expand=True)
        SoftButton(self, self.monitor_controls, "应用到所选显示器", self.apply_monitor_selection,
                   style="secondary", height=25).pack(fill="x", pady=(3, 0))
        self.add_slider("宽度", self.width_var, self.width_label, self.on_width, self.workspace_controls)
        self.add_slider("高度", self.height_var, self.height_label, self.on_height, self.workspace_controls)

        zone_count_row = tk.Frame(self.side_controls_body, bg=PANEL_BG)
        zone_count_row.pack(fill="x", padx=pad, pady=(1, 3))
        tk.Label(zone_count_row, text="副工作区数量", bg=PANEL_BG,
                 fg=PALETTES[self.theme_name]["text"],
                 font=("Microsoft YaHei UI", 8)).pack(side="left")
        self.zone_count_buttons = {}
        for count in (1, 2):
            button = SoftButton(self, zone_count_row, f"{count} 个区",
                                lambda n=count: self.set_side_zone_count(n),
                                style="toggle", width=64, height=25)
            button.pack(side="right", padx=(4, 0))
            self.zone_count_buttons[count] = button
        split_row = tk.Frame(self.side_controls_body, bg=PANEL_BG)
        self.split_row = split_row
        split_row.pack(fill="x", padx=pad, pady=(1, 0))
        tk.Label(split_row, text="副区分割", bg=PANEL_BG, fg=PALETTES[self.theme_name]["text"],
                 font=("Microsoft YaHei UI", 8)).pack(side="left")
        self.split_label = tk.StringVar(value=f"{self.side_split_pct}%")
        tk.Label(split_row, textvariable=self.split_label, bg=PANEL_BG, fg=PALETTES[self.theme_name]["text_secondary"],
                 font=("Microsoft YaHei UI", 8, "bold")).pack(side="right")
        self.split_var = tk.DoubleVar(value=self.side_split_pct)
        self.split_scale = PlannerSlider(self, self.side_controls_body, self.split_var, 20, 80, self.on_split)
        self.split_scale.pack(fill="x", padx=5, pady=(0, 2))

        tk.Label(self.side_controls_body, text="选择窗口并放入对应区域", bg=PANEL_BG,
                 fg=PALETTES[self.theme_name]["text_muted"], anchor="w",
                 font=("Microsoft YaHei UI", 8)).pack(fill="x", padx=pad, pady=(2, 2))
        self.zone_buttons = {}
        self.zone_rows = {}
        for zone in (1, 2):
            row = tk.Frame(self.side_controls_body, bg=PANEL_BG)
            row.pack(fill="x", padx=pad, pady=2)
            self.zone_rows[zone] = row
            button = SoftButton(self, row, f"副工作区 {zone} · 选择窗口",
                                lambda z=zone: self.open_zone_picker(z), style="card", width=160, height=30)
            button.pack(side="left", fill="x", expand=True)
            SoftButton(self, row, "铺满", lambda z=zone: self.fill_zone(z),
                       style="secondary", width=48, height=28).pack(side="left", padx=(4, 0))
            SoftButton(self, row, "×", lambda z=zone: self.clear_zone(z),
                       style="secondary", width=30, height=28).pack(side="left", padx=(4, 0))
            self.zone_buttons[zone] = button

        manager_shell = tk.Frame(self.component_controls, bg=PANEL_BG)
        manager_shell.pack(fill="both", expand=True, padx=2)
        self.component_manager_canvas = tk.Canvas(manager_shell, bg=PANEL_BG,
                                                  highlightthickness=0, bd=0)
        manager_scrollbar = tk.Scrollbar(
            manager_shell, orient="vertical", command=self.component_manager_canvas.yview,
            bg=PALETTES[self.theme_name]["control"],
            activebackground=PALETTES[self.theme_name]["accent"],
            troughcolor=PALETTES[self.theme_name]["divider_muted"],
            relief="flat", bd=0, highlightthickness=0, width=11)
        manager_scrollbar.pack(side="right", fill="y")
        self.component_manager_canvas.configure(yscrollcommand=manager_scrollbar.set)
        self.component_manager_canvas.pack(side="left", fill="both", expand=True)
        self.component_manager_body = tk.Frame(self.component_manager_canvas, bg=PANEL_BG)
        self.component_manager_body_item = self.component_manager_canvas.create_window(
            (0, 0), window=self.component_manager_body, anchor="nw")
        self.component_manager_body.bind(
            "<Configure>", lambda _e: self.component_manager_canvas.configure(
                scrollregion=self.component_manager_canvas.bbox("all")))
        self.component_manager_canvas.bind(
            "<Configure>", lambda e: self.component_manager_canvas.itemconfigure(
                self.component_manager_body_item, width=e.width))

        component_toolbar = tk.Frame(self.component_manager_body, bg=PANEL_BG)
        component_toolbar.pack(fill="x", padx=pad, pady=(2, 4))
        SoftButton(self, component_toolbar, "− 删除选中区", self.remove_component_zone,
                   style="secondary", width=96, height=26).pack(side="left")
        self.component_count_label = tk.StringVar(value="组件区 3 个")
        tk.Label(component_toolbar, textvariable=self.component_count_label, bg=PANEL_BG,
                 fg=PALETTES[self.theme_name]["text_secondary"],
                 font=("Microsoft YaHei UI", 8, "bold")).pack(side="left", expand=True)
        SoftButton(self, component_toolbar, "＋ 添加组件区", self.add_component_zone,
                   style="primary", width=102, height=26).pack(side="right")

        tk.Label(self.component_manager_body, text="选择要配置的区域", bg=PANEL_BG,
                 fg=PALETTES[self.theme_name]["text_muted"], anchor="w",
                 font=("Microsoft YaHei UI", 8)).pack(fill="x", padx=pad, pady=(1, 2))
        self.component_zone_selector = tk.Frame(self.component_manager_body, bg=PANEL_BG)
        self.component_zone_selector.pack(fill="x", padx=pad, pady=(0, 4))
        self.component_type_heading = tk.Label(self.component_manager_body, text="选择组件", bg=PANEL_BG,
                                               fg=PALETTES[self.theme_name]["text_muted"], anchor="w",
                                               font=("Microsoft YaHei UI", 8))
        self.component_type_heading.pack(fill="x", padx=pad, pady=(1, 2))
        type_grid = tk.Frame(self.component_manager_body, bg=PANEL_BG)
        type_grid.pack(fill="both", expand=True, padx=pad - 3, pady=(0, 4))
        for col in range(3):
            type_grid.grid_columnconfigure(col, weight=1, uniform="component-type")
        self.component_type_buttons = {}
        for index, (type_key, (label, icon)) in enumerate(COMPONENT_TYPES.items()):
            button = SoftButton(self, type_grid, label,
                                lambda t=type_key: self.assign_component_type(t),
                                style="quick", height=50, icon=icon)
            button.grid(row=index // 3, column=index % 3, sticky="nsew", padx=4, pady=4)
            self.component_type_buttons[type_key] = button
        clear_button = SoftButton(self, type_grid, "空白区域",
                                  lambda: self.assign_component_type(None),
                                  style="quick", height=50, icon="＋")
        clear_button.grid(row=1, column=2, sticky="nsew", padx=4, pady=4)
        self.component_type_buttons[None] = clear_button
        self.selected_component_index = 0
        self.refresh_component_manager()
        self.refresh_zone_controls()

        actions = tk.Frame(panel, bg=PANEL_BG)
        actions.pack(side="bottom", fill="x", padx=pad, pady=(4, 5))
        SoftButton(self, actions, "应用", self.apply_layout, style="primary", height=28
                   ).pack(side="left", fill="x", expand=True, padx=(0, 4))
        SoftButton(self, actions, "应用并返回", self.apply_and_return, style="secondary", height=28
                   ).pack(side="left", fill="x", expand=True, padx=(4, 0))
        footer = tk.Frame(panel, bg=PANEL_BG)
        footer.pack(side="bottom", fill="x", padx=pad, pady=(0, 2))
        self.status = tk.StringVar(value="正在应用分区")
        tk.Label(footer, textvariable=self.status, bg=PANEL_BG, fg=PALETTES[self.theme_name]["text_muted"],
                 anchor="w", font=("Microsoft YaHei UI", 7)).pack(side="left", fill="x", expand=True)
        self.bottom.bind("<Escape>", lambda _e: self.close())

    def show_settings(self, section="workspace"):
        self.dashboard.pack_forget()
        self.workspace_controls.pack_forget()
        self.side_controls.pack_forget()
        self.component_controls.pack_forget()
        self.display_controls.pack_forget()
        self.settings_controls.pack(fill="both", expand=True)
        self.quick_detail_section = section
        titles = {"workspace": "工作区边界", "side": "副工作区", "components": "组件区管理",
                  "displays": "显示器分区"}
        self.settings_title.configure(text=titles.get(section, "组件区管理"))
        if section == "workspace":
            self.workspace_controls.pack(fill="both", expand=True)
        elif section == "side":
            self.side_controls.pack(fill="both", expand=True)
        elif section == "displays":
            self.display_controls.pack(fill="both", expand=True)
        else:
            self.component_controls.pack(fill="both", expand=True)
            self.refresh_component_manager()
        self.update_theme_buttons()

    def set_side_zone_count(self, count):
        count = 1 if int(count) <= 1 else 2
        if count == self.side_zone_count:
            return
        if count == 1 and self.side_assignments.get(2):
            self.restore_window(self.side_assignments[2])
        self.side_zone_count = count
        self.side_assignments = {zone: self.side_assignments.get(zone) for zone in range(1, count + 1)}
        self.refresh_zone_controls()
        self.draw_panel(self.right._planner_canvas, "right")
        self.position_handles()
        self.place_assigned_windows()
        self.save_settings()

    def refresh_zone_controls(self):
        for count, button in getattr(self, "zone_count_buttons", {}).items():
            button.set_selected(count == self.side_zone_count)
        for zone, row in getattr(self, "zone_rows", {}).items():
            if zone <= self.side_zone_count:
                row.pack(fill="x", padx=9, pady=2)
            else:
                row.pack_forget()
        if hasattr(self, "split_scale"):
            if self.side_zone_count == 2:
                self.split_row.pack(fill="x", padx=9, pady=(1, 0))
                self.split_scale.pack(fill="x", padx=5, pady=(0, 2))
            else:
                self.split_row.pack_forget()
                self.split_scale.pack_forget()

    def apply_monitor_selection(self):
        selected = [device for device, var in self.monitor_vars.items() if var.get()]
        if not selected:
            self.status.set("至少选择一块需要分区的显示器。")
            return
        self.selected_monitors = selected
        coordinator_path = settings_path()
        try:
            coordinator_data = json.loads(coordinator_path.read_text(encoding="utf-8"))
        except (OSError, ValueError, TypeError):
            coordinator_data = {}
        coordinator_data["selected_monitors"] = selected
        try:
            coordinator_path.write_text(json.dumps(coordinator_data, ensure_ascii=False, indent=2),
                                        encoding="utf-8")
        except OSError as error:
            self.status.set(f"无法保存显示器选择：{error}")
            return
        self.save_settings()
        self.sync_monitor_children()
        if self.target["device"] not in selected:
            self.status.set("正在关闭当前未选屏幕的分区；所选屏幕会独立保留分区。")
            self.shutdown_reason = "selection"
            self.root.after(900, self.close)
        else:
            self.status.set("已应用到所选显示器；未选中的显示器正在恢复原桌面。")

    def sync_monitor_children(self):
        selected = set(self.selected_monitors)
        for device in selected:
            if device == self.target["device"]:
                continue
            process = self.monitor_processes.get(device)
            if process is not None and process.poll() is None:
                continue
            args = [sys.executable]
            if not getattr(sys, "frozen", False):
                args.append(str(Path(sys.argv[0]).resolve()))
            args.extend(["--monitor", device])
            try:
                self.monitor_processes[device] = subprocess.Popen(
                    args, cwd=str(Path(sys.argv[0]).resolve().parent),
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            except OSError as error:
                self.status.set(f"无法启动 {device} 的分区：{error}")

    def monitor_selection_tick(self):
        if not self.root.winfo_exists():
            return
        try:
            data = json.loads(settings_path().read_text(encoding="utf-8"))
            selected = set(data.get("selected_monitors", []))
        except (OSError, ValueError, TypeError):
            selected = set()
        if self.target["device"] not in selected:
            self.shutdown_reason = "selection"
            self.close()
            return
        self.root.after(1500, self.monitor_selection_tick)

    def show_dashboard(self):
        self.settings_controls.pack_forget()
        self.workspace_controls.pack_forget()
        self.side_controls.pack_forget()
        self.component_controls.pack_forget()
        self.display_controls.pack_forget()
        self.quick_detail_section = None
        self.dashboard.pack(fill="both", expand=True)
        self.update_theme_buttons()

    def refresh_component_manager(self):
        if not hasattr(self, "component_zone_selector"):
            return
        for child in self.component_zone_selector.winfo_children():
            child.destroy()
        self.component_count_label.set(f"组件区 {len(self.components)} 个")
        columns = min(5, max(1, len(self.components)))
        for column in range(columns):
            self.component_zone_selector.grid_columnconfigure(column, weight=1, uniform="component-zone")
        self.component_zone_buttons = []
        for index, component in enumerate(self.components):
            button = SoftButton(self, self.component_zone_selector,
                                f"区 {index + 1}",
                                lambda i=index: self.select_component_zone(i),
                                style="toggle", width=80, height=27)
            button.grid(row=index // columns, column=index % columns,
                        sticky="ew", padx=2, pady=2)
            button.set_selected(index == self.selected_component_index)
            self.component_zone_buttons.append(button)
        selected_type = self.components[self.selected_component_index].get("type") if self.components else None
        selected_name = COMPONENT_TYPES.get(selected_type, ("空白区域", ""))[0]
        self.component_type_heading.configure(
            text=f"区 {self.selected_component_index + 1} · 当前：{selected_name}")
        for type_key, button in self.component_type_buttons.items():
            button.set_selected(type_key == selected_type)
            button.set_state(bool(self.components))
        self.component_manager_canvas.after_idle(
            lambda: self.component_manager_canvas.configure(
                scrollregion=self.component_manager_canvas.bbox("all")))

    def scroll_component_manager(self, event):
        if self.quick_detail_section != "components":
            return
        canvas = self.component_manager_canvas
        left, top = canvas.winfo_rootx(), canvas.winfo_rooty()
        if not (left <= event.x_root <= left + canvas.winfo_width()
                and top <= event.y_root <= top + canvas.winfo_height()):
            return
        canvas.yview_scroll(int(-event.delta / 120), "units")
        return "break"

    def scroll_side_controls(self, event):
        if self.quick_detail_section != "side":
            return
        canvas = self.side_controls_canvas
        left, top = canvas.winfo_rootx(), canvas.winfo_rooty()
        if not (left <= event.x_root <= left + canvas.winfo_width()
                and top <= event.y_root <= top + canvas.winfo_height()):
            return
        canvas.yview_scroll(int(-event.delta / 120), "units")
        return "break"

    def register_component_scroll_canvas(self, canvas):
        self.component_scroll_canvases.append(canvas)

    def make_component_scrollbar(self, parent, command, width=10):
        palette = PALETTES[self.theme_name]
        return tk.Scrollbar(parent, orient="vertical", command=command,
                            bg=palette["control"], activebackground=palette["accent"],
                            troughcolor=palette["divider_muted"], relief="flat", bd=0,
                            highlightthickness=0, width=width)

    def scroll_component_body(self, event):
        pointer_x, pointer_y = event.x_root, event.y_root
        active = []
        matched = False
        for canvas in self.component_scroll_canvases:
            try:
                if not canvas.winfo_exists():
                    continue
                active.append(canvas)
                left, top = canvas.winfo_rootx(), canvas.winfo_rooty()
                if (left <= pointer_x <= left + canvas.winfo_width()
                        and top <= pointer_y <= top + canvas.winfo_height()):
                    canvas.yview_scroll(int(-event.delta / 120), "units")
                    matched = True
            except tk.TclError:
                continue
        self.component_scroll_canvases = active
        return "break" if matched else None

    def select_component_zone(self, index):
        if 0 <= index < len(self.components):
            self.selected_component_index = index
            self.refresh_component_manager()

    def add_component_zone(self):
        if len(self.components) >= 8:
            self.status.set("最多支持 8 个组件区")
            return
        self.components.append({"id": f"component-{time.time_ns()}", "type": None})
        self.selected_component_index = len(self.components) - 1
        self.rebuild_component_zones()
        self.refresh_component_manager()
        self.save_settings()

    def remove_component_zone(self):
        if len(self.components) <= 1:
            self.status.set("至少保留 1 个组件区")
            return
        removed = self.components.pop(self.selected_component_index)
        self.component_data.pop(removed.get("id"), None)
        self.selected_component_index = min(self.selected_component_index, len(self.components) - 1)
        self.rebuild_component_zones()
        self.refresh_component_manager()
        self.save_settings()

    def assign_component_type(self, type_key):
        if not self.components:
            return
        component = self.components[self.selected_component_index]
        component["type"] = type_key
        self.rebuild_component_zones()
        self.refresh_component_manager()
        self.save_settings()

    def open_component_manager(self, index):
        self.selected_component_index = max(0, min(index, len(self.components) - 1))
        self.show_settings("components")

    def component_state(self, component):
        component_id = component.setdefault("id", f"component-{time.time_ns()}")
        return self.component_data.setdefault(component_id, {})

    def rebuild_component_zones(self):
        canvas = self.bottom._planner_canvas
        self.clipboard_listboxes = []
        for item in self.component_window_items:
            canvas.delete(item)
        self.component_window_items.clear()
        for widget in self.component_widgets:
            try:
                widget.destroy()
            except tk.TclError:
                pass
        self.component_widgets.clear()
        for index, component in enumerate(self.components):
            pane = tk.Frame(self.bottom, bg=PANEL_BG, bd=0, highlightthickness=0)
            self.build_component_widget(pane, index, component)
            item = canvas.create_window(0, 0, window=pane, anchor="nw")
            self.component_widgets.append(pane)
            self.component_window_items.append(item)
        self.draw_panel(canvas, "bottom")

    def persist_component_change(self):
        self.save_settings()

    def queue_reader_save(self, component_id):
        job = self.reader_save_jobs.pop(component_id, None)
        if job is not None:
            try:
                self.root.after_cancel(job)
            except tk.TclError:
                pass
        self.reader_save_jobs[component_id] = self.root.after(
            500, lambda key=component_id: self.flush_reader_save(key))

    def flush_reader_save(self, component_id):
        self.reader_save_jobs.pop(component_id, None)
        self.save_settings()

    def flush_reader_saves(self):
        for component_id, job in list(self.reader_save_jobs.items()):
            try:
                self.root.after_cancel(job)
            except tk.TclError:
                pass
            self.reader_save_jobs.pop(component_id, None)
        self.save_settings()

    def build_component_widget(self, pane, index, component):
        kind = component.get("type")
        if kind not in COMPONENT_TYPES:
            select = tk.Frame(pane, bg=PANEL_BG, cursor="hand2")
            select.pack(fill="both", expand=True)
            tk.Label(select, text=f"＋  组件区 {index + 1}\n点击选择组件", bg=PANEL_BG,
                     fg=PALETTES[self.theme_name]["text_muted"], justify="center",
                     font=("Microsoft YaHei UI", 9)).pack(expand=True)
            select.bind("<Button-1>", lambda _e, i=index: self.open_component_manager(i))
            for child in select.winfo_children():
                child.bind("<Button-1>", lambda _e, i=index: self.open_component_manager(i))
            return

        state = self.component_state(component)
        title, icon = COMPONENT_TYPES[kind]
        header = tk.Frame(pane, bg=PANEL_BG)
        header.pack(fill="x", padx=8, pady=(5, 2))
        tk.Label(header, text=f"{icon}  {title}", bg=PANEL_BG,
                 fg=PALETTES[self.theme_name]["text"], anchor="w",
                 font=("Microsoft YaHei UI", 8, "bold")).pack(side="left", fill="x", expand=True)
        SoftButton(self, header, "更改", lambda i=index: self.open_component_manager(i),
                   style="secondary", width=45, height=22).pack(side="right")
        body = tk.Frame(pane, bg=PANEL_BG)
        body.pack(fill="both", expand=True, padx=7, pady=(1, 6))

        if kind == "todo":
            self.build_todo_component(body, component, state)
        elif kind == "calendar":
            self.build_calendar_component(body, component)
        elif kind == "reader":
            self.build_reader_component(body, component, state)
        elif kind == "clipboard":
            self.build_clipboard_component(body, component, state)
        elif kind == "report":
            self.build_report_component(body, component, state)

    def build_todo_component(self, body, component, state):
        entry_row = tk.Frame(body, bg=PANEL_BG)
        entry_row.pack(fill="x", pady=(0, 3))
        entry = tk.Entry(entry_row, bg=PALETTES[self.theme_name]["control"],
                         fg=PALETTES[self.theme_name]["text"], insertbackground=PALETTES[self.theme_name]["text"],
                         relief="solid", bd=1, highlightthickness=1,
                         highlightbackground=PALETTES[self.theme_name]["divider"],
                         highlightcolor=PALETTES[self.theme_name]["accent"],
                         font=("Microsoft YaHei UI", 9))
        entry.pack(side="left", fill="x", expand=True, ipady=4)

        def add_task(_event=None):
            value = entry.get().strip()
            if not value:
                return
            state.setdefault("tasks", []).append({"text": value[:120], "done": False})
            self.persist_component_change()
            entry.delete(0, "end")
            state["todo_view"] = "pending"
            render_tasks()

        SoftButton(self, entry_row, "添加", add_task, style="primary", width=42, height=24
                   ).pack(side="right", padx=(4, 0))
        entry.bind("<Return>", add_task)
        tasks = state.setdefault("tasks", [])
        tabs = tk.Frame(body, bg=PANEL_BG)
        tabs.pack(fill="x", pady=(0, 3))
        view = state.setdefault("todo_view", "pending")
        self.todo_view_var = view
        tab_buttons = {}
        self.todo_pending_count = tk.StringVar(value="")
        self.todo_done_count = tk.StringVar(value="")
        for key, label in (("pending", "待办"), ("completed", "已完成")):
            text = label
            button = SoftButton(self, tabs, text, lambda k=key: show_view(k),
                                style="toggle", width=78, height=23)
            button.pack(side="left", fill="x", expand=True, padx=(0, 3) if key == "pending" else (3, 0))
            tab_buttons[key] = button

        list_shell = tk.Frame(body, bg=PANEL_BG)
        list_shell.pack(fill="both", expand=True)
        task_canvas = tk.Canvas(list_shell, bg=PANEL_BG, highlightthickness=0, bd=0)
        task_canvas.pack(side="left", fill="both", expand=True)
        task_scrollbar = tk.Scrollbar(
            list_shell, orient="vertical", command=task_canvas.yview,
            bg=PALETTES[self.theme_name]["control"],
            activebackground=PALETTES[self.theme_name]["accent"],
            troughcolor=PALETTES[self.theme_name]["divider_muted"],
            relief="flat", bd=0, highlightthickness=0, width=10)
        task_scrollbar.pack(side="right", fill="y")
        task_canvas.configure(yscrollcommand=task_scrollbar.set)
        task_body = tk.Frame(task_canvas, bg=PANEL_BG)
        task_body_item = task_canvas.create_window((0, 0), window=task_body, anchor="nw")
        task_body.bind("<Configure>", lambda _e: task_canvas.configure(
            scrollregion=task_canvas.bbox("all")))
        task_canvas.bind("<Configure>", lambda e: task_canvas.itemconfigure(task_body_item, width=e.width))
        self.register_component_scroll_canvas(task_canvas)

        def render_tasks():
            active_view = state.get("todo_view", "pending")
            for child in task_body.winfo_children():
                child.destroy()
            pending_count = sum(not bool(task.get("done")) for task in tasks)
            completed_count = len(tasks) - pending_count
            tab_buttons["pending"].set_text(f"待办  {pending_count}")
            tab_buttons["completed"].set_text(f"已完成  {completed_count}")
            tab_buttons["pending"].set_selected(active_view == "pending")
            tab_buttons["completed"].set_selected(active_view == "completed")
            visible_tasks = [(i, task) for i, task in enumerate(tasks)
                             if bool(task.get("done")) == (active_view == "completed")]
            if not visible_tasks:
                tk.Label(task_body, text="暂无已完成任务" if active_view == "completed" else "暂无待办任务",
                         bg=PANEL_BG, fg=PALETTES[self.theme_name]["text_muted"],
                         font=("Microsoft YaHei UI", 8)).pack(anchor="w", padx=5, pady=6)
                return
            for task_index, task in visible_tasks:
                task_row = tk.Frame(task_body, bg=PANEL_BG)
                task_row.pack(fill="x", pady=1)
                checked = tk.BooleanVar(value=bool(task.get("done")))

                def toggle_task(i=task_index, value=checked):
                    tasks[i]["done"] = value.get()
                    self.persist_component_change()
                    render_tasks()

                PlannerCheck(self, task_row, checked, toggle_task).pack(side="left", padx=(2, 5), pady=2)
                color = PALETTES[self.theme_name]["text_muted"] if task.get("done") else PALETTES[self.theme_name]["text_secondary"]
                tk.Label(task_row, text=task.get("text", ""), bg=PANEL_BG, fg=color,
                         anchor="w", justify="left", wraplength=245,
                         font=("Microsoft YaHei UI", 8)).pack(side="left", fill="x", expand=True)
            task_canvas.after_idle(lambda: task_canvas.configure(scrollregion=task_canvas.bbox("all")))

        def show_view(key):
            state["todo_view"] = key
            self.persist_component_change()
            render_tasks()

        render_tasks()

    def build_calendar_component(self, body, component):
        offset = self.calendar_offsets.get(component.get("id"), 0)
        today = datetime.now().date()
        year, month = today.year, today.month + offset
        while month < 1:
            year, month = year - 1, month + 12
        while month > 12:
            year, month = year + 1, month - 12
        heading = tk.Frame(body, bg=PANEL_BG)
        heading.pack(fill="x", pady=(0, 3))
        SoftButton(self, heading, "‹", lambda: self.shift_calendar(component, -1),
                   style="secondary", width=28, height=21).pack(side="left")
        tk.Label(heading, text=f"{year}年 {month}月", bg=PANEL_BG,
                 fg=PALETTES[self.theme_name]["text_secondary"],
                 font=("Microsoft YaHei UI", 8, "bold")).pack(side="left", expand=True)
        SoftButton(self, heading, "›", lambda: self.shift_calendar(component, 1),
                   style="secondary", width=28, height=21).pack(side="right")
        grid = tk.Frame(body, bg=PANEL_BG)
        grid.pack(fill="both", expand=True)
        for col, day_name in enumerate(("一", "二", "三", "四", "五", "六", "日")):
            grid.grid_columnconfigure(col, weight=1, uniform="weekday")
            tk.Label(grid, text=day_name, bg=PANEL_BG, fg=PALETTES[self.theme_name]["text_muted"],
                     font=("Microsoft YaHei UI", 7)).grid(row=0, column=col, sticky="nsew")
        weeks = calendar.monthcalendar(year, month)
        for row, week in enumerate(weeks, start=1):
            for col, day in enumerate(week):
                current = bool(day and year == today.year and month == today.month and day == today.day)
                bg = PALETTES[self.theme_name]["accent_soft"] if current else PANEL_BG
                fg = PALETTES[self.theme_name]["accent"] if current else PALETTES[self.theme_name]["text_secondary"]
                tk.Label(grid, text=str(day) if day else "", bg=bg, fg=fg,
                         font=("Microsoft YaHei UI", 7, "bold" if current else "normal"),
                         padx=1, pady=1).grid(row=row, column=col, sticky="nsew", padx=1, pady=1)

    def shift_calendar(self, component, amount):
        component_id = component.get("id")
        self.calendar_offsets[component_id] = self.calendar_offsets.get(component_id, 0) + amount
        self.rebuild_component_zones()

    def build_reader_component(self, body, component, state):
        books = state.setdefault("books", [])
        if state.get("path") and not books:
            books.append({"path": state["path"], "name": Path(state["path"]).name,
                          "progress": 0.0, "top_line": 1})
        component_id = component.get("id", "reader")
        active_path = self.active_reader_paths.get(component_id)
        active_index = next((i for i, item in enumerate(books)
                             if item.get("path") == active_path), None)
        if active_index is None:
            self.active_reader_paths.pop(component_id, None)
            self.build_reader_shelf(body, component, state, books)
        else:
            self.build_reader_page(body, component, state, books, active_index)

    def add_reader_book(self, component, state, books):
        from tkinter import filedialog
        selected = filedialog.askopenfilename(
            parent=self.root, title="添加 TXT 到书架",
            filetypes=[("文本文件", "*.txt"), ("所有文件", "*.*")])
        if not selected:
            return
        book = next((item for item in books if item.get("path") == selected), None)
        if book is None:
            book = {"path": selected, "name": Path(selected).name,
                    "progress": 0.0, "top_line": 1, "last_read_at": ""}
            books.append(book)
        state["last_read_path"] = selected
        state["shelf_page"] = max(0, (len(books) - 1) // 8)
        self.persist_component_change()
        self.rebuild_component_zones()

    def build_reader_shelf(self, body, component, state, books):
        palette = PALETTES[self.theme_name]
        component_id = component.get("id", "reader")
        toolbar = tk.Frame(body, bg=PANEL_BG)
        toolbar.pack(fill="x", pady=(0, 3))
        tk.Label(toolbar, text=f"我的书架  ·  {len(books)} 本",
                 bg=PANEL_BG, fg=palette["text"], anchor="w",
                 font=("Microsoft YaHei UI", 8, "bold")).pack(side="left", fill="x", expand=True)
        SoftButton(self, toolbar, "＋ 添加 TXT",
                   lambda: self.add_reader_book(component, state, books),
                   style="secondary", width=82, height=22).pack(side="right")

        last_path = state.get("last_read_path")
        last_book = next((book for book in books if book.get("path") == last_path), None)
        if last_book:
            percent = int(float(last_book.get("progress", 0) or 0) * 100)
            recent = tk.Frame(body, bg=palette["accent_soft"],
                              highlightthickness=1, highlightbackground=palette["divider_muted"])
            recent.pack(fill="x", pady=(0, 4))
            recent_text = f"继续阅读  ·  {last_book.get('name', '未命名')}  ·  {percent}%"
            resume = SoftButton(self, recent, recent_text,
                                lambda b=last_book: self.open_reader_book(component, state, b),
                                style="secondary", height=30)
            resume.pack(fill="x", padx=3, pady=2)

        page_count = max(1, (len(books) + 7) // 8)
        page = min(max(0, int(state.get("shelf_page", 0))), page_count - 1)
        state["shelf_page"] = page
        start = page * 8
        page_books = books[start:start + 8]
        book_colors = ([palette["control"], palette["card"], palette["accent_soft"]]
                       if self.theme_name == "light" else
                       [palette["control"], palette["card"], "#302D25"])
        shelf = tk.Frame(body, bg=PANEL_BG)
        shelf.pack(fill="both", expand=True)
        for row_index in range(2):
            shelf_row = tk.Frame(shelf, bg=PANEL_BG)
            shelf_row.pack(fill="both", expand=True, pady=(0, 2))
            row = tk.Frame(shelf_row, bg=PANEL_BG)
            row.pack(fill="both", expand=True)
            for col in range(4):
                local_index = row_index * 4 + col
                book_index = start + local_index
                if local_index < len(page_books):
                    book = page_books[local_index]
                    surface = book_colors[(book_index + 1) % len(book_colors)]
                    card = tk.Frame(row, bg=surface, bd=0, highlightthickness=1,
                                    highlightbackground=palette["divider_muted"], cursor="hand2")
                    card.grid(row=0, column=col, sticky="nsew", padx=2, pady=1)
                    row.grid_columnconfigure(col, weight=1, uniform=f"shelf-{component_id}-{row_index}")
                    row.grid_rowconfigure(0, weight=1)
                    binding = tk.Frame(card, bg=palette["accent"], width=5)
                    binding.pack(side="left", fill="y")
                    cover = tk.Frame(card, bg=surface)
                    cover.pack(side="left", fill="both", expand=True, padx=(4, 3), pady=3)
                    name = book.get("name") or Path(book.get("path", "")).name or "未命名书籍"
                    title = tk.Label(cover, text=name[:28], bg=surface, fg=palette["text"],
                                     anchor="nw", justify="left", wraplength=90,
                                     font=(palette["font_family"], 7, "bold"))
                    title.pack(fill="both", expand=True, anchor="nw")
                    progress = max(0.0, min(1.0, float(book.get("progress", 0) or 0)))
                    last_read = str(book.get("last_read_at", ""))
                    if len(last_read) >= 10:
                        last_read = last_read[5:10]
                    progress_label = tk.Label(cover, text=f"{last_read + ' · ' if last_read else ''}读到 {int(progress * 100)}%",
                                              bg=surface, fg=palette["text_muted"], anchor="w",
                                              font=(palette["font_family"], 6))
                    progress_label.pack(fill="x", side="bottom")
                    for widget in (card, binding, cover, title, progress_label):
                        widget.bind("<Button-1>",
                                    lambda _e, b=book: self.open_reader_book(component, state, b))
                elif book_index == len(books):
                    card = tk.Frame(row, bg=palette["card"], bd=0, highlightthickness=1,
                                    highlightbackground=palette["divider_muted"], cursor="hand2")
                    card.grid(row=0, column=col, sticky="nsew", padx=2, pady=1)
                    row.grid_columnconfigure(col, weight=1, uniform=f"shelf-{component_id}-{row_index}")
                    row.grid_rowconfigure(0, weight=1)
                    add_label = tk.Label(card, text="＋\n添加一本书", bg=palette["card"],
                                         fg=palette["text_secondary"], justify="center",
                                         font=(palette["font_family"], 8))
                    add_label.pack(fill="both", expand=True)
                    action = lambda: self.add_reader_book(component, state, books)
                    card.bind("<Button-1>", lambda _e, fn=action: fn())
                    add_label.bind("<Button-1>", lambda _e, fn=action: fn())
                else:
                    row.grid_columnconfigure(col, weight=1, uniform=f"shelf-{component_id}-{row_index}")
            rail = tk.Frame(shelf_row, bg=palette["brass"] if self.theme_name == "dark" else palette["divider"],
                            height=2)
            rail.pack(side="bottom", fill="x", padx=1)

        if page_count > 1:
            nav = tk.Frame(body, bg=PANEL_BG)
            nav.pack(fill="x", pady=(2, 0))
            SoftButton(self, nav, "‹ 上一排书", lambda: self.change_reader_page(component, state, page - 1),
                       style="secondary", width=70, height=21).pack(side="left")
            tk.Label(nav, text=f"书架 {page + 1} / {page_count}", bg=PANEL_BG,
                     fg=palette["text_muted"], font=(palette["font_family"], 7)).pack(side="left", expand=True)
            SoftButton(self, nav, "下一排书 ›", lambda: self.change_reader_page(component, state, page + 1),
                       style="secondary", width=70, height=21).pack(side="right")

    def change_reader_page(self, component, state, page):
        state["shelf_page"] = max(0, page)
        self.persist_component_change()
        self.rebuild_component_zones()

    def open_reader_book(self, component, state, book):
        component_id = component.get("id", "reader")
        self.active_reader_paths[component_id] = book.get("path")
        state["last_read_path"] = book.get("path")
        book["last_read_at"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.persist_component_change()
        self.rebuild_component_zones()

    def return_to_reader_shelf(self, component):
        self.active_reader_paths.pop(component.get("id", "reader"), None)
        self.rebuild_component_zones()

    def build_reader_page(self, body, component, state, books, index):
        book = books[index]
        palette = PALETTES[self.theme_name]
        component_id = component.get("id", "reader")
        header = tk.Frame(body, bg=PANEL_BG)
        header.pack(fill="x", pady=(0, 3))
        SoftButton(self, header, "‹ 书架", lambda: self.return_to_reader_shelf(component),
                   style="secondary", width=54, height=22).pack(side="left")
        progress_text = tk.StringVar(value=f"{int(float(book.get('progress', 0) or 0) * 100)}%")
        tk.Label(header, text=book.get("name", "TXT 阅读"), bg=PANEL_BG, fg=palette["text"],
                 anchor="w", font=(palette["font_family"], 8, "bold")).pack(
                     side="left", fill="x", expand=True, padx=6)
        tk.Label(header, textvariable=progress_text, bg=PANEL_BG, fg=palette["text_muted"],
                 font=(palette["font_family"], 7)).pack(side="right")

        reader_shell = tk.Frame(body, bg=palette["window_list"],
                                highlightthickness=1, highlightbackground=palette["divider_muted"])
        reader_shell.pack(fill="both", expand=True)
        text = tk.Text(reader_shell, bg=palette["window_list"], fg=palette["text_secondary"],
                       insertbackground=palette["text"], selectbackground=palette["window_select"],
                       relief="flat", wrap="word", padx=9, pady=7,
                       font=(palette["font_family"], 9), spacing1=1, spacing3=2)
        text.pack(side="left", fill="both", expand=True)
        scrollbar = self.make_component_scrollbar(reader_shell, text.yview, width=10)
        scrollbar.pack(side="right", fill="y")

        try:
            raw = Path(book.get("path", "")).read_bytes()
            try:
                content = raw.decode("utf-8-sig")
            except UnicodeDecodeError:
                content = raw.decode("gb18030", errors="replace")
        except OSError as error:
            content = f"无法读取这本书：\n{error}\n\n请检查文件是否仍在原来的位置。"
        text.insert("1.0", content)
        text.configure(state="disabled", yscrollcommand=scrollbar.set)

        def track_position(first, _last):
            try:
                position = float(first)
                book["progress"] = position
                book["top_line"] = int(text.index("@1,1").split(".")[0])
                progress_text.set(f"{int(position * 100)}%")
                self.queue_reader_save(component_id)
            except (tk.TclError, ValueError):
                pass

        text.configure(yscrollcommand=lambda first, last: (scrollbar.set(first, last),
                                                             track_position(first, last)))
        try:
            initial_line = max(1, int(book.get("top_line", 1)))
        except (ValueError, TypeError):
            initial_line = 1
        text.after_idle(lambda: text.yview(f"{initial_line}.0"))

    def build_clipboard_component(self, body, component, state):
        bar = tk.Frame(body, bg=PANEL_BG)
        bar.pack(fill="x", pady=(0, 3))
        records = state.setdefault("records", [])
        tk.Label(bar, text="自动记录文本变化", bg=PANEL_BG,
                 fg=PALETTES[self.theme_name]["text_muted"], anchor="w",
                 font=("Microsoft YaHei UI", 7)).pack(side="left", fill="x", expand=True)

        def copy_selected():
            selection = listing.curselection()
            if selection:
                self.root.clipboard_clear()
                self.root.clipboard_append(records[selection[0]].get("text", ""))

        SoftButton(self, bar, "复制所选", copy_selected,
                   style="secondary", width=62, height=23).pack(side="right")
        listing_shell = tk.Frame(body, bg=PANEL_BG)
        listing_shell.pack(fill="both", expand=True)
        listing = tk.Listbox(listing_shell, bg=PALETTES[self.theme_name]["window_list"],
                             fg=PALETTES[self.theme_name]["text_secondary"],
                             selectbackground=PALETTES[self.theme_name]["window_select"],
                             relief="flat", font=("Microsoft YaHei UI", 7), height=5)
        listing.pack(side="left", fill="both", expand=True)
        listing_scroll = self.make_component_scrollbar(listing_shell, listing.yview)
        listing.configure(yscrollcommand=listing_scroll.set)
        listing_scroll.pack(side="right", fill="y")
        self.clipboard_listboxes.append((listing, records))
        self.fill_clipboard_list(listing, records)

    @staticmethod
    def fill_clipboard_list(listing, records):
        if not listing.winfo_exists():
            return
        listing.delete(0, "end")
        for record in records[:30]:
            value = " ".join(record.get("text", "").split())
            listing.insert("end", f"{record.get('time', '')}  {value[:100]}")

    def poll_clipboard(self):
        if not self.root.winfo_exists():
            return
        try:
            value = self.root.clipboard_get().strip()
        except tk.TclError:
            value = None
        if value is not None and value != self.last_clipboard_value:
            self.last_clipboard_value = value
            if value:
                component = next((item for item in self.components if item.get("type") == "clipboard"), None)
                if component is not None:
                    state = self.component_state(component)
                    records = state.setdefault("records", [])
                    clipped = value[:5000]
                    if not any(record.get("text") == clipped for record in records[:30]):
                        records.insert(0, {"text": clipped,
                                           "time": datetime.now().strftime("%H:%M:%S")})
                        del records[50:]
                        self.save_settings()
                        views = []
                        for listing, view_records in self.clipboard_listboxes:
                            try:
                                if listing.winfo_exists():
                                    views.append((listing, view_records))
                                    self.fill_clipboard_list(listing, view_records)
                            except tk.TclError:
                                continue
                        self.clipboard_listboxes = views
                        self.operation_status.set("剪贴板内容已自动记录")
        self.root.after(600, self.poll_clipboard)

    def build_report_component(self, body, component, state):
        today = datetime.now().strftime("%Y-%m-%d")
        reports = state.setdefault("reports", {})
        saved = reports.get(today, {})
        title = tk.Entry(body, bg=PALETTES[self.theme_name]["control"],
                         fg=PALETTES[self.theme_name]["text"], insertbackground=PALETTES[self.theme_name]["text"],
                         relief="flat", font=("Microsoft YaHei UI", 8))
        title.pack(fill="x", pady=(0, 3), ipady=3)
        title.insert(0, saved.get("title", ""))
        title.configure(validate="none")
        report_shell = tk.Frame(body, bg=PANEL_BG)
        report_shell.pack(fill="both", expand=True, pady=(0, 3))
        content = tk.Text(report_shell, bg=PALETTES[self.theme_name]["window_list"],
                          fg=PALETTES[self.theme_name]["text_secondary"],
                          insertbackground=PALETTES[self.theme_name]["text"],
                          relief="flat", wrap="word", font=("Microsoft YaHei UI", 8), height=4)
        content.pack(side="left", fill="both", expand=True)
        report_scroll = self.make_component_scrollbar(report_shell, content.yview)
        content.configure(yscrollcommand=report_scroll.set)
        report_scroll.pack(side="right", fill="y")
        content.insert("1.0", saved.get("body", ""))
        footer = tk.Frame(body, bg=PANEL_BG)
        footer.pack(fill="x")
        tk.Label(footer, text=today, bg=PANEL_BG, fg=PALETTES[self.theme_name]["text_muted"],
                 font=("Microsoft YaHei UI", 7)).pack(side="left")

        def save_report():
            reports[today] = {"title": title.get().strip()[:120],
                              "body": content.get("1.0", "end-1c")[:8000]}
            self.persist_component_change()
            self.operation_status.set(f"日报已保存：{today}")

        SoftButton(self, footer, "保存日报", save_report,
                   style="primary", width=64, height=23).pack(side="right")

    def apply_and_return(self):
        self.apply_layout()
        self.show_dashboard()

    def update_clock(self):
        if not self.root.winfo_exists():
            return
        now = datetime.now()
        self.clock_text.set(now.strftime("%H:%M  ·  %Y年%m月%d日"))
        right, bottom = self.bounds()
        self.operation_status.set(
            f"主工作区 {right-self.target['x']} × {bottom-self.target['y']}  ·  "
            + (f"副工作区 1 个" if self.side_zone_count == 1 else
               f"副区分割 {self.side_split_pct:g}% / {100-self.side_split_pct:g}%"))
        for zone in self.side_assignments:
            hwnd = self.side_assignments[zone]
            title = self.window_snapshots.get(hwnd, {}).get("title", "") if hwnd else ""
            label = f"副工作区 {zone} · {title[:24]}" if title else f"副工作区 {zone} · 点击选择窗口"
            self.zone_buttons[zone].set_text(label)
        self.root.after(1000, self.update_clock)

    def add_slider(self, title, variable, label_var, callback, parent=None):
        parent = parent or self.settings_controls
        row = tk.Frame(parent, bg=PANEL_BG)
        row.pack(fill="x", padx=9, pady=(0, 0))
        tk.Label(row, text=title, bg=PANEL_BG, fg=PALETTES[self.theme_name]["text"],
                 font=("Microsoft YaHei UI", 8)).pack(side="left")
        label_var.set(f"{variable.get():g}%")
        tk.Label(row, textvariable=label_var, bg=PANEL_BG, fg=PALETTES[self.theme_name]["text_secondary"],
                 font=("Microsoft YaHei UI", 8, "bold"), anchor="e").pack(side="right")
        limit = 84 if title == "宽度" else 80
        scale = PlannerSlider(self, parent, variable, 55, limit, callback)
        scale.pack(fill="x", padx=5, pady=(0, 1))

    def toggle_theme(self):
        self.set_theme("dark" if self.theme_name == "light" else "light")

    def set_theme(self, name):
        if name not in PALETTES:
            return
        self.theme_name = name
        set_palette_globals(name)
        self.apply_theme_to_widgets()
        self.save_settings()
        self.update_theme_buttons()

    def update_theme_buttons(self):
        for name, button in getattr(self, "quick_tiles", {}).items():
            if not button.winfo_exists():
                continue
            button.set_theme(self.theme_name)
            button.set_selected(name == self.quick_detail_section)
        theme_button = getattr(self, "quick_tiles", {}).get("theme")
        if theme_button:
            theme_button.icon = "☼" if self.theme_name == "light" else "☾"
            theme_button.set_text("亮色主题" if self.theme_name == "light" else "暗色主题")
            theme_button.redraw()

    def apply_theme_to_widgets(self):
        palette = PALETTES[self.theme_name]

        def recolor(widget):
            if isinstance(widget, SoftButton):
                widget.set_theme(self.theme_name)
            elif isinstance(widget, PlannerSlider):
                widget.set_theme(self.theme_name)
            elif isinstance(widget, PlannerCheck):
                widget.set_theme(self.theme_name)
            for option in ("bg", "fg", "activebackground", "activeforeground", "troughcolor",
                           "highlightbackground", "selectbackground", "selectforeground", "selectcolor",
                           "insertbackground"):
                try:
                    value = widget.cget(option)
                    role = COLOR_ROLE_BY_VALUE.get(str(value).casefold())
                    if role:
                        widget.configure(**{option: palette[role]})
                except (tk.TclError, TypeError):
                    pass
            try:
                current_font = widget.cget("font")
                font = tkfont.Font(root=widget, font=current_font)
                size = max(7, int(font.actual("size")))
                weight = font.actual("weight")
                widget.configure(font=(palette["font_family"], size, weight, "roman"))
            except (tk.TclError, TypeError, ValueError):
                pass
            if isinstance(widget, tk.Button):
                try:
                    widget.configure(highlightthickness=1,
                                     highlightbackground=palette["button_border"],
                                     highlightcolor=palette["text"])
                except tk.TclError:
                    pass
            if isinstance(widget, tk.Canvas):
                if not isinstance(widget, (SoftButton, PlannerSlider, PlannerCheck)):
                    for item in widget.find_all():
                        for option in ("fill", "outline"):
                            try:
                                value = widget.itemcget(item, option)
                                role = COLOR_ROLE_BY_VALUE.get(str(value).casefold())
                                if role:
                                    widget.itemconfigure(item, **{option: palette[role]})
                            except tk.TclError:
                                pass
                if getattr(widget, "_planner_handle_canvas", False):
                    self.draw_handle(widget, widget._planner_handle_axis,
                                     widget.winfo_width(), widget.winfo_height())
            for child in widget.winfo_children():
                recolor(child)

        for window in self.root.winfo_children():
            recolor(window)
        for line_id in self.guide_lines.values():
            self.drag_guide._planner_guide_canvas.itemconfigure(line_id, fill=DIVIDER)
        self.draw_panel(self.right._planner_canvas, "right")
        self.draw_panel(self.bottom._planner_canvas, "bottom")
        self.update_theme_buttons()

    def make_panel(self, kind):
        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.configure(bg=PANEL_BG)
        canvas = tk.Canvas(win, bg=PANEL_BG, highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True)
        canvas.bind("<Configure>", lambda _e, c=canvas, k=kind: self.draw_panel(c, k))
        if kind == "right":
            canvas.bind("<Button-1>", self.on_right_click)
        win._planner_canvas = canvas
        return win

    def make_handle(self, axis):
        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        try:
            win.attributes("-transparentcolor", HANDLE_KEY)
        except tk.TclError:
            pass
        win.configure(bg=HANDLE_KEY)
        size = (18, 40) if axis == "width" else ((100, 6) if axis == "split" else (40, 18))
        canvas = tk.Canvas(win, width=size[0], height=size[1], bg=HANDLE_KEY,
                           highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True)
        win._planner_handle_canvas = canvas
        canvas._planner_handle_canvas = True
        canvas._planner_handle_axis = axis
        self.draw_handle(canvas, axis, *size)
        for widget in (win, canvas):
            widget.bind("<ButtonPress-1>", lambda event, a=axis: self.start_drag(a, event))
            widget.configure(cursor="size_we" if axis == "width" else "size_ns")
        return win

    def make_drag_guide(self):
        win = tk.Toplevel(self.root)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        try:
            win.attributes("-transparentcolor", HANDLE_KEY)
        except tk.TclError:
            pass
        win.configure(bg=HANDLE_KEY)
        canvas = tk.Canvas(win, bg=HANDLE_KEY, highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True)
        self.guide_lines = {
            "width": canvas.create_line(0, 0, 0, 0, fill=DIVIDER, width=1, state="hidden"),
            "height": canvas.create_line(0, 0, 0, 0, fill=DIVIDER, width=1, state="hidden"),
            "split": canvas.create_line(0, 0, 0, 0, fill=DIVIDER, width=1, state="hidden"),
        }
        win._planner_guide_canvas = canvas
        win.withdraw()
        return win

    def draw_handle(self, canvas, axis, width, height):
        canvas.delete("all")
        if axis == "split":
            return
        palette = PALETTES[self.theme_name]
        silver, dot = palette["handle"], palette["handle_dot"]
        outline = palette["handle_outline"]
        if axis == "width":
            x0, x1 = 3, width - 3
            canvas.create_oval(x0, 2, x1, 14, fill=silver, outline=outline, width=1)
            canvas.create_rectangle(x0, 8, x1, height - 8, fill=silver, outline=silver)
            canvas.create_oval(x0, height - 14, x1, height - 2,
                               fill=silver, outline=outline, width=1)
            for y in (height / 2 - 3, height / 2, height / 2 + 3):
                canvas.create_oval(width / 2 - .8, y - .8, width / 2 + .8, y + .8,
                                   fill=dot, outline=dot)
        else:
            y0, y1 = 3, height - 3
            canvas.create_oval(2, y0, 14, y1, fill=silver, outline=outline, width=1)
            canvas.create_rectangle(8, y0, width - 8, y1, fill=silver, outline=silver)
            canvas.create_oval(width - 14, y0, width - 2, y1,
                               fill=silver, outline=outline, width=1)
            for x in (width / 2 - 3, width / 2, width / 2 + 3):
                canvas.create_oval(x - .8, height / 2 - .8, x + .8, height / 2 + .8,
                                   fill=dot, outline=dot)

    @staticmethod
    def make_clickthrough(window):
        hwnd = ctypes.windll.user32.GetAncestor(window.winfo_id(), 2)
        get_style = ctypes.windll.user32.GetWindowLongPtrW
        set_style = ctypes.windll.user32.SetWindowLongPtrW
        get_style.restype = ctypes.c_ssize_t
        get_style.argtypes = [wintypes.HWND, ctypes.c_int]
        set_style.restype = ctypes.c_ssize_t
        set_style.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
        exstyle = get_style(hwnd, -20)
        set_style(hwnd, -20, exstyle | 0x00000020 | 0x00080000 | 0x08000000)

    def draw_panel(self, canvas, kind):
        w, h = canvas.winfo_width(), canvas.winfo_height()
        palette = PALETTES[self.theme_name]
        if kind == "right":
            if not hasattr(self, "right_border_line_id"):
                self.right_shadow_id = canvas.create_polygon(
                    0, 0, 0, 0, 0, 0, 0, 0,
                    fill="#1A1A1A", stipple="gray25", outline="", state="hidden")
                self.right_grid_ids = [
                    canvas.create_line(0, 0, 0, 0, fill=palette["grid"], width=1, state="hidden")
                    for _ in range(13)
                ]
                self.right_border_line_id = canvas.create_line(0, 0, 0, 0,
                                                               fill=DIVIDER, width=2)
                self.right_split_line_id = canvas.create_line(0, 0, 0, 0,
                                                              fill=DIVIDER, width=2)
                self.right_zone_label_ids = {}
            _right, bottom = self.bounds()
            main_h = max(0, min(h, bottom - self.target["y"]))
            split_y = int(main_h * self.side_split_pct / 100)
            horizon_y = int(main_h * .58)
            grid_points = []
            for index in range(7):
                end_x = w * index / 6
                grid_points.append((self.right_grid_ids[index], w / 2, horizon_y, end_x, main_h))
            for index, fraction in enumerate((.18, .32, .48, .65, .83, 1.0), start=7):
                y = horizon_y + (main_h - horizon_y) * fraction * fraction
                grid_points.append((self.right_grid_ids[index], 0, y, w, y))
            for item, x1, y1, x2, y2 in grid_points:
                canvas.coords(item, x1, y1, x2, y2)
                canvas.itemconfigure(item, fill=palette["grid"], state="hidden")
            shadow_w = min(w, 360)
            canvas.coords(self.right_shadow_id,
                          0, main_h * .68, shadow_w * .38, main_h * .68,
                          shadow_w, main_h * .08, shadow_w * .72, main_h * .08)
            canvas.itemconfigure(self.right_shadow_id,
                                 state="normal" if self.theme_name == "dark" else "hidden")
            canvas.tag_lower(self.right_shadow_id)
            canvas.coords(self.right_border_line_id, 0, 0, 0, main_h)
            canvas.coords(self.right_split_line_id, 0, split_y, w, split_y)
            canvas.itemconfigure(self.right_border_line_id, fill=DIVIDER)
            canvas.itemconfigure(self.right_split_line_id, fill=DIVIDER,
                                 state="normal" if self.side_zone_count == 2 else "hidden")
            zone_ranges = ([(1, 0, main_h)] if self.side_zone_count == 1 else
                           [(1, 0, split_y), (2, split_y, main_h)])
            for zone, y0, y1 in zone_ranges:
                labels = self.right_zone_label_ids.get(zone)
                if not self.side_assignments[zone] and labels is None:
                    zone_accent = palette["text_secondary"]
                    labels = (
                        canvas.create_text(0, 0, text=f"副工作区 {zone}", fill=zone_accent,
                                           font=(palette["font_family"], 10, "bold", "roman")),
                        canvas.create_text(0, 0, text="点击选择已打开的应用或网页窗口",
                                           fill=PALETTES[self.theme_name]["text_muted"],
                                           font=(palette["font_family"], 8)),
                    )
                    self.right_zone_label_ids[zone] = labels
                elif self.side_assignments[zone] and labels is not None:
                    for item in labels:
                        canvas.delete(item)
                    self.right_zone_label_ids.pop(zone, None)
                    continue
                if labels:
                    center = (y0 + y1) / 2
                    canvas.coords(labels[0], w / 2, center - 9)
                    canvas.coords(labels[1], w / 2, center + 12)
                    canvas.itemconfigure(labels[0], font=(palette["font_family"], 10, "bold", "roman"))
                    canvas.itemconfigure(labels[1], font=(palette["font_family"], 8))
            for zone in set(self.right_zone_label_ids) - set(self.side_assignments):
                for item in self.right_zone_label_ids.pop(zone):
                    canvas.delete(item)
        else:
            main_width = max(0, min(w, self.bounds()[0] - self.target["x"]))
            if not hasattr(self, "bottom_top_line_id"):
                self.bottom_top_line_id = canvas.create_line(0, 0, 0, 0, fill=DIVIDER_MUTED, width=1)
                self.bottom_line_ids = []
                self.settings_window_item = canvas.create_window(
                    0, 0, window=self.settings_panel, width=1, height=1)
            count = max(1, len(self.components))
            while len(self.bottom_line_ids) < count - 1:
                self.bottom_line_ids.append(canvas.create_line(0, 0, 0, 0, fill=DIVIDER, width=2))
            while len(self.bottom_line_ids) > count - 1:
                canvas.delete(self.bottom_line_ids.pop())
            canvas.coords(self.bottom_top_line_id, 0, 0, main_width, 0)
            canvas.itemconfigure(self.bottom_top_line_id, fill=DIVIDER_MUTED)
            cell_width = main_width / count
            for index, item in enumerate(self.component_window_items[:count]):
                x = int(round(index * cell_width))
                next_x = int(round((index + 1) * cell_width))
                canvas.coords(item, x, 1)
                canvas.itemconfigure(item, width=max(1, next_x - x - (1 if index < count - 1 else 0)),
                                     height=max(1, h - 1))
            for index, item in enumerate(self.bottom_line_ids, start=1):
                x = round(index * cell_width)
                canvas.coords(item, x, 0, x, h)
                canvas.itemconfigure(item, fill=DIVIDER)
            gap_width = max(1, w - main_width)
            canvas.coords(self.settings_window_item, main_width + gap_width / 2, h / 2)
            canvas.itemconfigure(self.settings_window_item, width=gap_width, height=h)

    def bounds(self):
        m = self.target
        right = m["x"] + int(m["width"] * self.width_pct / 100)
        bottom = m["y"] + int(m["height"] * self.height_pct / 100)
        return right, bottom

    def side_bounds(self):
        m = self.target
        right, bottom = self.bounds()
        if self.side_zone_count == 1:
            return {1: (right, m["y"], m["x"] + m["width"], bottom)}
        split_y = m["y"] + int((bottom - m["y"]) * self.side_split_pct / 100)
        return {1: (right, m["y"], m["x"] + m["width"], split_y),
                2: (right, split_y, m["x"] + m["width"], bottom)}

    def position_panels(self):
        if not self.appbars_registered:
            self.register_appbars()
        m = self.target
        right, bottom = self.bounds()
        right_rect = self.set_appbar(self.right, ABE_RIGHT,
                                     (right, m["y"], m["x"] + m["width"], m["y"] + m["height"]))
        bottom_rect = self.set_appbar(self.bottom, ABE_BOTTOM,
                                      (m["x"], bottom, m["x"] + m["width"], m["y"] + m["height"]))
        self.place_native(self.right, right_rect)
        self.place_native(self.bottom, bottom_rect)
        self.right.deiconify()
        self.bottom.deiconify()
        self.right.lift()
        self.bottom.lift()
        self.right.lower(self.bottom)
        self.position_corner()
        self.place_assigned_windows()
        self.position_handles()
        self.raise_handles()

    def preview_panels(self):
        """Preview only the planner overlays; move application windows on release."""
        m = self.target
        right, bottom = self.bounds()
        self.right.geometry(f"{m['x'] + m['width'] - right}x{m['height']}+{right}+{m['y']}")
        # The bottom appbar reserves the full edge; the right panel masks its corner.
        self.bottom.geometry(f"{m['width']}x{m['y'] + m['height'] - bottom}+{m['x']}+{bottom}")
        self.position_corner()
        self.position_handles()

    def position_handles(self):
        m = self.target
        right, bottom = self.bounds()
        main_height = bottom - m["y"]
        main_width = right - m["x"]
        self.set_handle_geometry(
            self.right_handle, right - 18, m["y"] + main_height // 2 - 20, 18, 40)
        self.set_handle_geometry(
            self.bottom_handle, m["x"] + main_width // 2 - 20, bottom - 9, 40, 18)
        split_y = self.side_bounds()[1][3]
        side_width = m["x"] + m["width"] - right
        if self.side_zone_count == 2:
            self.set_handle_geometry(self.split_handle, right, split_y - 3, side_width, 6)
        else:
            self.split_handle.withdraw()

    @staticmethod
    def set_handle_geometry(window, x, y, width, height):
        if not window.winfo_viewable():
            window.deiconify()
            window.update_idletasks()
        hwnd = ctypes.windll.user32.GetAncestor(window.winfo_id(), 2)
        rect = RECT()
        if ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect)) and (
                rect.left, rect.top, rect.right, rect.bottom
        ) == (x, y, x + width, y + height):
            return
        ctypes.windll.user32.SetWindowPos(
            hwnd, HWND_TOPMOST, x, y, width, height, SWP_NOACTIVATE | SWP_SHOWWINDOW)

    def raise_handles(self):
        for handle in (self.right_handle, self.bottom_handle, self.split_handle):
            if handle.winfo_viewable():
                handle.lift()

    def position_corner(self):
        if not hasattr(self, "settings_window_item"):
            return
        canvas = self.bottom._planner_canvas
        w, h = canvas.winfo_width(), canvas.winfo_height()
        main_width = max(0, min(w, self.bounds()[0] - self.target["x"]))
        gap_width = max(1, w - main_width)
        canvas.coords(self.settings_window_item, main_width + gap_width / 2, h / 2)
        canvas.itemconfigure(self.settings_window_item, width=gap_width, height=h)

    def appbar_data(self, window, edge, rect):
        window.update_idletasks()
        hwnd = ctypes.windll.user32.GetAncestor(window.winfo_id(), 2)
        data = APPBARDATA()
        data.cbSize = ctypes.sizeof(APPBARDATA)
        data.hWnd = hwnd
        data.uCallbackMessage = WM_APP + 20
        data.uEdge = edge
        data.rc = RECT(*rect)
        data.lParam = 0
        return data

    def register_appbars(self):
        if self.appbars_registered:
            return
        for window, edge in ((self.right, ABE_RIGHT), (self.bottom, ABE_BOTTOM)):
            window.deiconify()
            data = self.appbar_data(window, edge, (0, 0, 0, 0))
            ctypes.windll.shell32.SHAppBarMessage(ABM_NEW, ctypes.byref(data))
        self.appbars_registered = True

    def set_appbar(self, window, edge, rect):
        data = self.appbar_data(window, edge, rect)
        ctypes.windll.shell32.SHAppBarMessage(ABM_QUERYPOS, ctypes.byref(data))
        ctypes.windll.shell32.SHAppBarMessage(ABM_SETPOS, ctypes.byref(data))
        return (data.rc.left, data.rc.top, data.rc.right, data.rc.bottom)

    @staticmethod
    def place_native(window, rect):
        left, top, right, bottom = rect
        hwnd = ctypes.windll.user32.GetAncestor(window.winfo_id(), 2)
        ctypes.windll.user32.SetWindowPos(hwnd, HWND_TOPMOST, left, top, right-left, bottom-top,
                                          SWP_NOACTIVATE | SWP_SHOWWINDOW)

    def on_width(self, value):
        self.width_pct = max(55.0, min(84.0, float(value)))
        self.width_label.set(f"{self.width_pct:g}%")
        self.update_drag_guide("width")
        right, bottom = self.bounds()
        if self.drag_axis is None:
            self.status.set(f"预览 · 主区 {right-self.target['x']} × {bottom-self.target['y']}，松手后应用")

    def on_height(self, value):
        self.height_pct = max(55.0, min(80.0, float(value)))
        self.height_label.set(f"{self.height_pct:g}%")
        self.update_drag_guide("height")
        right, bottom = self.bounds()
        if self.drag_axis is None:
            self.status.set(f"预览 · 主区 {right-self.target['x']} × {bottom-self.target['y']}，松手后应用")

    def on_split(self, value):
        self.side_split_pct = max(20.0, min(80.0, float(value)))
        self.split_label.set(f"{self.side_split_pct:g}%")
        self.update_drag_guide("split")
        if self.drag_axis is None:
            self.status.set(f"预览 · 副工作区 1 / 2：{self.side_split_pct:g}% / {100-self.side_split_pct:g}%")

    def update_drag_guide(self, axis):
        self.preview_active = True
        guide = self.drag_guide
        first_show = not guide.winfo_viewable()
        if first_show:
            guide.deiconify()
            guide.update_idletasks()
            m = self.target
            hwnd = ctypes.windll.user32.GetAncestor(guide.winfo_id(), 2)
            ctypes.windll.user32.SetWindowPos(
                hwnd, HWND_TOPMOST, m["x"], m["y"], m["width"], m["height"],
                SWP_NOACTIVATE | SWP_SHOWWINDOW)
        canvas = guide._planner_guide_canvas
        line_id = self.guide_lines[axis]
        if self.active_guide_line and self.active_guide_line != line_id:
            canvas.itemconfigure(self.active_guide_line, state="hidden")
        self.active_guide_line = line_id
        m = self.target
        right, bottom = self.bounds()
        if axis == "width":
            canvas.coords(line_id, right - m["x"], 0, right - m["x"], bottom - m["y"])
        elif axis == "height":
            canvas.coords(line_id, 0, bottom - m["y"], right - m["x"], bottom - m["y"])
        else:
            split_y = m["y"] + int((bottom - m["y"]) * self.side_split_pct / 100)
            canvas.coords(line_id, right - m["x"], split_y - m["y"],
                          m["width"], split_y - m["y"])
        canvas.itemconfigure(line_id, state="normal")
        self.position_handles()
        if first_show:
            self.raise_handles()

    def hide_drag_guide(self):
        if self.drag_guide.winfo_viewable():
            self.drag_guide.withdraw()
        self.preview_active = False

    def commit_preview(self):
        self.apply_layout()
        self.hide_drag_guide()

    def start_drag(self, axis, event=None):
        if self.drag_axis:
            return
        self.drag_axis = axis
        self.drag_point = None
        point = POINT()
        if ctypes.windll.user32.GetCursorPos(ctypes.byref(point)):
            if axis == "width":
                self.drag_offset = point.x - self.bounds()[0]
            elif axis == "height":
                self.drag_offset = point.y - self.bounds()[1]
            else:
                self.drag_offset = point.y - self.side_bounds()[1][3]
        self.update_drag_guide(axis)
        self.status.set("拖动边界中 · 松开后应用")
        self.drag_poll_id = self.root.after(8, self.poll_drag)

    def poll_drag(self):
        self.drag_poll_id = None
        if not self.drag_axis:
            return
        if not (ctypes.windll.user32.GetAsyncKeyState(VK_LBUTTON) & 0x8000):
            self.end_drag(None)
            return
        point = POINT()
        if ctypes.windll.user32.GetCursorPos(ctypes.byref(point)):
            self.apply_drag_point(point.x, point.y)
        self.drag_poll_id = self.root.after(8, self.poll_drag)

    def apply_drag_point(self, x, y):
        if not self.drag_axis or self.drag_point == (x, y):
            return
        self.drag_point = (x, y)
        m = self.target
        if self.drag_axis == "width":
            value = round(max(55.0, min(84.0,
                                        (x - self.drag_offset - m["x"]) * 100.0 / m["width"])), 2)
            self.width_var.set(value)
            self.on_width(value)
        elif self.drag_axis == "height":
            value = round(max(55.0, min(80.0,
                                        (y - self.drag_offset - m["y"]) * 100.0 / m["height"])), 2)
            self.height_var.set(value)
            self.on_height(value)
        else:
            right, bottom = self.bounds()
            usable = max(1, bottom - m["y"])
            split = round(max(20.0, min(80.0,
                                        (y - self.drag_offset - m["y"]) * 100.0 / usable)), 2)
            self.split_var.set(split)
            self.on_split(split)

    def end_drag(self, _event):
        if not self.drag_axis:
            return
        if self.drag_poll_id is not None:
            try:
                self.root.after_cancel(self.drag_poll_id)
            except tk.TclError:
                pass
            self.drag_poll_id = None
        point = POINT()
        if ctypes.windll.user32.GetCursorPos(ctypes.byref(point)):
            self.apply_drag_point(point.x, point.y)
        self.commit_preview()
        self.drag_axis = None
        self.drag_point = None
        self.drag_offset = 0

    def on_right_click(self, event):
        right, bottom = self.bounds()
        if self.side_zone_count == 1:
            self.open_zone_picker(1)
            return
        split_y = self.target["y"] + int((bottom - self.target["y"]) * self.side_split_pct / 100)
        zone = 1 if event.y < split_y - self.target["y"] else 2
        self.open_zone_picker(zone)

    def enumerate_open_windows(self):
        u = ctypes.windll.user32
        items = []
        enum_type = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)
        u.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        u.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        u.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        u.IsWindowVisible.argtypes = [wintypes.HWND]
        u.GetClassNameW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]

        def visit(hwnd, _):
            if not u.IsWindowVisible(hwnd):
                return True
            length = u.GetWindowTextLengthW(hwnd)
            if length <= 0:
                return True
            title = ctypes.create_unicode_buffer(length + 1)
            u.GetWindowTextW(hwnd, title, length + 1)
            class_name = ctypes.create_unicode_buffer(128)
            u.GetClassNameW(hwnd, class_name, len(class_name))
            pid = wintypes.DWORD()
            u.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            exstyle = u.GetWindowLongPtrW(hwnd, -20)
            if (pid.value == os.getpid() or title.value in
                    ("tk", "屏幕规划器", "Program Manager", "Microsoft Text Input Application") or
                    exstyle & WS_EX_TOOLWINDOW):
                return True
            items.append((int(hwnd), title.value, class_name.value))
            return True

        callback = enum_type(visit)
        u.EnumWindows(callback, 0)
        eligible = [(hwnd, title) for hwnd, title, class_name in items
                    if class_name not in ("ApplicationFrameWindow", "Windows.UI.Core.CoreWindow")]
        return sorted(eligible, key=lambda item: item[1].casefold())

    def open_zone_picker(self, zone):
        windows = self.enumerate_open_windows()
        dialog = tk.Toplevel(self.root)
        dialog.title(f"选择副工作区 {zone} 的窗口")
        dialog.configure(bg=PANEL_BG)
        dialog.resizable(True, True)
        dialog.attributes("-topmost", True)
        dialog.geometry("480x360+720+300")
        palette = PALETTES[self.theme_name]
        tk.Label(dialog, text=f"放入副工作区 {zone} · 选择一个已打开的应用或浏览器窗口",
                 bg=PANEL_BG, fg=PALETTES[self.theme_name]["text"], anchor="w",
                 font=(palette["font_family"], 9, "bold", "roman")).pack(fill="x", padx=12, pady=(12, 7))
        listing = tk.Listbox(dialog, bg=PALETTES[self.theme_name]["window_list"],
                             fg=PALETTES[self.theme_name]["text"],
                             selectbackground=PALETTES[self.theme_name]["window_select"],
                             relief="flat", font=(palette["font_family"], 9), activestyle="dotbox")
        listing.pack(fill="both", expand=True, padx=12, pady=4)
        for hwnd, title in windows:
            listing.insert("end", title)
        message = "未检测到可停靠窗口。请先打开浏览器或桌面应用。" if not windows else \
                  "浏览器按当前窗口放入；Windows 商店应用暂不支持独立停靠。"
        tk.Label(dialog, text=message, bg=PANEL_BG, fg=PALETTES[self.theme_name]["text_muted"], anchor="w",
                 font=(palette["font_family"], 8)).pack(fill="x", padx=12, pady=4)
        actions = tk.Frame(dialog, bg=PANEL_BG)
        actions.pack(fill="x", padx=12, pady=(4, 12))

        def accept(_event=None):
            selection = listing.curselection()
            if not selection:
                return
            self.assign_window(zone, windows[selection[0]])
            dialog.destroy()

        SoftButton(self, actions, "放入区域", accept, style="primary", width=100, height=30
                   ).pack(side="right", padx=(6, 0))
        SoftButton(self, actions, "取消", dialog.destroy, style="secondary", width=72, height=30
                   ).pack(side="right")
        listing.bind("<Double-Button-1>", accept)
        dialog.transient(self.bottom)
        listing.focus_set()

    def assign_window(self, zone, selected, activate=True):
        hwnd, title = selected
        u = ctypes.windll.user32
        if not u.IsWindow(hwnd):
            return False
        previous = self.side_assignments.get(zone)
        if hwnd not in self.window_snapshots:
            rect = RECT()
            u.GetWindowRect(hwnd, ctypes.byref(rect))
            get_style = u.GetWindowLongPtrW
            get_style.restype = ctypes.c_ssize_t
            get_style.argtypes = [wintypes.HWND, ctypes.c_int]
            self.window_snapshots[hwnd] = {
                "rect": (rect.left, rect.top, rect.right, rect.bottom),
                "maximized": bool(u.IsZoomed(hwnd)),
                "minimized": bool(u.IsIconic(hwnd)),
                "style": get_style(hwnd, -16),
                "exstyle": get_style(hwnd, -20),
                "title": title,
            }
            # Keep the standard maximize action from escaping the assigned pane.
            set_style = u.SetWindowLongPtrW
            set_style.restype = ctypes.c_ssize_t
            set_style.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
            set_style(hwnd, -16, self.window_snapshots[hwnd]["style"] & ~WS_MAXIMIZEBOX)
            u.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0,
                           0x0001 | 0x0002 | SWP_NOACTIVATE | SWP_FRAMECHANGED)
        target_rect = self.side_bounds()[zone]
        left, top, right, bottom = target_rect
        target_width, target_height = right-left, bottom-top
        u.ShowWindow(hwnd, SW_RESTORE)
        self.constrain_window_to_zone(hwnd, target_rect, center=True)
        actual_rect = RECT()
        u.GetWindowRect(hwnd, ctypes.byref(actual_rect))
        actual_width = actual_rect.right - actual_rect.left
        actual_height = actual_rect.bottom - actual_rect.top
        target_width, target_height = right-left, bottom-top
        if actual_width > target_width + 12 or actual_height > target_height + 12:
            self.restore_window(hwnd)
            self.place_assigned_windows()
            self.status.set(f"窗口最小尺寸 {actual_width} × {actual_height}，区域当前 {target_width} × {target_height}")
            self.operation_status.set(f"副工作区 {zone} 放不下该窗口，请扩大分区或选更小窗口")
            if activate:
                from tkinter import messagebox
                messagebox.showwarning(
                    "窗口空间不足",
                    f"{title} 的最小窗口尺寸约为 {actual_width} × {actual_height} 像素，\n"
                    f"副工作区 {zone} 当前为 {target_width} × {target_height} 像素。\n\n"
                    "请拖动分隔线或主区边界留出足够空间，再选择该窗口。")
            return False
        # Moving the same window between panes must not restore it between moves.
        for other_zone, assigned in self.side_assignments.items():
            if assigned == hwnd and other_zone != zone:
                self.side_assignments[other_zone] = None
        if previous and previous != hwnd:
            self.restore_window(previous)
        self.side_assignments[zone] = hwnd
        self.place_assigned_windows()
        if activate:
            u.SetForegroundWindow(hwnd)
        self.draw_panel(self.right._planner_canvas, "right")
        self.position_handles()
        self.raise_handles()
        self.refresh_operation_dashboard()
        self.save_settings()
        self.root.after_idle(lambda h=hwnd: self.raise_window_over_panel(h))
        return True

    def place_assigned_windows(self):
        u = ctypes.windll.user32
        for zone, rect in self.side_bounds().items():
            hwnd = self.side_assignments.get(zone)
            if not hwnd or not u.IsWindow(hwnd) or u.IsIconic(hwnd):
                continue
            self.constrain_window_to_zone(hwnd, rect)

    def visual_frame_metrics(self, hwnd):
        """Return the visible DWM frame and its invisible resize-border insets."""
        u = ctypes.windll.user32
        outer = RECT()
        u.GetWindowRect(hwnd, ctypes.byref(outer))
        visible = RECT()
        try:
            get_frame = ctypes.windll.dwmapi.DwmGetWindowAttribute
            get_frame.restype = ctypes.c_long
            get_frame.argtypes = [wintypes.HWND, wintypes.DWORD,
                                  ctypes.POINTER(RECT), wintypes.DWORD]
            result = get_frame(hwnd, DWMWA_EXTENDED_FRAME_BOUNDS,
                               ctypes.byref(visible), ctypes.sizeof(visible))
        except (AttributeError, OSError, TypeError):
            result = -1
        if result != 0 or visible.right <= visible.left or visible.bottom <= visible.top:
            visible = RECT(outer.left, outer.top, outer.right, outer.bottom)
        insets = (
            max(0, visible.left - outer.left),
            max(0, visible.top - outer.top),
            max(0, outer.right - visible.right),
            max(0, outer.bottom - visible.bottom),
        )
        return outer, visible, insets

    def fill_window_visual_bounds(self, hwnd, zone_rect):
        """Align the visible frame to the pane edges, compensating DWM's hidden borders."""
        if not ctypes.windll.user32.IsWindow(hwnd):
            return
        _outer, _visible, (inset_left, inset_top, inset_right, inset_bottom) = self.visual_frame_metrics(hwnd)
        left, top, right, bottom = zone_rect
        outer_left = left - inset_left
        outer_top = top - inset_top
        outer_width = max(1, right - left + inset_left + inset_right)
        outer_height = max(1, bottom - top + inset_top + inset_bottom)
        ctypes.windll.user32.SetWindowPos(
            hwnd, HWND_TOPMOST, outer_left, outer_top, outer_width, outer_height,
            SWP_NOACTIVATE | SWP_SHOWWINDOW | SWP_FRAMECHANGED)

    def constrain_window_to_zone(self, hwnd, zone_rect, center=False):
        """Keep the app's visible frame inside its pane while preserving its size."""
        u = ctypes.windll.user32
        if not u.IsWindow(hwnd) or u.IsIconic(hwnd):
            return
        if u.IsZoomed(hwnd):
            u.ShowWindow(hwnd, SW_RESTORE)
        outer, visible, insets = self.visual_frame_metrics(hwnd)
        inset_left, inset_top, inset_right, inset_bottom = insets
        zone_left, zone_top, zone_right, zone_bottom = zone_rect
        zone_width = max(1, zone_right - zone_left)
        zone_height = max(1, zone_bottom - zone_top)
        visible_width = min(max(1, visible.right - visible.left), zone_width)
        visible_height = min(max(1, visible.bottom - visible.top), zone_height)
        if center:
            visible_left = zone_left + (zone_width - visible_width) // 2
            visible_top = zone_top + (zone_height - visible_height) // 2
        else:
            visible_left = max(zone_left, min(visible.left, zone_right - visible_width))
            visible_top = max(zone_top, min(visible.top, zone_bottom - visible_height))
        outer_left = visible_left - inset_left
        outer_top = visible_top - inset_top
        outer_width = visible_width + inset_left + inset_right
        outer_height = visible_height + inset_top + inset_bottom
        if (outer_left, outer_top, outer_width, outer_height) != (
                outer.left, outer.top, outer.right - outer.left, outer.bottom - outer.top):
            u.SetWindowPos(hwnd, HWND_TOPMOST, outer_left, outer_top, outer_width, outer_height,
                           SWP_NOACTIVATE | SWP_SHOWWINDOW | SWP_FRAMECHANGED)

    def is_above_panel(self, hwnd):
        u = ctypes.windll.user32
        panel = u.GetAncestor(self.right.winfo_id(), 2)
        current = u.GetTopWindow(None)
        for _ in range(512):
            if not current:
                break
            if int(current) == int(hwnd):
                return True
            if int(current) == int(panel):
                return False
            current = u.GetWindow(current, 2)  # GW_HWNDNEXT
        return False

    def raise_window_over_panel(self, hwnd):
        u = ctypes.windll.user32
        if not hwnd or not u.IsWindow(hwnd) or self.is_above_panel(hwnd):
            return
        u.SetWindowPos(hwnd, HWND_TOPMOST, 0, 0, 0, 0,
                       0x0001 | 0x0002 | SWP_NOACTIVATE | SWP_SHOWWINDOW)

    def keep_windows_in_zones(self):
        if not self.root.winfo_exists():
            return
        if not self.preview_active:
            u = ctypes.windll.user32
            for zone, rect in self.side_bounds().items():
                hwnd = self.side_assignments.get(zone)
                if not hwnd:
                    continue
                if not u.IsWindow(hwnd):
                    self.side_assignments[zone] = None
                    continue
                self.constrain_window_to_zone(hwnd, rect)
                if not u.IsIconic(hwnd) and not self.is_above_panel(hwnd):
                    self.raise_window_over_panel(hwnd)
            self.raise_handles()
        self.root.after(350, self.keep_windows_in_zones)

    def restore_saved_assignments(self):
        for saved in self.saved_assignments:
            try:
                zone = int(saved.get("zone"))
                hwnd = int(saved.get("hwnd"))
                title = str(saved.get("title", ""))
                if zone not in self.side_assignments:
                    continue
                available = self.enumerate_open_windows()
                available_hwnds = {h: t for h, t in available}
                if available_hwnds.get(hwnd) != title:
                    hwnd = next((h for h, t in available if t == title), 0)
                if hwnd and ctypes.windll.user32.IsWindow(hwnd):
                    self.assign_window(zone, (hwnd, title or "已打开窗口"), activate=False)
            except Exception:
                continue
        self.save_settings()

    def refresh_operation_dashboard(self):
        if not hasattr(self, "zone_buttons"):
            return
        for zone in self.side_assignments:
            hwnd = self.side_assignments[zone]
            title = self.window_snapshots.get(hwnd, {}).get("title", "") if hwnd else ""
            self.zone_buttons[zone].set_text(
                f"副工作区 {zone} · {title[:24]}" if title else f"副工作区 {zone} · 选择窗口")

    def restore_window(self, hwnd):
        snapshot = self.window_snapshots.pop(hwnd, None)
        u = ctypes.windll.user32
        if not snapshot or not u.IsWindow(hwnd):
            return
        set_style = u.SetWindowLongPtrW
        set_style.restype = ctypes.c_ssize_t
        set_style.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_ssize_t]
        set_style(hwnd, -16, snapshot["style"])
        left, top, right, bottom = snapshot["rect"]
        insert_after = HWND_TOPMOST if snapshot["exstyle"] & WS_EX_TOPMOST else HWND_NOTOPMOST
        u.ShowWindow(hwnd, SW_RESTORE)
        u.SetWindowPos(hwnd, insert_after, left, top, right-left, bottom-top,
                       SWP_NOACTIVATE | SWP_SHOWWINDOW | SWP_FRAMECHANGED)
        if snapshot["maximized"]:
            u.ShowWindow(hwnd, SW_MAXIMIZE)
        elif snapshot["minimized"]:
            u.ShowWindow(hwnd, SW_MINIMIZE)

    def fill_zone(self, zone):
        hwnd = self.side_assignments.get(zone)
        if hwnd:
            rect = self.side_bounds()[zone]
            left, top, right, bottom = rect
            u = ctypes.windll.user32
            if u.IsZoomed(hwnd) or u.IsIconic(hwnd):
                u.ShowWindow(hwnd, SW_RESTORE)
            self.fill_window_visual_bounds(hwnd, rect)
            self.place_assigned_windows()
            try:
                self.status.set(f"副工作区 {zone} 已铺满自身区域")
            except Exception:
                pass

    def clear_zone(self, zone):
        hwnd = self.side_assignments.get(zone)
        if hwnd:
            self.restore_window(hwnd)
        self.side_assignments[zone] = None
        self.draw_panel(self.right._planner_canvas, "right")
        self.refresh_operation_dashboard()
        self.save_settings()

    def apply_work_area_only(self):
        try:
            self.position_panels()
        except Exception as exc:
            self.status.set(f"设置工作区失败：{exc}")

    def apply_layout(self):
        icon_snapshot = self.icons.capture() if self.target["primary"] else None
        self.position_panels()
        self.save_settings()
        self.sync_monitor_children()
        right, bottom = self.bounds()
        self.status.set(f"已应用到 {self.target['device']} · 主区 {right-self.target['x']} × {bottom-self.target['y']}")
        if icon_snapshot:
            self.root.after(350, lambda: self.icons.restore_monitor_ownership(icon_snapshot))
            self.root.after(1100, lambda: self.icons.restore_monitor_ownership(icon_snapshot))

    def restore_work_area(self):
        try:
            icon_snapshot = self.icons.capture() if self.target["primary"] else None
            self.remove_appbars()
            if self.target["primary"]:
                set_work_area(self.original_work_area)
            self.right.withdraw()
            self.bottom.withdraw()
            self.right_handle.withdraw()
            self.bottom_handle.withdraw()
            self.status.set("Windows 工作区已恢复；拖动边界后可再次应用。")
            if icon_snapshot:
                self.root.after(350, lambda: self.icons.restore_monitor_ownership(icon_snapshot))
        except Exception as exc:
            self.status.set(f"恢复失败：{exc}")

    def close(self):
        try:
            if self.shutdown_reason == "selection":
                try:
                    current = json.loads(settings_path().read_text(encoding="utf-8"))
                    self.selected_monitors = current.get("selected_monitors", [])
                except (OSError, ValueError, TypeError):
                    pass
            self.flush_reader_saves()
            if self.shutdown_reason != "selection":
                try:
                    coordinator_path = settings_path()
                    coordinator_data = json.loads(coordinator_path.read_text(encoding="utf-8"))
                    coordinator_data["selected_monitors"] = []
                    coordinator_path.write_text(
                        json.dumps(coordinator_data, ensure_ascii=False, indent=2), encoding="utf-8")
                except (OSError, ValueError, TypeError):
                    pass
            for hwnd in list(self.window_snapshots):
                self.restore_window(hwnd)
            self.remove_appbars()
            if self.target["primary"]:
                set_work_area(self.original_work_area)
            self.icons.restore_style()
        except Exception:
            pass
        self.root.destroy()
        if self.mutex_handle:
            try:
                ctypes.windll.kernel32.CloseHandle(self.mutex_handle)
            except Exception:
                pass
            self.mutex_handle = None

    def remove_appbars(self):
        if not self.appbars_registered:
            return
        for window in (self.right, self.bottom):
            try:
                data = self.appbar_data(window, 0, (0, 0, 0, 0))
                ctypes.windll.shell32.SHAppBarMessage(ABM_REMOVE, ctypes.byref(data))
            except Exception:
                pass
        self.appbars_registered = False

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    try:
        import argparse
        parser = argparse.ArgumentParser(add_help=False)
        parser.add_argument("--monitor")
        parser.add_argument("--parent-pid", type=int)
        args, _unknown = parser.parse_known_args()
        app = ScreenPlanner(target_device=args.monitor, parent_pid=args.parent_pid)
        app.run()
    except Exception as error:
        if isinstance(error, ScreenAlreadyManaged):
            sys.exit(0)
        try:
            tk.Tk().withdraw()
            from tkinter import messagebox
            messagebox.showerror("屏幕规划器无法启动", str(error))
        except Exception:
            print(error, file=sys.stderr)
