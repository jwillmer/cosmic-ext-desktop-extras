"""ws-keeper: remember which COSMIC workspace each window is on, and put windows back after a restart.

  ws-keeper watch                stay connected and snapshot window -> workspace when it changes (user service)
  ws-keeper save                 snapshot window -> workspace once
  ws-keeper restore [--watch S]  move windows back, using the newest snapshot taken before this session
                                 started; --watch keeps matching new windows for S seconds (login)
  ws-keeper restore --latest     use the newest snapshot (manual fix-up after you moved things)
  ws-keeper list                 show windows and their workspace now
  ws-keeper snapshots            list stored snapshots
  ws-keeper pins                 show the pin rules and the app ids of open windows

Pins (~/.config/ws-keeper/pins, one `app_id = Workspace Name` per line) send a newly opened window
of that app to the workspace with that name; restore uses them instead of the snapshot.

Windows are matched by app id + title (Firefox: title of the active tab). Similar titles can swap.
"""
import collections, difflib, json, os, re, select, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "lib"))
from wsk import State

DIR = os.path.join(os.environ.get("XDG_STATE_HOME", os.path.expanduser("~/.local/state")), "ws-keeper")
KEEP = 300          # snapshots kept
DEBOUNCE = 3        # s without further change before a new or moved window is written
MAX_WAIT = 30       # s at most before a new or moved window is written while changes keep coming
SLOW = 60           # s before a closed window or a title-only change is written
LOGIN_GRACE = 300   # s after the compositor started before watch writes (login restore runs until then)
SKIP_APPS = {"", "com.system76.CosmicPanel", "Handy"}
CONNECT_WAIT = 60   # s watch/restore retry while the compositor socket is missing (login, relogin)
RESTORE_UNIT = "ws-keeper-restore.service"
PINS = os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config"), "ws-keeper", "pins")

def norm(t):
    t = re.sub(r"\s+[—-]\s+(Mozilla Firefox|COSMIC Terminal|Visual Studio Code)$", "", t)
    t = re.sub(r"^[◐◑◒◓●○•*]\s*", "", re.sub(r"^\(\d+\)\s*", "", t))
    return t.strip().lower()

def session_start():
    """Start time of the running compositor (seconds since epoch)."""
    for pid in os.listdir("/proc"):
        if pid.isdigit():
            try:
                if open(f"/proc/{pid}/comm").read().strip() == "cosmic-comp" and os.stat(f"/proc/{pid}").st_uid == os.getuid():
                    ticks = int(open(f"/proc/{pid}/stat").read().rsplit(")", 1)[1].split()[19])
                    boot = time.time() - float(open("/proc/uptime").read().split()[0])
                    return boot + ticks / os.sysconf("SC_CLK_TCK")
            except (OSError, ValueError, IndexError):
                pass
    return 0

def snapshot(st):
    return [{"app_id": w["app_id"], "title": w["title"], "ws": st.win_ws(w)}
            for w in st.ordered_wins() if w["app_id"] not in SKIP_APPS and st.win_ws(w)]

def parse_snapshot(text):
    """Snapshot dict from file text, or None when it is empty, corrupt or not a snapshot."""
    try:
        d = json.loads(text)
    except ValueError:
        return None
    ok = isinstance(d, dict) and isinstance(d.get("time"), (int, float)) and isinstance(d.get("windows"), list) and all(
        isinstance(w, dict) and isinstance(w.get("app_id"), str) and isinstance(w.get("title"), str)
        and isinstance(w.get("ws"), int) for w in d["windows"])
    return d if ok else None

def snapshot_json(snap, workspaces, t):
    return json.dumps({"time": t, "workspaces": workspaces, "windows": snap}, ensure_ascii=False, indent=1)

def stale(files, keep=KEEP):
    """Oldest files to delete so that keep remain after one more is written (files sorted oldest first)."""
    return files[:max(0, len(files) + 1 - keep)]

def closed(prev, cur):
    """True when some app has fewer windows in cur than in prev (a new dialog does not hide a close)."""
    return bool(collections.Counter(e["app_id"] for e in prev) - collections.Counter(e["app_id"] for e in cur))

