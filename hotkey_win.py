"""Native Windows global hotkey (Ctrl+Alt+D) and window foreground helper."""

from __future__ import annotations

import ctypes
import ctypes.wintypes
import sys

from PySide6.QtCore import QAbstractNativeEventFilter, QObject, Qt, Signal

WM_HOTKEY = 0x0312
MOD_ALT = 0x0001
MOD_CONTROL = 0x0002
MOD_NOREPEAT = 0x4000
VK_D = 0x44
HOTKEY_ID = 0xD1C0


class _HotkeyEventFilter(QAbstractNativeEventFilter):
    def __init__(self, hotkey_id: int, callback) -> None:
        super().__init__()
        self._hotkey_id = hotkey_id
        self._callback = callback

    def nativeEventFilter(self, eventType, message):
        if eventType in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            try:
                msg = ctypes.wintypes.MSG.from_address(int(message))
                if msg.message == WM_HOTKEY and msg.wParam == self._hotkey_id:
                    self._callback()
                    return True, 0
            except Exception:
                pass
        return False, 0


class GlobalHotkeyManager(QObject):
    """Registers/unregisters Ctrl+Alt+D globally on Windows via user32."""

    triggered = Signal()

    def __init__(self, app) -> None:
        super().__init__(app)
        self._app = app
        self._registered = False
        self._filter = _HotkeyEventFilter(HOTKEY_ID, self.triggered.emit)

    @property
    def is_registered(self) -> bool:
        return self._registered

    def register(self) -> bool:
        if sys.platform != "win32":
            return False
        if self._registered:
            return True
        ok = bool(
            ctypes.windll.user32.RegisterHotKey(
                None,
                HOTKEY_ID,
                MOD_CONTROL | MOD_ALT | MOD_NOREPEAT,
                VK_D,
            )
        )
        if ok:
            self._app.installNativeEventFilter(self._filter)
            self._registered = True
        return ok

    def unregister(self) -> None:
        if sys.platform != "win32" or not self._registered:
            return
        try:
            self._app.removeNativeEventFilter(self._filter)
            ctypes.windll.user32.UnregisterHotKey(None, HOTKEY_ID)
        except Exception:
            pass
        self._registered = False


def bring_to_front(window) -> None:
    """Reliably restore and focus a PySide6 window on Windows."""
    if window.isMinimized():
        window.showNormal()
    else:
        window.show()

    # Briefly toggle WindowStaysOnTopHint so Windows grants foreground focus
    was_top = bool(window.windowFlags() & Qt.WindowStaysOnTopHint)
    if not was_top:
        window.setWindowFlag(Qt.WindowStaysOnTopHint, True)
        window.show()
        window.setWindowFlag(Qt.WindowStaysOnTopHint, False)
        window.show()

    window.raise_()
    window.activateWindow()
