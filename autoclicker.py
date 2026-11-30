"""AutoClicker - simple GUI auto clicker (tkinter + pynput)."""
from __future__ import annotations

import tkinter as tk
from tkinter import messagebox, ttk

from pynput import keyboard, mouse

from clicker_core import MIN_INTERVAL, ClickWorker

APP_TITLE = "AutoClicker"
HOTKEYS = ["F6", "F7", "F8", "F9", "F10"]
BUTTONS = {
    "Left": mouse.Button.left,
    "Right": mouse.Button.right,
    "Middle": mouse.Button.middle,
}


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(APP_TITLE)
        self.resizable(False, False)
        self.attributes("-topmost", True)

        self.mouse = mouse.Controller()
        self.worker: ClickWorker | None = None
        self.hotkey_listener: keyboard.GlobalHotKeys | None = None

        self._build_ui()
        self._bind_hotkey()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(100, self._refresh_status)

    # ---------- UI ----------
    def _build_ui(self) -> None:
        pad = {"padx": 10, "pady": 4}
        frame = ttk.Frame(self, padding=12)
        frame.grid()

        self.interval_var = tk.StringVar(value="100")
        self.jitter_var = tk.StringVar(value="0")
        self.limit_var = tk.StringVar(value="0")
        self.button_var = tk.StringVar(value="Left")
        self.double_var = tk.BooleanVar(value=False)
        self.hotkey_var = tk.StringVar(value="F6")
        self.status_var = tk.StringVar(value="Stopped")

        rows = [
            ("Interval, ms:", ttk.Spinbox(frame, from_=10, to=3_600_000, width=10,
                                          textvariable=self.interval_var)),
            ("Random jitter, %:", ttk.Spinbox(frame, from_=0, to=100, width=10,
                                              textvariable=self.jitter_var)),
            ("Click count (0 = ∞):", ttk.Spinbox(frame, from_=0, to=10_000_000, width=10,
                                                 textvariable=self.limit_var)),
            ("Mouse button:", ttk.Combobox(frame, values=list(BUTTONS), width=10,
                                           textvariable=self.button_var, state="readonly")),
            ("Hotkey:", ttk.Combobox(frame, values=HOTKEYS, width=10,
                                     textvariable=self.hotkey_var, state="readonly")),
        ]
        for i, (label, widget) in enumerate(rows):
            ttk.Label(frame, text=label).grid(row=i, column=0, sticky="w", **pad)
            widget.grid(row=i, column=1, sticky="e", **pad)
        rows[-1][1].bind("<<ComboboxSelected>>", lambda _e: self._bind_hotkey())

        ttk.Checkbutton(frame, text="Double click", variable=self.double_var).grid(
            row=len(rows), column=0, columnspan=2, sticky="w", **pad)

        self.toggle_btn = ttk.Button(frame, text="Start", command=self.toggle)
        self.toggle_btn.grid(row=len(rows) + 1, column=0, columnspan=2, sticky="ew", **pad)

        ttk.Label(frame, textvariable=self.status_var, font=("Segoe UI", 10, "bold")).grid(
            row=len(rows) + 2, column=0, columnspan=2, **pad)

    # ---------- Hotkey ----------
    def _bind_hotkey(self) -> None:
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        key = f"<{self.hotkey_var.get().lower()}>"
        # Callback arrives from another thread - schedule execution on the Tk main thread
        self.hotkey_listener = keyboard.GlobalHotKeys({key: lambda: self.after(0, self.toggle)})
        self.hotkey_listener.start()

    # ---------- Logic ----------
    def _read_settings(self) -> dict:
        try:
            interval_ms = float(self.interval_var.get().replace(",", "."))
            jitter = float(self.jitter_var.get().replace(",", ".")) / 100
            limit = int(self.limit_var.get())
        except ValueError:
            raise ValueError("All numeric fields must contain valid numbers.")
        if interval_ms / 1000 < MIN_INTERVAL:
            raise ValueError("Minimum interval is 10 ms.")
        if not 0 <= jitter <= 1:
            raise ValueError("Jitter must be between 0 and 100 %.")
        if limit < 0:
            raise ValueError("Click count cannot be negative.")
        return {"interval": interval_ms / 1000, "jitter": jitter, "max_clicks": limit}

    def _click(self) -> None:
        button = BUTTONS[self.button_var.get()]
        self.mouse.click(button, 2 if self.double_var.get() else 1)

    def toggle(self) -> None:
        if self.worker and self.worker.is_running:
            self.stop()
        else:
            self.start()

    def start(self) -> None:
        try:
            settings = self._read_settings()
        except ValueError as err:
            messagebox.showerror(APP_TITLE, str(err))
            return
        self.worker = ClickWorker(self._click, on_finish=lambda: self.after(0, self.stop), **settings)
        self.worker.start()
        self.toggle_btn.config(text="Stop")

    def stop(self) -> None:
        if self.worker:
            self.worker.stop()
        self.toggle_btn.config(text="Start")

    def _refresh_status(self) -> None:
        if self.worker and self.worker.is_running:
            self.status_var.set(f"Running · clicks: {self.worker.clicks}")
        else:
            clicks = self.worker.clicks if self.worker else 0
            self.status_var.set(f"Stopped · clicks: {clicks}" if clicks else "Stopped")
        self.after(100, self._refresh_status)

    def _on_close(self) -> None:
        self.stop()
        if self.hotkey_listener:
            self.hotkey_listener.stop()
        self.destroy()


def main() -> None:
    App().mainloop()


if __name__ == "__main__":
    main()