def change(prev, cur):
    """How cur differs from the last written snapshot prev (None: nothing written yet):
    None (same windows, or no window at all), "mapping" (a window appeared or moved to another
    workspace), "closed" (an app has fewer windows) or "titles" (only titles changed)."""
    if not cur: return None
    if prev is None: return "mapping"
    mapping = lambda s: sorted((e["app_id"], e["ws"]) for e in s)
    if mapping(cur) != mapping(prev): return "closed" if closed(prev, cur) else "mapping"
    titled = lambda s: sorted((e["app_id"], e["ws"], e["title"]) for e in s)
    return None if titled(cur) == titled(prev) else "titles"

class Pending:
    """When watch writes: tracks the last written snapshot, the kind of change (see change) and
    since when that kind holds, and when the current snapshot last changed. A new kind restarts
    its own delay, so an old title change does not make a later close or move due at once.
    A close is written only once confirmed: SLOW after a later title change or move of a window
    that stayed. Windows that only close (a logout, also one stalled by a save prompt or a hung
    app) never replace the fuller snapshot.
    Pure (times are passed in) so the decision is testable without a compositor."""
    def __init__(self, written, ready_at):
        self.written, self.ready_at = written, ready_at
        self.cur = self.kind = self.kind_since = self.last_change = self.confirmed = None
    def update(self, snap, now):
        if snap != self.cur:
            if self.cur is not None and closed(self.cur, snap): self.confirmed = None
            elif self.cur is not None and len(snap) == len(self.cur): self.confirmed = now
            self.cur, self.last_change = snap, now
        kind = change(self.written, snap)
        if kind != self.kind: self.kind, self.kind_since = kind, now
    def due(self):
        """Time at which cur should be written, or None when there is nothing to write."""
        if self.kind is None: return None
        if self.kind == "mapping": t = min(self.last_change + DEBOUNCE, self.kind_since + MAX_WAIT)
        elif self.kind == "titles": t = self.kind_since + SLOW
        elif self.confirmed is None: return None
        else: t = self.confirmed + SLOW
        return max(t, self.ready_at)
    def wrote(self):
        self.written, self.kind, self.confirmed = self.cur, None, None

def pick_snapshot(snaps, t0):
    """First (name, snapshot) of snaps (newest first) taken before t0 with a window on workspace 2 or higher."""
    for f, d in snaps:
        if d["time"] < t0 and any(w["ws"] > 1 for w in d["windows"]): return f, d
    return None, None

def read(path):
    try:
        with open(path) as fh: return parse_snapshot(fh.read())
    except OSError:
        return None

def snapshot_files():
    return sorted(f for f in os.listdir(DIR) if f.endswith(".json")) if os.path.isdir(DIR) else []

def newest():
    """Windows of the newest snapshot file, or None."""
    files = snapshot_files(); d = read(os.path.join(DIR, files[-1])) if files else None
    return d["windows"] if d else None

def write(snap, workspaces):
    os.makedirs(DIR, exist_ok=True); files = snapshot_files()
    name = time.strftime("%Y%m%d-%H%M%S") + ".json"; tmp = os.path.join(DIR, "." + name)
    with open(tmp, "w") as fh: fh.write(snapshot_json(snap, workspaces, time.time()))
    os.replace(tmp, os.path.join(DIR, name))
    for f in stale([f for f in files if f != name], KEEP): os.remove(os.path.join(DIR, f))

def save():
    st = State(); snap = snapshot(st)
    if snap and newest() != snap: write(snap, len(st.ws))

def log(msg, who="watch"): print(f"ws-keeper {who}: {msg}", file=sys.stderr, flush=True)

def parse_pins(text):
    """(app id -> workspace name, [(line number, line)] malformed) from pins file text.
    One `app_id = Workspace Name` per line, split at the first `=`; blank and `#` lines ignored;
    the last rule for an app id wins."""
    rules, bad = {}, []
    for n, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s.startswith("#"): continue
        app, eq, name = s.partition("=")
        app, name = app.strip(), name.strip()
        if eq and app and name: rules[app] = name
        else: bad.append((n, line))
    return rules, bad

