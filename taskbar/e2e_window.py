"""Window for e2e.sh: `source` offers a file to drag, `target` takes files. Both log what happens."""
import sys

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, Gtk  # noqa: E402

role, log_path, mode = sys.argv[1:4]
FILES = [Gtk.TargetEntry.new("text/uri-list", 0, 0)]
ACTIONS = Gdk.DragAction.COPY | Gdk.DragAction.MOVE


def log(text):
    with open(log_path, "a", encoding="utf-8") as file:
        file.write(f"{role}: {text}\n")


window = Gtk.Window(title=f"e2e-{role}")
box = Gtk.EventBox()
box.add(Gtk.Label(label=role))
window.add(box)
window.maximize()
if role == "source":
    box.drag_source_set(Gdk.ModifierType.BUTTON1_MASK, FILES, ACTIONS)
    box.connect("drag-begin", lambda *_: log("drag begins"))
    box.connect("drag-data-get", lambda _w, _c, data, *_: data.set_uris(["file:///tmp/e2e-file"]))
    box.connect("drag-data-delete", lambda *_: log("ASKED TO DELETE THE FILE"))
    box.connect("drag-end", lambda *_: log("drag ends"))
else:
    box.drag_dest_set(Gtk.DestDefaults.ALL, FILES, Gdk.DragAction.COPY)
    box.connect("drag-data-received", lambda _w, _c, _x, _y, data, *_: log(f"received {data.get_uris()}"))


def on_active(*_):
    log(f"active={window.is_active()}")
    if mode == "minimized" and role == "target" and not window.is_active() and not state["minimized"]:
        state["minimized"] = True
        window.iconify()
        log("minimized")


state = {"minimized": False}
window.connect("notify::is-active", on_active)
window.connect("destroy", Gtk.main_quit)
window.show_all()
Gtk.main()
