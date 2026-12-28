#!/usr/bin/env python3
"""Small one-line box showing the current clipboard. Right-click to close."""
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
gi.require_version("Keybinder", "3.0")
from gi.repository import Gdk, Gtk, Keybinder, Pango

HOTKEY = "<Ctrl><Alt>h"  # shows or hides the box
MAX_WORDS = 6    # how many words to show
BOX_CHARS = 40   # width of the box, in characters
GAP = 8          # distance from the screen edge and the panel, in pixels


def preview(text):
    if not text:
        return "(no text)"
    words = text[:2000].split()  # also removes line breaks and tabs
    if not words:
        return "(only spaces)"
    short = " ".join(words[:MAX_WORDS])
    if len(words) > MAX_WORDS or len(text) > 2000:
        short += " …"
    return short


class ClipBox(Gtk.Window):
    def __init__(self):
        super().__init__(title="ClipBox")
        self.set_decorated(False)   # no title bar
        self.set_keep_above(True)   # always on top
        self.stick()                # visible on every workspace
        self.set_accept_focus(False)
        self.set_skip_taskbar_hint(True)

        self.label = Gtk.Label()
        self.label.set_single_line_mode(True)
        self.label.set_ellipsize(Pango.EllipsizeMode.END)
        self.label.set_width_chars(BOX_CHARS)
        self.label.set_max_width_chars(BOX_CHARS)
        self.label.set_xalign(0)
        for side in ("top", "bottom", "start", "end"):
            getattr(self.label, "set_margin_" + side)(6)

        area = Gtk.EventBox()
        area.add(self.label)
        area.connect("button-press-event", self.on_click)
        self.add(area)

        self.clipboard = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)
        self.clipboard.connect("owner-change", lambda *_: self.refresh())
        self.connect("destroy", Gtk.main_quit)
        self.refresh()
        # place it now, and again if the box changes size
        self.connect("size-allocate", lambda *_: self.place())

    def place(self):
        display = Gdk.Display.get_default()
        monitor = display.get_primary_monitor() or display.get_monitor(0)
        area = monitor.get_workarea()  # the screen without the panel
        width, height = self.get_size()
        self.move(area.x + area.width - width - GAP,
                  area.y + area.height - height - GAP)

    def toggle(self, *_):
        if self.get_visible():
            self.hide()
        else:
            self.show()
            self.set_keep_above(True)
            self.stick()
            self.place()

    def refresh(self):
        self.clipboard.request_text(
            lambda _clipboard, text: self.label.set_text(preview(text))
        )

    def on_click(self, _widget, event):
        if event.button == 1:    # left button: drag the box
            self.begin_move_drag(
                event.button, int(event.x_root), int(event.y_root), event.time
            )
        elif event.button == 3:  # right button: close
            self.destroy()


box = ClipBox()
box.show_all()
box.place()
Keybinder.init()
if not Keybinder.bind(HOTKEY, box.toggle):
    print("Could not register the shortcut", HOTKEY)
Gtk.main()