def load_pins(path):
    """Pin rules from path; a missing file is no pins, malformed lines are logged and skipped."""
    try:
        with open(path, encoding="utf-8-sig") as fh: text = fh.read()
    except FileNotFoundError:
        return {}
    except (OSError, UnicodeDecodeError) as e:
        log(f"cannot read {path}: {e}; no pins", "pins"); return {}
    rules, bad = parse_pins(text)
    for n, line in bad: log(f"{path}:{n}: not `app_id = Workspace Name`, skipped: {line!r}", "pins")
    return rules

class Pins:
    """Pin rules from PINS, read again when the file's mtime or size changes."""
    def __init__(self): self.key, self.rules = None, {}
    def get(self):
        try: st = os.stat(PINS); key = (st.st_mtime_ns, st.st_size)
        except OSError: key = None
        if key != self.key: self.key, self.rules = key, load_pins(PINS) if key else {}
        return self.rules

def ws_by_name(st, name):
    """Workspace with this name (lowest coordinate when several have it), or None."""
    return next((w for w in st.ordered_ws() if w["name"] == name), None)

def pin_ws(st, app, name, missed):
    """Workspace named by app's pin, or None; a missing name is logged once per (app, name)."""
    dest = ws_by_name(st, name)
    if dest is None and (app, name) not in missed:
        missed.add((app, name)); names = ", ".join(repr(w["name"]) for w in st.ordered_ws())
        log(f"pin {app} = {name}: no workspace named {name!r} (workspaces: {names}); window left where it is", "pins")
    return dest

def new_windows(st, seen):
    """Windows not in seen that have an app id and a workspace by now; they are added to seen.
    Fill seen with the windows present at connect so only windows that open later count."""
    seen.intersection_update(st.wins)
    new = [w for w in st.ordered_wins() if w["h"] not in seen and w["app_id"] and w["ws"]]
    seen.update(w["h"] for w in new); return new

def pin_moves(st, wins, rules, missed):
    """[(window, workspace)] for windows whose pin sends them to a workspace they are not on."""
    out = []
    for w in wins:
        name = rules.get(w["app_id"])
        if name is None or w["app_id"] in SKIP_APPS: continue
        dest = pin_ws(st, w["app_id"], name, missed)
        if dest and dest["id"] not in w["ws"]: out.append((w, dest))
    return out

def follow(st, w, dest, in_grace):
    """Whether to switch to dest after moving w there: only when the app was just started (w is its
    only window, so a call or dialog window of a running app does not pull you away), not in the
    login grace (restore), and only when dest is not already shown."""
    if in_grace or dest["id"] in st.active_ws(): return False
    return not any(x["app_id"] == w["app_id"] and x["h"] != w["h"] for x in st.wins.values())

def login_ready(now):
    """(time from which watch may write, whether the compositor start is known). Without a
    cosmic-comp of this user the login grace cannot be placed: write nothing, look again in SLOW s."""
    t = session_start()
    if t: return t + LOGIN_GRACE, True
    log(f"no cosmic-comp process of uid {os.getuid()} in /proc, so the login grace is unknown; "
        f"not writing, checking again in {SLOW} s")
    return now + SLOW, False

def restore_after_restart(now, started):
    """Start the login restore when it has not run since the compositor started. Normally
    graphical-session.target starts it, but when only the desktop was restarted and the user still
    had another login (a text console, ssh), the target stays active and starts nothing."""
    if not started or now >= started + LOGIN_GRACE: return
    try:
        out = subprocess.run(["systemctl", "--user", "show", RESTORE_UNIT, "--timestamp=unix", "-p", "UnitFileState",
                              "-p", "InactiveExitTimestamp"], capture_output=True, text=True, timeout=10, check=True).stdout
        unit = dict(l.split("=", 1) for l in out.splitlines() if "=" in l)
        ran = int(unit.get("InactiveExitTimestamp", "").lstrip("@") or 0)   # whole seconds, rounded down
        if unit.get("UnitFileState") != "enabled" or ran + 1 >= started: return
        log(f"the desktop restarted without a new login; starting {RESTORE_UNIT}")
        # restart, not start: a restore still running for the desktop before must begin again.
        subprocess.run(["systemctl", "--user", "restart", "--no-block", RESTORE_UNIT],
                       capture_output=True, text=True, timeout=10, check=True)
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        log(f"cannot check or start {RESTORE_UNIT}: {e} {(getattr(e, 'stderr', None) or '').strip()}".rstrip())

