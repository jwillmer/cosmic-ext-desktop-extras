"""Fake panel applet. Every request is legal for the applet's OWN popup; MODE selects the size change."""
import os, select, socket, struct, sys, time, array, tempfile
MODE, LOG = sys.argv[1], open(sys.argv[2], "a", buffering=1)
t0 = time.monotonic()
def log(*a): print(f"{time.monotonic()-t0:7.3f}", *a, file=LOG)
s = socket.socket(fileno=int(os.environ["WAYLAND_SOCKET"])) if os.environ.get("WAYLAND_SOCKET") else None
if s is None:
    s = socket.socket(socket.AF_UNIX); s.connect(os.path.join(os.environ["XDG_RUNTIME_DIR"], os.environ["WAYLAND_DISPLAY"]))
s.setblocking(True)
nid, objs, gl, buf, pend = 2, {1: "display"}, {}, b"", {}
def new(k):
    global nid; i = nid; nid += 1; objs[i] = k; return i
def req(o, op, fmt="", *a, fd=None):
    p = struct.pack("<" + fmt, *a) if fmt else b""
    m = struct.pack("<IHH", o, op, 8 + len(p)) + p
    if fd is None: s.sendall(m)
    else: s.sendmsg([m], [(socket.SOL_SOCKET, socket.SCM_RIGHTS, array.array("i", [fd]))])
def st(x):
    b = x.encode() + b"\0"; return struct.pack("<I", len(b)) + b + b"\0" * (-len(b) % 4)
events = []
def pump(t=0.05):
    global buf
    if not select.select([s], [], [], t)[0]: return
    d = s.recv(1 << 16)
    if not d: log("CONNECTION CLOSED BY PANEL"); sys.exit(3)
    buf += d
    while len(buf) >= 8:
        o, op, n = struct.unpack("<IHH", buf[:8])
        if len(buf) < n: break
        b, buf = buf[8:n], buf[n:]; k = objs.get(o)
        if k == "registry" and op == 0:
            name, ln = struct.unpack("<II", b[:8]); gl[b[8:7+ln].decode()] = (name, struct.unpack("<I", b[-4:])[0])
        elif k == "display" and op == 0: log("PANEL SENT ERROR TO APPLET", b); sys.exit(4)
        elif k == "wm" and op == 0: req(wm, 3, "I", *struct.unpack("<I", b))
        elif k and k.startswith("xs") and op == 0:
            req(o, 4, "I", *struct.unpack("<I", b)); events.append(k); log("configure", k)
        elif k == "popup": log("popup event", op, struct.unpack("<%di" % (len(b)//4), b)); events.append("popup%d" % op)
        elif k == "cb": events.append(("cb", o))
def wait(what, t=5):
    e = time.monotonic() + t
    while time.monotonic() < e:
        if what in events: events.remove(what); return True
        pump()
    log("TIMEOUT waiting for", what); return False
def sync():
    c = new("cb"); req(1, 0, "I", c); wait(("cb", c))
def idle(t):
    e = time.monotonic() + t
    while time.monotonic() < e: pump(0.02)
reg = new("registry"); req(1, 1, "I", reg); sync()
def bind(i, v, k):
    name, have = gl[i]; o = new(k); p = struct.pack("<I", name) + st(i) + struct.pack("<II", min(v, have), o)
    s.sendall(struct.pack("<IHH", reg, 0, 8 + len(p)) + p); return o
comp = bind("wl_compositor", 4, "comp"); shm = bind("wl_shm", 1, "shm"); wm = bind("xdg_wm_base", 3, "wm")
log("mode", MODE, "xdg_wm_base", gl["xdg_wm_base"][1], "corner mgr", gl.get("cosmic_corner_radius_manager_v1"))
crm = bind("cosmic_corner_radius_manager_v1", 2, "crm")
def attach(surf, w, h):
    f = tempfile.TemporaryFile(); f.write(b"\x40\x80\xc0\xff" * (w * h)); f.flush()
    pool = new("pool"); req(shm, 0, "Ii", pool, w*h*4, fd=f.fileno())
    b = new("buffer"); req(pool, 0, "IiiiiI", b, 0, w, h, w*4, 0)
    req(surf, 1, "Iii", b, 0, 0); req(surf, 9, "iiii", 0, 0, w, h)
surf = new("surf"); req(comp, 0, "I", surf); xs = new("xs-top"); req(wm, 2, "II", xs, surf)
top = new("top"); req(xs, 1, "I", top); req(surf, 6); wait("xs-top"); req(xs, 3, "iiii", 0, 0, 32, 32); attach(surf, 32, 32); req(surf, 6); idle(1)
def positioner(w, h):
    p = new("pos"); req(wm, 1, "I", p); req(p, 1, "ii", w, h); req(p, 2, "iiii", 0, 0, 32, 32)
    req(p, 3, "I", 2); req(p, 4, "I", 2); return p
SMALL, BIG = (40, 40, 8), (300, 200, 40)     # w, h, radius: both legal (radius <= half the smaller side)
a, z = {"grow": (SMALL, BIG), "shrink": (BIG, SMALL), "control": (BIG, BIG), "noradius": (BIG, SMALL)}[MODE]
rounds = int(sys.argv[3]) if len(sys.argv) > 3 else 5
for r in range(rounds):
    ps = new("psurf"); req(comp, 0, "I", ps); px = new("xs-pop"); req(wm, 2, "II", px, ps)
    po = positioner(*a[:2]); pp = new("popup"); req(px, 2, "III", pp, xs, po)
    cr = new("cr"); req(crm, 2, "II", cr, px)
    def radius(x):
        if MODE != "noradius": req(cr, 1, "IIII", x, x, x, x)
    req(px, 3, "iiii", 0, 0, *a[:2]); radius(a[2]); req(ps, 6)
    wait("xs-pop"); attach(ps, *a[:2]); req(ps, 6); idle(0.6); events.clear()
    log(f"round {r+1}: reposition {a} -> {z}")
    req(pp, 2, "II", positioner(*z[:2]), r + 1)                 # xdg_popup.reposition
    if MODE == "grow":                                           # draw the new size at once
        req(px, 3, "iiii", 0, 0, *z[:2]); radius(z[2]); attach(ps, *z[:2]); req(ps, 6)
    else:                                                        # normal client: wait for configure, then redraw
        wait("xs-pop", 2); idle(0.1)
        req(px, 3, "iiii", 0, 0, *z[:2]); radius(z[2]); attach(ps, *z[:2]); req(ps, 6)
    idle(0.6); log(f"round {r+1}: survived")
    req(cr, 0); req(pp, 0); req(px, 0); req(ps, 0); idle(0.3); events.clear()
log("ALL ROUNDS DONE"); idle(3600)
