"""Main window: owns the profile store and switches between screens."""

import argparse
import os
import sys
import tkinter as tk
from tkinter import messagebox

from . import APP_NAME, __version__
from . import themes
from .storage import ProfileStore
from .ui import make_fonts


class App:
    def __init__(self, root, store):
        self.root = root
        self.store = store
        self.user_id = None
        self.scene = None
        root.title(f"{APP_NAME} - Typing Tutor")
        root.geometry("1180x820")
        root.minsize(980, 720)
        self.fonts = make_fonts(root)
        self._set_icon()
        root.bind("<Key>", self._on_key)
        root.protocol("WM_DELETE_WINDOW", self.quit)
        if store.load_warning:
            root.after(300, lambda: messagebox.showwarning(APP_NAME, store.load_warning))

    def _set_icon(self):
        assets = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
        try:
            if sys.platform.startswith("win"):
                self.root.iconbitmap(default=os.path.join(assets, "sparklekeys.ico"))
            else:
                self._icon = tk.PhotoImage(file=os.path.join(assets, "sparklekeys.png"))
                self.root.iconphoto(True, self._icon)
        except (tk.TclError, OSError):
            pass  # an icon is nice to have, never worth crashing over

    # ----- current player --------------------------------------------------
    @property
    def user(self):
        return self.store.get(self.user_id) if self.user_id else None

    @property
    def theme(self):
        u = self.user
        return themes.get(u["theme"] if u else "unicorn")

    def login(self, uid):
        self.user_id = uid
        self.store.set_last_user(uid)
        self.show("home")

    def logout(self):
        self.user_id = None
        self.show("profiles")

    # ----- screens ---------------------------------------------------------
    def show(self, name, **kwargs):
        from .scenes import SCENES
        if self.scene is not None:
            self.scene.close()
        self.scene = SCENES[name](self, **kwargs)
        self.scene.pack(fill="both", expand=True)
        self.scene.focus_set()

    def _on_key(self, event):
        if self.scene is not None:
            self.scene.on_key(event)

    def quit(self):
        try:
            self.store.save()
        finally:
            self.root.destroy()


def main(argv=None):
    parser = argparse.ArgumentParser(prog="sparklekeys", description=f"{APP_NAME} typing tutor")
    parser.add_argument("--data-dir", help="folder to keep player save files in")
    parser.add_argument("--version", action="version", version=f"{APP_NAME} {__version__}")
    args = parser.parse_args(argv)
    root = tk.Tk()
    app = App(root, ProfileStore(args.data_dir))
    app.show("profiles")
    root.mainloop()


if __name__ == "__main__":
    main()
