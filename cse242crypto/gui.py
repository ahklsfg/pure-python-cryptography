"""Tk desktop interface for the CSE242 local file workflow."""

from pathlib import Path
import os
from queue import Empty, Queue
from threading import Thread
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from . import filetool

__all__ = ["main"]

_BACKGROUND = "#e8edf1"
_PANEL = "#f8fafb"
_INK = "#142a34"
_MUTED = "#465d66"
_ACCENT = "#265b53"


def _default_key_directory():
    """Return a writable, stable location for this user's key set."""
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA", Path.home() / "AppData" / "Local"))
    else:
        base = Path(os.environ.get("XDG_DATA_HOME", Path.home() / ".local" / "share"))
    return base / "CSE242Crypto" / "keys"


class FileApp:
    def __init__(self, root):
        self.root = root
        self.file = tk.StringVar()
        self.keys = tk.StringVar(value=str(_default_key_directory()))
        self.status = tk.StringVar(value="Choose a file to begin.")
        self.events = Queue()
        self.buttons = []

        root.title("CSE242 File Protection")
        root.minsize(640, 500)
        root.configure(background=_BACKGROUND)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(1, weight=1)

        header = tk.Frame(root, bg=_ACCENT, padx=28, pady=22)
        header.grid(row=0, column=0, sticky="ew")
        tk.Label(header, text="File Protection", font=("TkDefaultFont", 23, "bold"),
                 bg=_ACCENT, fg="white").pack(anchor="w")
        tk.Label(header, text="CSE242 Cryptography", font=("TkDefaultFont", 10),
                 bg=_ACCENT, fg="#d9efea").pack(anchor="w", pady=(3, 0))

        panel = tk.Frame(root, bg=_PANEL, padx=22, pady=20)
        panel.grid(row=1, column=0, sticky="nsew", padx=20, pady=16)
        panel.columnconfigure(0, weight=1)
        panel.rowconfigure(5, weight=1)
        self._field(panel, 0, "Local file", self.file, self._browse_file)
        self._field(panel, 2, "Key directory", self.keys, self._browse_keys)

        actions = tk.Frame(panel, bg=_PANEL)
        actions.grid(row=4, column=0, columnspan=2, sticky="ew", pady=(12, 16))
        for label, command in (("Protect", "protect"), ("Verify", "verify"),
                               ("Decrypt", "decrypt"), ("Generate keys", "keygen")):
            button = ttk.Button(actions, text=label, command=lambda name=command: self._start(name))
            button.pack(side="left", padx=(0, 8))
            self.buttons.append(button)

        self.results = tk.Text(panel, height=7, width=60, wrap="word", bg="white",
                               fg=_INK, padx=12, pady=10, relief="flat",
                               font=("TkFixedFont", 10), state="disabled")
        self.results.grid(row=5, column=0, columnspan=2, sticky="nsew")
        tk.Label(panel, textvariable=self.status, bg=_PANEL, fg=_MUTED, anchor="w").grid(
            row=6, column=0, columnspan=2, sticky="ew", pady=(10, 0)
        )
        self.root.after(100, self._poll)

    @staticmethod
    def _field(panel, row, label, variable, command):
        tk.Label(panel, text=label, bg=_PANEL, fg=_INK, anchor="w",
                 font=("TkDefaultFont", 10, "bold")).grid(row=row, column=0, sticky="w")
        ttk.Entry(panel, textvariable=variable).grid(
            row=row + 1, column=0, sticky="ew", padx=(0, 8), pady=(4, 10)
        )
        ttk.Button(panel, text="Browse…", command=command).grid(row=row + 1, column=1, sticky="ew")

    def _browse_file(self):
        chosen = filedialog.askopenfilename(parent=self.root)
        if chosen:
            self.file.set(chosen)

    def _browse_keys(self):
        chosen = filedialog.askdirectory(parent=self.root)
        if chosen:
            self.keys.set(chosen)

    def _start(self, operation):
        name, key_directory = self.file.get().strip(), self.keys.get().strip()
        if not key_directory or (operation != "keygen" and not name):
            self.status.set("Select a file and key directory for this operation.")
            return
        path, keys = Path(name), Path(key_directory)
        force = False
        if operation == "protect":
            outputs = [path.with_name(path.name + suffix) for suffix in (".enc", ".hmac", ".sig")]
        elif operation == "decrypt" and path.suffix == ".enc":
            outputs = [path.with_suffix(".dec")]
        else:
            outputs = []
        if any(output.exists() or output.is_symlink() for output in outputs):
            force = messagebox.askyesno("Replace existing outputs?", "Replace the existing files?",
                                        parent=self.root)
            if not force:
                return
        for button in self.buttons:
            button.state(["disabled"])
        self.status.set("Working…")
        self._show("")
        Thread(target=self._run, args=(operation, path, keys, force), daemon=True).start()

    def _run(self, operation, path, keys, force):
        try:
            if operation == "protect":
                output = filetool.protect(path, keys, force=force,
                                          progress=lambda item: self.events.put(("progress", item)))
                result = (f"SHA-256: {output.digest.hex()}\n"
                          f"HMAC: {output.tag.hex()}\n"
                          f"{output.size} bytes · {output.signature_size}-byte signature\n\n"
                          + "\n".join(str(item) for item in output.paths))
            elif operation == "verify":
                outcome = filetool.verify(path, keys)
                result = "\n".join(
                    f"{label}: {'OK' if valid else 'FAIL'}"
                    for label, valid in (("HMAC", outcome.hmac_ok), ("RSA signature", outcome.signature_ok),
                                         ("Encrypted copy", outcome.ciphertext_ok))
                )
                self.events.put(("done" if outcome.ok else "failed", result))
                return
            elif operation == "decrypt":
                result = f"Recovered file\n{filetool.decrypt(path, keys, force=force)}"
            else:
                result = "Keys generated." if filetool.keygen(keys) else "Existing keys validated."
        except (OSError, ValueError) as error:
            self.events.put(("failed", str(error)))
        else:
            self.events.put(("done", result))

    def _show(self, message):
        self.results.configure(state="normal")
        self.results.delete("1.0", "end")
        self.results.insert("1.0", message)
        self.results.configure(state="disabled")

    def _poll(self):
        try:
            while True:
                kind, text = self.events.get_nowait()
                if kind == "progress":
                    self.status.set(text)
                else:
                    self._show(text)
                    self.status.set("Completed." if kind == "done" else "Operation failed.")
                    for button in self.buttons:
                        button.state(["!disabled"])
        except Empty:
            self.root.after(100, self._poll)


def main():
    """Launch the desktop application."""
    root = tk.Tk()
    FileApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
