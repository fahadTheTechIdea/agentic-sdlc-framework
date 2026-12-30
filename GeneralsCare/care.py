"""Local Windows settings editor. Python 3.12."""
import ctypes
from gettext import gettext as _
from hashlib import sha256
import os
from pathlib import Path
import re
import tempfile
import tkinter as tk
from tkinter import ttk, messagebox
import winreg

TITLES = ("Generals", "Zero Hour")
LIGHT = {"AntiAliasing": "0", "HeatEffects": "no", "UseShadowVolumes": "no"}


def locate(game):
    buf = ctypes.create_unicode_buffer(260)
    if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf):
        raise ValueError(_("Documents unavailable"))
    title = "Command and Conquer Generals" + (" Zero Hour" if game == TITLES[1] else "")
    path = Path(buf.value) / (title + " Data") / "Options.ini"
    key = "SOFTWARE\\Electronic Arts\\EA Games\\" + (title if game == TITLES[1] else game)
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key, 0,
                        winreg.KEY_READ | winreg.KEY_WOW64_32KEY) as handle:
        folder = Path(winreg.QueryValueEx(handle, "InstallPath")[0])
    if not folder.is_absolute() or len(folder.drive) != 2:
        raise ValueError(_("Expected local installation"))
    for name in ("Generals.exe", "Game.dat"):
        if not (folder / name).is_file():
            raise ValueError(_("Verify files in Steam. Missing ") + name)
    return path, folder


def read(path):
    if path.resolve(strict=True) != path or path.is_symlink() or path.is_junction():
        raise ValueError(_("Redirected path blocked"))
    if not path.is_file() or path.stat().st_nlink != 1:
        raise ValueError(_("Expected a regular file without hard links"))
    with path.open("rb") as stream:
        data = stream.read(65537)
    if not data or len(data) > 65536 or b"\0" in data:
        raise ValueError(_("Invalid settings file"))
    return data


def edit(data, size=None, light=False):
    changes = []
    for key, value in {"Resolution": size, **(LIGHT if light else {})}.items():
        matches = list(re.finditer(rb"(?im)^[ \t]*" + key.encode() +
                                   rb"[ \t]*=[ \t]*([^\r\n]*?)[ \t]*\r?$", data))
        if len(matches) != 1:
            raise ValueError(_("Missing or duplicate key — ") + key)
        match = matches[0]
        old = match[1].decode("ascii")
        if key == "Resolution":
            current = old
            if not all(re.fullmatch(r"\d{3,5} +\d{3,5}", x) for x in (old, value or old)):
                raise ValueError(_("Invalid resolution"))
        elif not re.fullmatch(r"(?i)yes|no|\d+", old):
            raise ValueError(_("Unexpected setting — ") + key)
        if value and old != value:
            changes.append(f"{key}    {old}  →  {value}")
            data = data[:match.start(1)] + value.encode() + data[match.end(1):]
    return current, data, changes


def backup(path):
    copies = list(path.parent.glob("Options.ini.care-*.bak"))
    if len(copies) > 1:
        raise ValueError(_("Multiple backups. Review the folder manually."))
    return copies[0] if copies else None


def name_for(path, before, after):
    return path.with_name(f"Options.ini.care-{sha256(before).hexdigest()}-{sha256(after).hexdigest()}.bak")


def commit(path, before, after, undo=False):
    if before == after or read(path) != before:
        raise ValueError(_("No change or stale preview. Refresh first."))
    copy = backup(path)
    if undo:
        if copy != name_for(path, after, before) or read(copy) != after:
            raise ValueError(_("Settings or backup changed. Undo blocked."))
    elif copy:
        raise ValueError(_("Backup already exists"))
    with tempfile.TemporaryDirectory(dir=path.parent) as staging:
        temp = Path(staging) / "pending.ini"
        temp.write_bytes(after)
        if read(temp) != after or read(path) != before:
            raise ValueError(_("File changed while preparing save"))
        if not undo:
            copy = name_for(path, before, after)
            with copy.open("xb") as out:
                out.write(before)
        if read(copy) != (after if undo else before) or read(path) != before:
            raise ValueError(_("Verification failed"))
        os.replace(temp, path)
    if undo and read(path) == after and read(copy) == after:
        copy.unlink()


def window(root):
    root.title(_("Generals Care"))
    root.configure(bg="#112c35", padx=24, pady=20)
    root.resizable(False, False)

    def label(text, color="#edf6f6"):
        item = tk.Label(root, text=text, fg=color, bg="#112c35", font=("Segoe UI", 11),
                        justify="left", anchor="w", wraplength=510)
        item.pack(fill="x", pady=6)
        return item

    def choice(values):
        item = ttk.Combobox(root, values=values, state="readonly", width=48)
        item.current(0)
        item.pack(fill="x", pady=6)
        return item

    label(_("GENERALS CARE    /    LOCAL SETTINGS"), "#80dfbc")
    game = choice(TITLES)
    status = label("")
    user = ctypes.windll.user32
    desktop = f"{user.GetSystemMetrics(0)} {user.GetSystemMetrics(1)}"
    label(_("Display resolution"), "#80dfbc")
    size = choice(list(dict.fromkeys([_("Keep current"), desktop, "1920 1200",
                                       "1920 1080", "1280 800", "1280 720", "1024 768"])))
    light = tk.BooleanVar()
    check = ttk.Checkbutton(root, variable=light, text=_("Disable anti-aliasing, heat effects and shadow volumes"))
    check.pack(fill="x", pady=8)
    preview = label("", "#f9db96")
    label(_("Close the game and wait for sync. One backup per game stays beside Options.ini until undo. OneDrive may sync both files."))
    state = {}

    def refresh(event=None):
        state.clear()
        action.config(state="disabled", text=_("Save changes…"))
        status.config(text="")
        try:
            path, folder = locate(game.get())
            data = read(path)
            current, result, changes = edit(data, size.get() if size.current() else None, light.get())
            status.config(text=f"{folder}\n{path}\n\n" + _("Current   ") + current + _("     •     Desktop   ") + desktop)
            copy = backup(path)
            if copy:
                result = read(copy)
                if copy != name_for(path, result, data):
                    raise ValueError(_("Settings or backup changed. Review manually before restoring."))
                changes = [_("Restore entire backup. Previous resolution   ") + edit(result)[0]]
                action.config(text=_("Undo…"))
            preview.config(text="\n".join(changes) or _("No changes selected."))
            if changes:
                state.update(path=path, before=data, after=result, undo=bool(copy))
                action.config(state="normal")
        except (ValueError, OSError) as exc:
            preview.config(text=str(exc))

    def reset(event=None):
        size.current(0)
        light.set(False)
        refresh()

    def confirm():
        if not messagebox.askyesno(game.get(), str(state["path"]) + "\n\n" + preview.cget("text"), default="no"):
            return
        try:
            commit(**state)
            messagebox.showinfo(game.get(), _("Settings saved."))
        except (ValueError, OSError) as exc:
            messagebox.showerror(game.get(), str(exc))
        reset()

    action = ttk.Button(root, command=confirm)
    action.pack(side="right")
    ttk.Button(root, text=_("Refresh"), command=refresh).pack(side="left")
    game.bind("<<ComboboxSelected>>", reset)
    size.bind("<<ComboboxSelected>>", refresh)
    check.config(command=refresh)
    refresh()


if __name__ == "__main__":
    ctypes.windll.user32.SetProcessDPIAware()
    app = tk.Tk()
    window(app)
    app.mainloop()