def watch():
    """Keep one Wayland connection and write a snapshot when window -> workspace changed (see Pending).
    Nothing is written in the first LOGIN_GRACE seconds of the compositor, so the half-restored login
    state never becomes the newest snapshot. A lost connection raises ConnectionError; pending
    changes are dropped, not written. A failed write is logged and retried SLOW s later.
    A window that opens while watch runs is moved to its pinned workspace once (also in the grace);
    when the app was just started, watch also switches to that workspace (see follow)."""
    st = State(wait=CONNECT_WAIT); now = time.time(); ready, known = login_ready(now); p = Pending(newest(), ready)
    restore_after_restart(now, ready - LOGIN_GRACE if known else 0)
    pins, seen, missed = Pins(), set(st.wins), set()
    while True:
        new = new_windows(st, seen)
        if new:
            for w, dest in pin_moves(st, new, pins.get(), missed):
                go = follow(st, w, dest, time.time() < ready)
                log(f"pin: {w['app_id']} to workspace {dest['name']!r}" + (", switching there" if go else ""))
                st.move(w, dest)
                if go: st.activate(dest)
        now = time.time(); snap = snapshot(st); p.update(snap, now); due = p.due()
        if due is not None and due <= now and not known:
            p.ready_at, known = login_ready(now); due = p.due()
        if due is not None and due <= now:
            try:
                write(snap, len(st.ws)); p.wrote(); due = None
            except OSError as e:
                log(f"cannot write a snapshot to {e.filename or DIR}: {e.strerror or e}; retrying in {SLOW} s")
                p.ready_at = now + SLOW; due = p.due()
        if select.select([st.c.s], [], [], None if due is None else due - now)[0]: st.c.dispatch()

def load_before(t0):
    files = sorted((f for f in os.listdir(DIR) if f.endswith(".json")), reverse=True) if os.path.isdir(DIR) else []
    return pick_snapshot(((f, d) for f in files for d in [read(os.path.join(DIR, f))] if d), t0)

def plan(st, snap, used, rules=None, missed=None):
    """Greedy best-title match between current windows and snapshot entries -> [(win, target_ws)].
    A window whose app has a pin to an existing workspace gets that workspace's name instead."""
    pairs, out = [], []
    for w in st.ordered_wins():
        if w["app_id"] in SKIP_APPS or w["h"] in used: continue
        name = (rules or {}).get(w["app_id"])
        if name is not None and pin_ws(st, w["app_id"], name, set() if missed is None else missed):
            out.append((w["h"], name)); continue
        for i, e in enumerate(snap):
            if e["app_id"] != w["app_id"]: continue
            r = difflib.SequenceMatcher(None, norm(w["title"]), norm(e["title"])).ratio()
            if r >= 0.75: pairs.append((r, w["h"], i))
    pairs.sort(reverse=True); taken_w, taken_e = set(), set()
    for r, h, i in pairs:
        if h in taken_w or i in taken_e: continue
        taken_w.add(h); taken_e.add(i); out.append((h, snap[i]["ws"]))
    return out

def remaining(snap, titles):
    """Snapshot entries whose normalised title none of the moved windows had."""
    moved = {norm(t) for t in titles}
    return [e for e in snap if norm(e["title"]) not in moved]

