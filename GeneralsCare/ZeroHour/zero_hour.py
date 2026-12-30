"""Zero Hour settings repair. All writes require confirmation in the UI."""
import ctypes
from gettext import gettext as _
from pathlib import Path
import re
import sys
import tkinter as tk
from tkinter import messagebox, ttk

sys.path.append(str(Path(__file__).resolve().parents[1]))
import care


def prepare(data, size=None, light=False):
    """Repair one missing or malformed entry before normal settings edits."""
    if not re.search(rb"(?im)^[ \t]*(?:StaticGameLOD|AntiAliasing|HeatEffects)[ \t]*=", data):
        raise ValueError(_("Unrecognized Zero Hour settings."))
    if data.startswith(b"\xef\xbb\xbf") or re.search(rb"\r(?!\n)", data):
        raise ValueError(_("Unsupported encoding or line endings."))
    matches = list(re.finditer(rb"(?im)^[ \t]*Resolution\b([^\r\n]*)", data))
    if len(matches) > 1:
        raise ValueError(_("Duplicate resolution entries. Review Options.ini manually."))
    if matches and re.fullmatch(rb"[ \t]*=[ \t]*\d{3,5} +\d{3,5}[ \t]*", matches[0][1]):
        return care.edit(data, size, light)
    issue = _("Invalid") if matches else _("Missing")
    if not size:
        return issue, data, [_("Select a resolution to repair this entry.")]
    if not re.fullmatch(r"\d{3,5} \d{3,5}", size):
        raise ValueError(_("Invalid display size."))
    line = b"Resolution = " + size.encode("ascii")
    if matches:
        match = matches[0]
        if not re.fullmatch(rb"[ \t]*=[^;#=\r\n]*", match[1]):
            raise ValueError(_("Ambiguous resolution line. Review Options.ini manually."))
        data = data[:match.start()] + line + data[match.end():]
    else:
        newline = b"\r\n" if b"\r\n" in data else b"\n"
        data += (b"" if data.endswith(b"\n") else newline) + line + newline
    result, changes = care.edit(data, size, light)[1:]
    if len(result) > 65536:
        raise ValueError(_("Repaired settings exceed the file size limit."))
    return issue, result, [f"Resolution    {issue}  →  {size}", *changes]


def archive(path, before, saved):
    copy = care.backup(path)
    if copy != care.name_for(path, saved, before) or care.read(copy) != saved or care.read(path) != before:
        raise ValueError(_("Backup or settings changed. Scan again."))
    target = copy.with_name(copy.name.replace(".care-", ".saved-"))
    if target.exists():
        raise ValueError(_("This archive already exists. Move it to a private folder first."))
    copy.rename(target)  # Windows refuses to replace an existing destination.
    return target


def build(root):
    bg, panel, mint, ink = "#101c26", "#1a2b39", "#72e1bd", "#ecf3f6"
    root.title(_("Zero Hour  /  Repair desk"))
    root.configure(bg=bg, padx=24, pady=18)
    root.columnconfigure(0, weight=1)
    root.resizable(False, False)

    def line(row, text="", color=ink, font=("Segoe UI", 10), surface=bg):
        w = tk.Label(root, text=text, font=font, bg=surface, fg=color, anchor="w",
                     justify="left", wraplength=540, padx=12, pady=6)
        w.grid(row=row, column=0, sticky="ew")
        return w

    line(0, _("GENERALS     /     LOCAL REPAIR"), mint, ("Segoe UI", 10, "bold"))
    line(1, "Zero Hour", ink, ("Segoe UI", 24, "bold"))
    health = line(2, color=mint, surface=panel)
    display = line(3, surface=panel, font=("Segoe UI", 12, "bold"))
    paths = line(4, color="#c0cfda", surface=panel, font=("Segoe UI", 9))
    line(5, _("Resolution"), mint)
    user = ctypes.windll.user32
    desktop = f"{user.GetSystemMetrics(0)} {user.GetSystemMetrics(1)}"
    resolutions = [None, *dict.fromkeys([desktop, "1920 1200", "1920 1080", "1280 800", "1280 720", "1024 768"])]
    labels = [_("Keep current"), *[s.replace(" ", " × ") for s in resolutions[1:]]]
    labels[1] += _("     •     Match desktop")
    menu = ttk.Combobox(root, values=labels, state="readonly", width=61, font=("Segoe UI", 11))
    menu.grid(row=6, column=0, sticky="ew", padx=12)
    light = tk.BooleanVar(root)
    check = tk.Checkbutton(root, text=_("Lighter graphics    /    Disable anti-aliasing, heat and volume shadows"),
                           variable=light, bg=bg, fg=ink, selectcolor=panel, activebackground=bg,
                           activeforeground=mint, font=("Segoe UI", 10))
    check.grid(row=7, column=0, sticky="w", pady=7, padx=8)
    line(8, _("CHANGE PREVIEW"), mint, ("Segoe UI", 9, "bold"))
    preview = line(9, color="#ffda93", surface=panel)
    preview.config(height=4)
    line(10, _("Close Zero Hour and wait for OneDrive to sync. Backups stay next to Options.ini."))
    bar = tk.Frame(root, bg=bg)
    bar.grid(row=11, column=0, sticky="ew", padx=12, pady=8)
    state = {}

    def refresh(event=None):
        state.clear()
        primary.config(state="disabled", text=_("Apply changes"))
        keep.pack_forget()
        menu.config(state="readonly")
        check.config(state="normal")
        health.config(text=_("Scan incomplete"))
        display.config(text="")
        paths.config(text="")
        try:
            path, folder = care.locate("Zero Hour")
            wrappers = [n for n in ("d3d8.dll", "d3d8x.dll", "dbghelp.dll") if (folder / n).exists()]
            health.config(text=_("Generals.exe and Game.dat found") +
                          (("    •    " + ", ".join(wrappers)) if wrappers else ""))
            paths.config(text=f"{folder}\n{path}")
            data = care.read(path)
            copy = care.backup(path)
            if copy:
                menu.config(state="disabled")
                check.config(state="disabled")
                result = care.read(copy)
                if copy != care.name_for(path, result, data):
                    raise ValueError(_("Backup or settings changed. Automatic undo blocked. Review both files manually."))
                current = care.edit(data)[0]
                previous = prepare(result)[0]
                changes = [_("Restore the entire original Options.ini."), _("Previous resolution   ") + previous]
                primary.config(text=_("Restore original"))
                keep.pack(side="left", padx=8)
            else:
                current, result, changes = prepare(data, resolutions[menu.current()], light.get())
            display.config(text=_("Game   ") + current + _("       Desktop   ") + desktop)
            preview.config(text="\n".join(changes) or _("No changes selected."))
            if data != result:
                state.update(path=path, before=data, after=result, undo=bool(copy))
                primary.config(state="normal")
        except (ValueError, OSError) as exc:
            preview.config(text=str(exc))

    def reset():
        menu.current(0)
        light.set(False)
        refresh()

    def confirm(keep_current=False):
        detail = _("Keep current settings and archive the backup? Automatic restore will end.") if keep_current else preview.cget("text")
        if not state or not messagebox.askyesno("Zero Hour", f"{state['path']}\n\n{detail}", default="no"):
            return
        try:
            if keep_current:
                target = archive(state["path"], state["before"], state["after"])
                messagebox.showinfo("Zero Hour", _("Backup archived at\n") + str(target))
            else:
                care.commit(**state)
                messagebox.showinfo("Zero Hour", _("Settings saved."))
        except (OSError, ValueError) as exc:
            messagebox.showerror("Zero Hour", str(exc))
        reset()

    ttk.Button(bar, text=_("Scan again"), command=reset).pack(side="left")
    keep = ttk.Button(bar, text=_("Keep and archive"), command=lambda: confirm(True))
    primary = tk.Button(bar, bg=mint, fg=bg, relief="flat", padx=16, pady=6,
                        font=("Segoe UI", 10, "bold"), command=confirm)
    primary.pack(side="right")
    menu.bind("<<ComboboxSelected>>", refresh)
    check.config(command=refresh)
    reset()


if __name__ == "__main__":
    ctypes.windll.user32.SetProcessDPIAware()
    app = tk.Tk()
    build(app)
    app.mainloop()