def restore(watch=0, dry=False, latest=False):
    f, d = load_before(time.time() + 1 if latest else session_start()); pins, missed = Pins(), set()
    if d: print(f"using snapshot {f} ({len(d['windows'])} windows)")
    elif pins.get(): print("no snapshot from before this session; applying pins only"); d = {"windows": []}
    else: print("no snapshot from before this session"); return
    used, end = set(), time.time() + watch
    while True:
        rules = pins.get(); st = State(wait=CONNECT_WAIT); moves = plan(st, d["windows"], used, rules, missed)
        items = [(st.wins[h]["app_id"], st.wins[h]["title"], t, st.wins[h].get("ident")) for h, t in moves]
        for _, title, t, _ in items: print(f"  ws {t}: {title[:80]}")
        if items and not dry: apply_moves(items)
        used |= {h for h, _ in moves}
        # Pinned windows use no snapshot entry, and entries of apps with a working pin are never matched.
        left = d["windows"] = [e for e in remaining(d["windows"], [title for _, title, t, _ in items if isinstance(t, int)])
                               if not (e["app_id"] in rules and ws_by_name(st, rules[e["app_id"]]))]
        if time.time() >= end or not left: break
        time.sleep(5)

def target_ws(st, n):
    """Workspace number n, or the last workspace when there are fewer than n."""
    ws = st.ordered_ws(); return ws[min(n, len(ws)) - 1]

def apply_moves(items):
    """Move windows (by their identifier, which stays the same on every connection; by app id and
    exact current title when there is none) to target workspaces in ascending order, then to
    pinned workspaces (target is a name); COSMIC adds a trailing empty workspace each time the
    last one gets a window."""
    for target in sorted({t for _, _, t, _ in items}, key=lambda t: (isinstance(t, str), t)):
        st = State(); dest = ws_by_name(st, target) if isinstance(target, str) else target_ws(st, target)
        if dest is None: continue
        for app, title, t, ident in items:
            if t != target: continue
            for w in st.ordered_wins():
                same = w.get("ident") == ident if ident else w["app_id"] == app and w["title"] == title
                if same and st.win_ws(w) != st.ws_no(dest["id"]):
                    st.move(w, dest); break

# Options each command accepts; anything else prints the usage and changes nothing, so a guessed
# `ws-keeper restore --help` never moves windows.
OPTIONS = {"save": set(), "watch": set(), "list": set(), "snapshots": set(), "pins": set(),
           "restore": {"--watch", "--dry-run", "--latest"}}

def show_pins():
    rules = load_pins(PINS); st = State(); names = {w["name"] for w in st.ws.values()}
    print(f"pins ({PINS}):" if rules else f"no pins ({PINS})")
    for app, name in rules.items(): print(f"  {app} = {name}" + ("" if name in names else "   (no workspace with this name)"))
    print("workspaces: " + ", ".join(repr(w["name"]) for w in st.ordered_ws()))
    print("open windows (app id: title):")
    apps = {}
    for w in st.ordered_wins():
        if w["app_id"] not in SKIP_APPS: apps.setdefault(w["app_id"], w["title"])
    for app in sorted(apps): print(f"  {app}: {apps[app][:60]}")

def usage_error():
    print(__doc__, file=sys.stderr); sys.exit(2)

def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else "list"
    if cmd in ("-h", "--help", "help"): print(__doc__); return
    if cmd not in OPTIONS: usage_error()
    args = sys.argv[2:]
    if cmd == "restore" and "--watch" in args:
        i = args.index("--watch")
        if i + 1 >= len(args) or not args[i + 1].isdigit(): usage_error()
        del args[i + 1]
    if any(a not in OPTIONS[cmd] for a in args): usage_error()
    if cmd == "save": save()
    elif cmd == "watch":
        try:
            watch()
        except OSError as e:   # no Wayland socket, or the compositor went away; systemd restarts us
            log(f"Wayland connection: {e}; exiting without saving"); sys.exit(1)
    elif cmd == "restore":
        secs = int(sys.argv[sys.argv.index("--watch") + 1]) if "--watch" in sys.argv else 0
        restore(secs, "--dry-run" in sys.argv, "--latest" in sys.argv)
    elif cmd == "list":
        st = State()
        for w in sorted(st.ordered_wins(), key=lambda w: st.win_ws(w) or 99): print(f"ws {st.win_ws(w)}  {w['app_id']}: {w['title'][:90]}")
    elif cmd == "pins": show_pins()
    elif cmd == "snapshots":
        for f in sorted(os.listdir(DIR)) if os.path.isdir(DIR) else []: print(f)

if __name__ == "__main__":
    main()
