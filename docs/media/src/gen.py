# Generates the README mockup SVGs. Run: python3 -I gen.py <outdir>
import sys, os, re
OUT = sys.argv[1]
FONT = "Inter, 'Open Sans', 'Noto Sans', sans-serif"
TXT = "#e6e6e6"; MUTED = "#a3a3a3"; ACC = "#0067B8"; FOC = "#004881"; ACC_TXT = "#5aa9f0"
PANEL = "#1e1e1e"

ICONS = {
 "browser": '''<symbol id="i-browser" viewBox="0 0 32 32"><circle cx="16" cy="16" r="14" fill="url(#gBrowser)"/><g fill="none" stroke="#fff" stroke-width="1.6" opacity=".95"><circle cx="16" cy="16" r="9"/><ellipse cx="16" cy="16" rx="4" ry="9"/><path d="M7 16h18M8.6 11.5h14.8M8.6 20.5h14.8"/></g></symbol>''',
 "term": '''<symbol id="i-term" viewBox="0 0 32 32"><rect x="3" y="4" width="26" height="24" rx="5" fill="#2d323a" stroke="#4b525c"/><path d="M9 12l4.5 4L9 20" fill="none" stroke="#7ee787" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/><path d="M16 21h7" stroke="#7ee787" stroke-width="2.2" stroke-linecap="round"/></symbol>''',
 "folder": '''<symbol id="i-folder" viewBox="0 0 32 32"><path d="M3 8a2 2 0 0 1 2-2h7l3 3h12a2 2 0 0 1 2 2v2H3z" fill="#d99a2b"/><rect x="3" y="11" width="26" height="16" rx="2.5" fill="#f4bf4f"/></symbol>''',
 "music": '''<symbol id="i-music" viewBox="0 0 32 32"><rect x="3" y="3" width="26" height="26" rx="7" fill="url(#gMusic)"/><path d="M13 21.5V10l9-2v11.5" fill="none" stroke="#fff" stroke-width="2" stroke-linejoin="round"/><circle cx="11" cy="21.5" r="2.6" fill="#fff"/><circle cx="20" cy="19.5" r="2.6" fill="#fff"/></symbol>''',
 "mail": '''<symbol id="i-mail" viewBox="0 0 32 32"><rect x="3" y="3" width="26" height="26" rx="7" fill="#4f6bed"/><rect x="8" y="10.5" width="16" height="11" rx="1.8" fill="none" stroke="#fff" stroke-width="1.8"/><path d="M8.5 11.5l7.5 5.5 7.5-5.5" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/></symbol>''',
 "chat": '''<symbol id="i-chat" viewBox="0 0 32 32"><rect x="3" y="3" width="26" height="26" rx="7" fill="#23a46f"/><path d="M9 10.5h14a1.5 1.5 0 0 1 1.5 1.5v7a1.5 1.5 0 0 1-1.5 1.5h-7.5l-4 3v-3H9A1.5 1.5 0 0 1 7.5 19v-7A1.5 1.5 0 0 1 9 10.5z" fill="#fff"/></symbol>''',
 "code": '''<symbol id="i-code" viewBox="0 0 32 32"><rect x="3" y="3" width="26" height="26" rx="7" fill="#2b7bd0"/><path d="M12 11l-5 5 5 5M20 11l5 5-5 5M17.5 9.5l-3 13" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></symbol>''',
}
GRADS = '''<linearGradient id="gBrowser" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5fb4f5"/><stop offset="1" stop-color="#1c63b8"/></linearGradient><linearGradient id="gMusic" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ff8a5c"/><stop offset="1" stop-color="#e0447a"/></linearGradient>'''
WALL = '''<linearGradient id="gWall" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#1d2433"/><stop offset=".55" stop-color="#1a1d2b"/><stop offset="1" stop-color="#2a1f33"/></linearGradient><radialGradient id="gGlow1" cx=".18" cy=".2" r=".55"><stop offset="0" stop-color="#2f5d8a" stop-opacity=".55"/><stop offset="1" stop-color="#2f5d8a" stop-opacity="0"/></radialGradient><radialGradient id="gGlow2" cx=".85" cy=".1" r=".5"><stop offset="0" stop-color="#6b3f7a" stop-opacity=".45"/><stop offset="1" stop-color="#6b3f7a" stop-opacity="0"/></radialGradient>'''

def svg(w, h, body, icons=(), wall=False, title=""):
    defs = GRADS + (WALL if wall else "") + "".join(ICONS[i] for i in icons)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
            f'<title>{title}</title><defs>{defs}<clipPath id="cAll"><rect width="{w}" height="{h}" rx="14"/></clipPath></defs>'
            f'<style>text{{font-family:{FONT}}}</style>'
            f'<g clip-path="url(#cAll)"><rect width="{w}" height="{h}" fill="#141414"/>'
            + (f'<rect width="{w}" height="{h}" fill="url(#gWall)"/><rect width="{w}" height="{h}" fill="url(#gGlow1)"/><rect width="{w}" height="{h}" fill="url(#gGlow2)"/>' if wall else "")
            + body + '</g></svg>\n')

def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def t(x, y, s, size=14, fill=TXT, weight=400, anchor="start", op=None, extra=""):
    o = f' opacity="{op}"' if op is not None else ""
    a = f' text-anchor="{anchor}"' if anchor != "start" else ""
    wgt = f' font-weight="{weight}"' if weight != 400 else ""
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}"{wgt}{a}{o}{extra}>{esc(s)}</text>'
def icon(name, x, y, s): return f'<use href="#i-{name}" x="{x}" y="{y}" width="{s}" height="{s}"/>'

def item(x, y, w, ic, title, sub, focused=False, hover=False, h=40):
    out = ""
    if focused: out += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{FOC}"/>'
    elif hover: out += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="#ffffff" fill-opacity=".1"/>'
    out += icon(ic, x + 8, y + (h - 26) / 2, 26)
    col = "#ffffff" if focused else TXT
    out += t(x + 42, y + 17, title, 14, col, 500 if focused else 400)
    out += t(x + 42, y + 33, sub, 12, col, op=.75)
    return out

def launcher(x, y, s=36):
    g = ""
    for r in range(3):
        for c in range(3):
            g += f'<rect x="{x + 9 + c*7}" y="{y + 9 + r*7}" width="4" height="4" rx="1.2" fill="{TXT}"/>'
    return f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="8" fill="#ffffff" fill-opacity=".06"/>' + g

def overflow(x, y, h=40):
    return (f'<rect x="{x}" y="{y}" width="28" height="{h}" rx="8" fill="#ffffff" fill-opacity=".06"/>'
            f'<path d="M{x+9} {y+h/2+3}l5-5 5 5" fill="none" stroke="{TXT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>')

# tray glyphs, 20x20 box at (x,y); colour None = coloured
def tray(kind, x, y, mono=None):
    c = lambda col: mono or col
    if kind == "mail":
        return (f'<g transform="translate({x},{y})"><rect x="1.5" y="4" width="17" height="12" rx="2" fill="{c("#f5c542")}"/>'
                f'<path d="M2.5 5.2l7.5 5.6 7.5-5.6" fill="none" stroke="#1e1e1e" stroke-width="1.5" stroke-linejoin="round"/>'
                f'<circle cx="16.5" cy="4.5" r="3.6" fill="{c("#e5484d")}" stroke="#1e1e1e" stroke-width="1.2"/></g>')
    if kind == "chat":
        return (f'<g transform="translate({x},{y})"><path d="M3.5 3h13a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H9l-4 3.2V15H3.5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z" fill="{c("#3fb950")}"/>'
                f'<circle cx="6.5" cy="9" r="1.3" fill="#1e1e1e"/><circle cx="10" cy="9" r="1.3" fill="#1e1e1e"/><circle cx="13.5" cy="9" r="1.3" fill="#1e1e1e"/></g>')
    if kind == "rec":
        return (f'<g transform="translate({x},{y})"><circle cx="10" cy="10" r="8" fill="none" stroke="{c("#e5484d")}" stroke-width="1.8"/>'
                f'<circle cx="10" cy="10" r="4.6" fill="{c("#e5484d")}"/></g>')
    if kind == "cloud":
        return (f'<g transform="translate({x},{y})"><path d="M5.5 16a4 4 0 0 1-.6-7.95A5.5 5.5 0 0 1 15.4 7.2 4.4 4.4 0 0 1 15 16z" fill="{c("#4c9aff")}"/>'
                f'<path d="M7.5 11.8l2 2 3.6-3.8" fill="none" stroke="#1e1e1e" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></g>')
    if kind == "vol":
        return (f'<g transform="translate({x},{y})" fill="none" stroke="{TXT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">'
                f'<path d="M3 7.5h3l4-3.5v12l-4-3.5H3z" fill="{TXT}"/><path d="M13 7a4 4 0 0 1 0 6M15.5 4.8a7 7 0 0 1 0 10.4"/></g>')
    if kind == "net":
        return (f'<g transform="translate({x},{y})" fill="none" stroke="{TXT}" stroke-width="1.6" stroke-linecap="round">'
                f'<path d="M2.5 8a11 11 0 0 1 15 0M5 11a7.2 7.2 0 0 1 10 0M7.6 14a3.4 3.4 0 0 1 4.8 0"/><circle cx="10" cy="16.6" r="1.1" fill="{TXT}" stroke="none"/></g>')

def panel(x, y, w, h=52): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{PANEL}" stroke="#ffffff" stroke-opacity=".07"/>'
def shadow_rect(x, y, w, h, rx=12, fill="#262626"):
    return (f'<rect x="{x}" y="{y+6}" width="{w}" height="{h}" rx="{rx}" fill="#000" opacity=".35"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="#ffffff" stroke-opacity=".09"/>')
def clock(xr, y):
    return t(xr, y + 22, "14:32", 14, TXT, 500, "end") + t(xr, y + 38, "Thu, Nov 12", 12, TXT, anchor="end", op=.75)

def write(name, s):
    with open(os.path.join(OUT, name), "w") as f: f.write(s)

ALL = list(ICONS)

# 1 hero ---------------------------------------------------------------
def hero():
    W, H = 1280, 220
    b = ""
    # faint window behind
    b += t(40, 62, "Desktop Extras for COSMIC™", 26, "#ffffff", 600)
    b += t(40, 90, "A Windows-style taskbar, coloured tray icons, Super+D and windows", 14, TXT, op=.8)
    b += t(40, 110, "that stay on their workspace, for the COSMIC desktop.", 14, TXT, op=.8)
    b += hero_panel(W, 150)
    return svg(W, H, b, ALL, wall=True, title="COSMIC panel with the taskbar, coloured tray icons and clock")

def hero_panel(W, py):
    b = ""
    b += panel(16, py, W - 32, 56)
    b += launcher(28, py + 10)
    x = 76; y = py + 8
    items = [("browser", "Release notes", "4 tabs", 170, 0),
             ("music", "Music", "▶ Song Title – Artist", 206, 0),
             ("chat", "(3) Team chat", "3 unread", 168, 0),
             ("term", "build.sh", "~/projects/demo", 172, 1),
             ("folder", "Downloads", "12 items", 150, 0)]
    for ic, ti, su, w, f in items:
        b += item(x, y, w, ic, ti, su, focused=bool(f)); x += w + 6
    b += overflow(x, y)
    tx = x + 28 + 26
    b += f'<rect x="{tx-13}" y="{py+16}" width="1" height="24" fill="#ffffff" opacity=".12"/>'
    for k in ("mail", "chat", "rec", "cloud", "vol"):
        b += tray(k, tx, py + 18); tx += 30
    b += clock(W - 32, py + 8)
    return b

# 1b social preview (Open Graph, 1200x630) --------------------------------
def social():
    W, H = 1200, 630
    b = t(W / 2, 245, "Desktop Extras for COSMIC™", 64, "#ffffff", 700, anchor="middle")
    b += t(W / 2, 305, "A Windows-style taskbar and more for the COSMIC desktop on Pop!_OS", 26, TXT, anchor="middle", op=.85)
    # the hero panel (1280 wide) scaled to fit with equal margins
    b += f'<g transform="translate(24 405) scale(.9)">{hero_panel(1280, 0)}</g>'
    return svg(W, H, b, ALL, wall=True, title="Desktop Extras for COSMIC™: a Windows-style taskbar for the COSMIC desktop")

# 2 taskbar close-up -----------------------------------------------------
def taskbar():
    W, H = 880, 140
    b = ""
    py = 66
    b += panel(16, py, W - 32, 56)
    y = py + 8; x = 28
    spec = [("browser", "Release notes", "4 tabs", 168, 0),
            ("music", "Music", "▶ Song Title – Artist", 206, 0),
            ("chat", "(3) Team chat", "3 unread", 166, 0),
            ("term", "build.sh", "~/projects/demo", 172, 1)]
    pos = []
    for ic, ti, su, w, f in spec:
        b += item(x, y, w, ic, ti, su, focused=bool(f)); pos.append((x, w)); x += w + 6
    b += overflow(x, y); ax = x + 14
    def call(lx, label, tx, ty):
        return (t(lx, 26, label, 12, MUTED, anchor="middle")
                + f'<path d="M{lx} 33V{(33+ty)/2-4}Q{lx} {(33+ty)/2} {lx+(tx-lx)*0.15} {(33+ty)/2}H{tx-(tx-lx)*0.15}Q{tx} {(33+ty)/2} {tx} {(33+ty)/2+4}V{ty}" fill="none" stroke="#8a8a8a" stroke-width="1"/>'
                + f'<circle cx="{tx}" cy="{ty}" r="2.4" fill="#8a8a8a"/>')
    bx, bw = pos[0]; b += call(bx + 60, "tab count", bx + 60, y - 3)
    bx, bw = pos[1]; b += call(bx + 100, "now playing", bx + 100, y - 3)
    bx, bw = pos[2]; b += call(bx + 70, "unread count", bx + 70, y - 3)
    bx, bw = pos[3]; b += call(bx + bw/2, "focused window", bx + bw/2, y - 3)
    b += call(ax + 40, "more windows", ax, y - 3)
    # tray hint at right
    return svg(W, H, b, ALL, title="Taskbar items with tab count, now playing, unread count, focused window and overflow")

# 3 preview ---------------------------------------------------------------
def preview():
    W, H = 880, 360
    b = ""
    py = 286
    b += panel(16, py, W - 32, 56)
    y = py + 8; x = 28
    spec = [("browser", "Release notes", "4 tabs", 168, 0, 0),
            ("term", "build.sh", "~/projects/demo", 172, 1, 0),
            ("code", "main.rs", "demo-project", 160, 0, 1),
            ("folder", "Downloads", "12 items", 150, 0, 0),
            ("mail", "Inbox", "5 unread", 140, 0, 0)]
    hx = 0
    for ic, ti, su, w, f, hv in spec:
        b += item(x, y, w, ic, ti, su, focused=bool(f), hover=bool(hv))
        if hv: hx = x + w / 2
        x += w + 6
    # popup
    pw, ph = 320, 236; px = hx - pw / 2; pyy = py - ph - 14
    b += shadow_rect(px, pyy, pw, ph, 14, "#262626")
    # miniature window (code editor)
    mx, my, mw, mh = px + 14, pyy + 14, pw - 28, 176
    b += f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="8" fill="#1b1d22" stroke="#ffffff" stroke-opacity=".08"/>'
    b += f'<path d="M{mx} {my+8}a8 8 0 0 1 8-8h{mw-16}a8 8 0 0 1 8 8v12H{mx}z" fill="#2c2f36"/>'
    for i, c in enumerate(("#5c5f66", "#5c5f66", "#5c5f66")):
        b += f'<circle cx="{mx+mw-14-i*14}" cy="{my+10}" r="3.5" fill="{c}"/>'
    b += f'<rect x="{mx+10}" y="{my+7}" width="70" height="6" rx="3" fill="#ffffff" fill-opacity=".25"/>'
    b += f'<rect x="{mx}" y="{my+20}" width="56" height="{mh-20}" fill="#22252b"/>'
    for i in range(6):
        b += f'<rect x="{mx+8}" y="{my+32+i*14}" width="{36 - (i%3)*8}" height="5" rx="2.5" fill="#ffffff" fill-opacity=".18"/>'
    cols = ["#c792ea", "#82aaff", "#c3e88d", "#ffcb6b", "#89ddff", "#f78c6c"]
    lines = [(0, 40, 0), (0, 90, 1), (14, 60, 2), (14, 120, 3), (28, 80, 4), (28, 50, 2), (14, 100, 1), (0, 20, 5), (0, 0, 0), (0, 70, 0), (14, 110, 3)]
    for i, (ind, ln, c) in enumerate(lines):
        if ln == 0: continue
        b += f'<rect x="{mx+66+ind}" y="{my+30+i*12.5}" width="{ln}" height="5" rx="2.5" fill="{cols[c]}" fill-opacity=".8"/>'
        b += f'<rect x="{mx+70+ind+ln}" y="{my+30+i*12.5}" width="{ln*0.5}" height="5" rx="2.5" fill="#ffffff" fill-opacity=".22"/>'
    b += t(hx, pyy + ph - 20, "main.rs — demo-project", 14, TXT, anchor="middle")
    # hover pointer
    cx, cy = hx + 62, y + 14
    b += f'<path d="M{cx} {cy}l0 17 4.5-4.2 3 6.6 2.6-1.2-3-6.4 6-.4z" fill="#fff" stroke="#111" stroke-width="1.2" stroke-linejoin="round"/>'
    b += t(36, 36, "Hover a window: live preview", 14, TXT, 600)
    b += t(36, 56, "Up to 5 frames/s while hovered,", 12, MUTED)
    b += t(36, 72, "stopped when you move away.", 12, MUTED)
    return svg(W, H, b, ALL, wall=True, title="Hover preview popup above a taskbar item")

# 4 menus ------------------------------------------------------------------
def menus():
    W, H = 880, 360
    b = ""
    mw, rh = 280, 36
    def menu(x, y, rows, heading):
        n_sep = sum(1 for r in rows if r[0] == "sep")
        n = len(rows) - n_sep
        h = 12 + n * rh + n_sep * 13
        out = t(x + 4, y - 14, heading, 13, MUTED, 500)
        out += shadow_rect(x, y, mw, h, 12, "#262626")
        cy = y + 6
        for r in rows:
            kind = r[0]
            if kind == "sep":
                out += f'<rect x="{x+12}" y="{cy+6}" width="{mw-24}" height="1" fill="#ffffff" fill-opacity=".1"/>'; cy += 13; continue
            label = r[1]
            if kind == "hover":
                out += f'<rect x="{x+6}" y="{cy}" width="{mw-12}" height="{rh}" rx="8" fill="#ffffff" fill-opacity=".09"/>'
            col = ACC_TXT if kind == "cur" else TXT
            if kind == "cur":
                out += f'<path d="M{x+18} {cy+18}l4 4 8-9" fill="none" stroke="{ACC_TXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
                out += t(x + 40, cy + 23, label, 14, col, 500)
                out += t(x + mw - 18, cy + 23, "current", 12, ACC_TXT, anchor="end", op=.8)
            elif kind == "back":
                out += f'<path d="M{x+25} {cy+12}l-6 6 6 6" fill="none" stroke="{TXT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
                out += t(x + 40, cy + 23, label, 14, col)
            else:
                out += t(x + 18 if kind != "ws" else x + 40, cy + 23, label, 14, col)
            if len(r) > 2 and r[2] == "sub":
                out += f'<path d="M{x+mw-24} {cy+12}l6 6-6 6" fill="none" stroke="{TXT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
            if len(r) > 2 and r[2] == "key":
                out += t(x + mw - 18, cy + 23, r[3], 12, MUTED, anchor="end")
            cy += rh
        return out, h
    m1 = [("n", "New window"), ("sep",), ("n", "Minimize"), ("n", "Maximize"), ("hover", "Move to workspace", "sub"), ("n", "Pin to app tray"), ("sep",), ("n", "Close window", "key", "middle-click")]
    m2 = [("back", "Back"), ("sep",), ("ws", "Workspace 1"), ("cur", "Work"), ("ws", "Music"), ("ws", "Workspace 4")]
    x1, x2, y0 = 80, 520, 70
    s1, h1 = menu(x1, y0, m1, "Right-click a window in the taskbar")
    s2, h2 = menu(x2, y0, m2, "Move to workspace")
    b += s1 + s2
    # connector arrow from the hovered row to menu 2
    ay = y0 + 6 + 36 + 13 + 36 * 3 / 1 + 18 - 36  # middle of hover row
    ay = y0 + 6 + rh + 13 + rh * 2 + rh / 2
    b += f'<path d="M{x1+mw+16} {ay}H{x2-22}" stroke="{ACC_TXT}" stroke-width="2" stroke-dasharray="1 0" fill="none"/><path d="M{x2-28} {ay-6}l7 6-7 6" fill="none" stroke="{ACC_TXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    b += t((x1 + mw + x2) / 2, ay - 12, "switches the menu", 12, MUTED, anchor="middle")
    b += t(x2 + 4, y0 + h2 + 26, "The current workspace keeps its place,", 12, MUTED)
    b += t(x2 + 4, y0 + h2 + 42, "so the entries never shift.", 12, MUTED)
    return svg(W, H, b, (), wall=True, title="Taskbar right-click menu and the Move to workspace page")

# 5 tray colours -------------------------------------------------------------
def traycol():
    W, H = 880, 150
    b = ""
    def strip(x, label, sub, mono):
        out = t(x, 34, label, 15, "#ffffff", 600) + t(x, 54, sub, 12, MUTED)
        pw = 340
        out += panel(x, 72, pw, 52)
        tx = x + 20
        for k in ("mail", "chat", "rec", "cloud"):
            out += tray(k, tx, 88, mono); tx += 34
        out += f'<rect x="{tx+2}" y="{86}" width="1" height="24" fill="#ffffff" opacity=".12"/>'
        tx += 18
        out += tray("net", tx, 88) + tray("vol", tx + 34, 88)
        out += clock(x + pw - 16, 72 + 4)
        return out
    b += strip(40, "Before", "Upstream: every icon in one flat colour", TXT)
    b += f'<path d="M{400} 98H{474}" stroke="{MUTED}" stroke-width="2"/><path d="M{468} 92l7 6-7 6" fill="none" stroke="{MUTED}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    b += strip(500, "After", "tray-color: icons keep their own colours", None)
    return svg(W, H, b, (), title="Tray icons before and after the tray-color patch")

# 6 ws-keeper ---------------------------------------------------------------
def wsk():
    W, H = 880, 300
    b = ""
    cw = 264; gap = 24; x0 = 16
    def win(x, y, ic, w=56, h=36):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4" fill="#2f3238" stroke="#ffffff" stroke-opacity=".14"/>'
                f'<rect x="{x}" y="{y}" width="{w}" height="7" rx="3" fill="#3b3f46"/>' + icon(ic, x + w/2 - 9, y + 11, 18))
    layouts = [
        ("Before", "your windows on workspaces 1–3", [["browser", "term"], ["code", "chat"], ["music", "mail"]], None),
        ("Login / compositor restart", "everything lands on workspace 1", [["browser", "term", "code", "chat", "music", "mail"], [], []], "#e5484d"),
        ("Workspace Keeper", "puts them back", [["browser", "term"], ["code", "chat"], ["music", "mail"]], "#3fb950"),
    ]
    for i, (h1, h2, wss, mark) in enumerate(layouts):
        cx = x0 + i * (cw + gap)
        b += f'<rect x="{cx}" y="16" width="{cw}" height="268" rx="12" fill="#1e1e1e" stroke="#ffffff" stroke-opacity=".07"/>'
        b += t(cx + 16, 44, h1, 14, "#ffffff", 600) + t(cx + 16, 63, h2, 12, MUTED)
        for j, ws in enumerate(wss):
            by = 84 + j * 64; bx = cx + 40; bw = cw - 56; bh = 54
            active = j == 0
            b += t(cx + 22, by + bh/2 + 5, str(j + 1), 13, TXT if ws else MUTED, 600, "middle")
            b += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="6" fill="#171a22" stroke="#ffffff" stroke-opacity="{.16 if ws else .07}"/>'
            if len(ws) > 3:
                for k, ic in enumerate(ws):
                    b += win(bx + 10 + k * 24, by + 8 + (k % 3) * 4, ic, 46, 30)
            else:
                for k, ic in enumerate(ws):
                    b += win(bx + 10 + k * 64, by + 9, ic)
            if not ws:
                b += t(bx + bw/2, by + bh/2 + 4, "empty", 12, MUTED, anchor="middle", op=.7)
        if mark == "#3fb950":
            b += f'<circle cx="{cx+cw-24}" cy="40" r="10" fill="{mark}"/><path d="M{cx+cw-29} 40l3.5 3.5 6.5-7" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        elif mark:
            b += f'<circle cx="{cx+cw-24}" cy="40" r="10" fill="{mark}"/><path d="M{cx+cw-24} 34.5v6.5" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/><circle cx="{cx+cw-24}" cy="45" r="1.3" fill="#fff"/>'
        if i < 2:
            ax = cx + cw + 3
            b += f'<circle cx="{ax+gap/2-3}" cy="150" r="13" fill="#2a2a2a" stroke="#ffffff" stroke-opacity=".12"/><path d="M{ax+gap/2-7} 145l5 5-5 5" fill="none" stroke="{TXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    return svg(W, H, b, ALL, title="Workspace Keeper moves windows back to their workspaces after a login or compositor restart")

# 7 show desktop -------------------------------------------------------------
def showd():
    W, H = 880, 260
    b = ""
    sw, sh = 220, 138; gap = 90; x0 = 20; y0 = 30
    def screen(x, state):
        cid = f"cS{int(x)}"
        out = f'<clipPath id="{cid}"><rect x="{x}" y="{y0}" width="{sw}" height="{sh}" rx="10"/></clipPath><g clip-path="url(#{cid})">'
        out += f'<rect x="{x}" y="{y0}" width="{sw}" height="{sh}" fill="url(#gWall)"/><rect x="{x}" y="{y0}" width="{sw}" height="{sh}" fill="url(#gGlow1)"/>'
        wins = [("browser", 14, 12, 118, 82), ("code", 84, 30, 120, 78)]
        if state != "min":
            for ic, wx, wy, ww, wh in wins:
                out += (f'<rect x="{x+wx}" y="{y0+wy}" width="{ww}" height="{wh}" rx="5" fill="#2a2d33" stroke="#ffffff" stroke-opacity=".15"/>'
                        f'<rect x="{x+wx}" y="{y0+wy}" width="{ww}" height="12" rx="4" fill="#383c44"/>' + icon(ic, x + wx + ww/2 - 12, y0 + wy + 30, 24))
        # mini panel
        out += f'<rect x="{x}" y="{y0+sh-22}" width="{sw}" height="22" fill="#1e1e1e"/>'
        for k, ic in enumerate(("browser", "code")):
            ix = x + 8 + k * 54
            foc = state != "min" and k == 1
            if foc: out += f'<rect x="{ix}" y="{y0+sh-19}" width="50" height="16" rx="4" fill="{FOC}"/>'
            out += icon(ic, ix + 3, y0 + sh - 17, 12)
            out += f'<rect x="{ix+19}" y="{y0+sh-13}" width="26" height="4" rx="2" fill="#ffffff" fill-opacity="{.8 if foc else .4}"/>'
        out += f'<rect x="{x+sw-34}" y="{y0+sh-13}" width="26" height="4" rx="2" fill="#ffffff" fill-opacity=".4"/>'
        out += '</g>' + f'<rect x="{x}" y="{y0}" width="{sw}" height="{sh}" rx="10" fill="none" stroke="#ffffff" stroke-opacity=".12"/>'
        return out
    def keys(cx, cy, label):
        out = ""
        # Super cap 46, plus, D cap 24
        sx = cx - 40
        for kx, kw, kt in ((sx, 46, "Super"), (sx + 56, 24, "D")):
            out += (f'<rect x="{kx}" y="{cy+2}" width="{kw}" height="24" rx="5" fill="#0d0d0d"/>'
                    f'<rect x="{kx}" y="{cy}" width="{kw}" height="23" rx="5" fill="#33363b" stroke="#ffffff" stroke-opacity=".18"/>'
                    + t(kx + kw/2, cy + 16, kt, 11, "#ffffff", 600, "middle"))
        out += t(sx + 51, cy + 16, "+", 12, MUTED, anchor="middle")
        out += f'<path d="M{cx-32} {cy+44}H{cx+28}" stroke="{ACC_TXT}" stroke-width="2"/><path d="M{cx+22} {cy+38}l7 6-7 6" fill="none" stroke="{ACC_TXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
        out += t(cx, cy + 70, label, 12, MUTED, anchor="middle")
        return out
    caps = [("Windows open", "you are working"), ("Desktop visible", "windows wait in the taskbar"), ("Windows back", "same window in focus")]
    for i, st in enumerate(("open", "min", "back")):
        x = x0 + i * (sw + gap)
        b += screen(x, st)
        b += t(x + sw/2, y0 + sh + 30, caps[i][0], 14, "#ffffff", 600, "middle")
        b += t(x + sw/2, y0 + sh + 49, caps[i][1], 12, MUTED, anchor="middle")
        if i < 2:
            b += keys(x + sw + gap/2, y0 + 34, "press" if i == 0 else "press again")
    return svg(W, H, b, ("browser", "code"), wall=False, title="Super+D minimizes the windows of the workspace, a second press brings them back").replace('<defs>', '<defs>' + WALL, 1)

# 8-10 Text Editor (markdown-preview patches) ------------------------------------
MONO = "'Noto Sans Mono', 'DejaVu Sans Mono', monospace"
WARN = "#f0a030"; ADD = "#3fb950"; DEL = "#e5484d"
# white-space:pre keeps leading and repeated spaces (indentation, aligned tables)
def mono(x, y, s, size=11.5, fill=TXT, **kw): return t(x, y, s, size, fill, extra=f' style="font-family:{MONO};white-space:pre"', **kw)

def view_icon(kind, x, y, col):
    # 16x16 glyph at (x,y): Source = text lines, Preview = rendered page, Split = two columns
    st = f'fill="none" stroke="{col}" stroke-width="1.5" stroke-linecap="round"'
    if kind == "source": return f'<path d="M{x+2} {y+3}h12M{x+2} {y+7}h8M{x+2} {y+11}h12M{x+2} {y+15}h6" {st}/>'
    if kind == "preview": return (f'<rect x="{x+1.5}" y="{y+1.5}" width="13" height="14" rx="2" {st}/>'
                                  f'<path d="M{x+4.5} {y+5.5}h7" stroke="{col}" stroke-width="2.2" stroke-linecap="round"/><path d="M{x+4.5} {y+9.5}h7M{x+4.5} {y+12.5}h4" {st}/>')
    return f'<rect x="{x+1}" y="{y+1.5}" width="14" height="14" rx="2" {st}/><path d="M{x+8} {y+2}v13" {st}/>'

def pill(x, y, left, right, col):
    lw = 10 + len(left) * 6.1; rw = 10 + len(right) * 6.1
    return (f'<g><rect x="{x}" y="{y}" width="{lw+rw}" height="20" rx="3" fill="{col}"/><path d="M{x+3} {y}h{lw-3}v20h-{lw-3}a3 3 0 0 1-3-3v-14a3 3 0 0 1 3-3z" fill="#555"/>'
            + t(x + lw/2, y + 14, left, 11, "#fff", anchor="middle") + t(x + lw + rw/2, y + 14, right, 11, "#fff", anchor="middle") + '</g>'), lw + rw

def app_frame(W, H, tabs, view, nav=0):
    # tabs=None: no tab row (the caller draws its own, e.g. one per view)
    """Text Editor window as the app looks today: header bar with the sidebar button, File / Edit / View
    and the view buttons, tabs with icon, close button and +, and an optional project sidebar `nav` px wide.
    tabs = [(label, active, unsaved)]. Returns (body, x, y, w, h) of the area under the tabs."""
    wx, wy, ww, wh = 16, 16, W - 32, H - 32
    b = shadow_rect(wx, wy, ww, wh, 12, "#1b1b1b")
    b += f'<path d="M{wx} {wy+12}a12 12 0 0 1 12-12h{ww-24}a12 12 0 0 1 12 12v34H{wx}z" fill="#262626"/>'
    # sidebar button, then the menus
    b += (f'<rect x="{wx+17}" y="{wy+17}" width="14" height="12" rx="2" fill="none" stroke="{TXT}" stroke-width="1.4"/>'
          f'<rect x="{wx+19}" y="{wy+19}" width="3.5" height="8" fill="{TXT}"/>')
    for lab, mx in (("File", 56), ("Edit", 102), ("View", 150)):
        b += t(wx + mx, wy + 28, lab, 13.5, TXT)
    # window controls: minimize, maximize, close
    cx = wx + ww - 22; cy = wy + 23
    st = f'fill="none" stroke="{TXT}" stroke-width="1.5" stroke-linecap="round"'
    b += f'<path d="M{cx-4} {cy-4}l8 8M{cx+4} {cy-4}l-8 8" {st}/>'
    b += f'<path d="M{cx-36} {cy+4}l8-8M{cx-36} {cy+4}v-3.5M{cx-36} {cy+4}h3.5M{cx-28} {cy-4}h-3.5M{cx-28} {cy-4}v3.5" {st}/>'
    b += f'<path d="M{cx-68} {cy+3}h8" {st}/>'
    # Markdown view buttons in the app's order: Source, Split, Preview (view=None: a tab without
    # them, e.g. a compare tab)
    bx = wx + ww - 120 - 3 * 34
    for i, kind in enumerate(("source", "split", "preview") if view else ()):
        on = kind == view; x = bx + i * 34
        if on: b += f'<rect x="{x}" y="{wy+9}" width="30" height="28" rx="8" fill="{ACC}"/>'
        b += view_icon(kind, x + 7, wy + 14.5, "#ffffff" if on else TXT)
    py = wy + 46
    if nav:
        b += f'<rect x="{wx}" y="{py}" width="{nav}" height="{wy+wh-py}" fill="#202020"/><rect x="{wx+nav}" y="{py}" width="1" height="{wy+wh-py}" fill="#ffffff" fill-opacity=".08"/>'
    x0 = wx + nav; cw0 = ww - nav
    if tabs is not None: b += tab_row(x0, py, tabs)[0]
    return b, x0, py + 34, cw0, wy + wh - py - 34

def tab_row(x0, py, tabs):
    """Tabs as the app draws them: icon, label (" •" when unsaved), close button, accent line under the
    active one, then +. Returns (body, {label: x}, x after the +)."""
    b = ""; pos = {}; x = x0 + 10
    for lab, on, dirty in tabs:
        label = lab + (" •" if dirty else "")
        tw = 70 + len(label) * 7.4
        b += file_icon(x + 10, py + 9, TXT if on else MUTED)
        b += t(x + 32, py + 22, label, 12.5, TXT if on else MUTED, 500 if on else 400)
        b += f'<path d="M{x+tw-20} {py+13}l7 7M{x+tw-13} {py+13}l-7 7" fill="none" stroke="{TXT if on else MUTED}" stroke-width="1.4" stroke-linecap="round"/>'
        if on: b += f'<rect x="{x}" y="{py+31}" width="{tw}" height="2.5" rx="1" fill="{ACC_TXT}"/>'
        pos[lab] = x; x += tw + 4
    b += f'<path d="M{x+12} {py+17}h10M{x+17} {py+12}v10" stroke="{TXT}" stroke-width="1.6" stroke-linecap="round"/>'
    return b, pos, x + 34

def file_icon(x, y, col):
    # 12x15 text-file glyph at (x, y)
    return (f'<path d="M{x+.7} {y+.7}h7l3.6 3.6v10H{x+.7}z" fill="none" stroke="{col}" stroke-width="1.3" stroke-linejoin="round"/>'
            f'<path d="M{x+3} {y+7}h6M{x+3} {y+10}h6" stroke="{col}" stroke-width="1.1"/>')

def alert(x, y, w, kind, col, body):
    """GitHub alert as the preview draws it: a coloured bar, the bold title in that colour, then the text."""
    return (f'<rect x="{x}" y="{y}" width="4" height="46" fill="{col}"/>'
            + t(x + 16, y + 17, kind, 13.5, col, 700) + t(x + 16, y + 38, body, 13.5)), 46

def checkbox(x, y, done):
    out = f'<rect x="{x}" y="{y-11}" width="13" height="13" rx="3" fill="{ACC if done else "none"}" stroke="{ACC if done else MUTED}" stroke-width="1.4"/>'
    if done: out += f'<path d="M{x+2.8} {y-4.7}l2.8 2.8 4.6-5.2" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    return out

def texteditor():
    W, H = 880, 460
    b, x0, py, ww, ph = app_frame(W, H, [("README.md", 1, 0), ("notes.md", 0, 1)], "split")
    half = ww / 2
    b += f'<rect x="{x0+half}" y="{py}" width="1" height="{ph}" fill="#ffffff" fill-opacity=".1"/>'
    G = "#c3e88d"; Y = "#ffcb6b"
    src = [('<p align="center">', G), ('  <img src="logo.svg" width="64">', G), ('</p>', G), ("", None),
           ("# Demo project", ACC_TXT), ("", None),
           ("![build](badge/build.svg)", Y), ("![license](badge/mit.svg)", Y), ("![release](badge/v1.2.svg)", Y), ("", None),
           ("> [!NOTE]", "#82aaff"), ("> Needs a config file.", "#82aaff"), ("", None),
           ("<details>", G), ("<summary>Details</summary>", G), ("</details>", G), ("", None),
           ("- [x] Write the docs", TXT), ("- [ ] Release 2.0", TXT)]
    for i, (line, col) in enumerate(src):
        ly = py + 20 + i * 15.6
        b += t(x0 + 36, ly, str(i + 1), 10, MUTED, anchor="end", op=.6)
        if line: b += mono(x0 + 46, ly, line, 11.5, col)
    rx = x0 + half + 24; rw = half - 48; cx = rx + rw / 2; y = py + 18
    # centred logo + title
    b += (f'<rect x="{cx-24}" y="{y}" width="48" height="48" rx="12" fill="{ACC}"/><path d="M{cx-9} {y+16}l-7 8 7 8M{cx+9} {y+16}l7 8-7 8" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>')
    y += 82; b += t(rx, y, "Demo project", 22, "#ffffff", 600)
    b += f'<rect x="{rx}" y="{y+9}" width="{rw}" height="1" fill="#ffffff" fill-opacity=".12"/>'
    y += 24; x = rx
    for l, r, c in (("build", "passing", "#2ea043"), ("license", "MIT", "#0067B8"), ("release", "v1.2", "#8957e5")):
        g, w = pill(x, y, l, r, c); b += g; x += w + 6
    y += 36
    # Text selected in the preview: a translucent accent behind text that keeps its colour
    b += f'<rect x="{rx+14}" y="{y+25}" width="128" height="18" rx="2" fill="{ACC}" fill-opacity=".4"/>'
    g, h = alert(rx, y, rw, "Note", "#4c9aff", "Needs a config file."); b += g
    y += h + 30
    b += f'<path d="M{rx+2} {y-9}l6 4.5-6 4.5z" fill="{TXT}"/>' + t(rx + 16, y, "Details", 13)
    for done, line in ((1, "Write the docs"), (0, "Release 2.0")):
        y += 26
        b += checkbox(rx, y, done) + t(rx + 20, y, line, 13)
    return svg(W, H, b, (), wall=True, title="COSMIC Text Editor in Split view: Markdown source on the left, the rendered preview with badges, a note with selected text and a task list on the right")

def editor_hero():
    W, H = 1200, 800
    NAV = 210
    b, x0, py, ww, ph = app_frame(W, H, [("garden-plan.md", 1, 1), ("todo.md", 0, 0)], "split", nav=NAV)
    # project sidebar: a folder of notes (folders first, as the app sorts them)
    nx = x0 - NAV; ny = py - 34 + 8; rh = 32
    tree = [(0, "dir-open", "notes"), (1, "dir-open", "garden"), (2, "file", "garden-plan.md"), (2, "file", "seed-list.md"),
            (1, "dir", "journal"), (1, "dir", "recipes"), (1, "file", "reading-list.md"), (1, "file", "todo.md")]
    for i, (lvl, kind, name) in enumerate(tree):
        ry = ny + i * rh; ix = nx + 14 + lvl * 16; on = name == "garden-plan.md"
        if on: b += f'<rect x="{nx+6}" y="{ry}" width="{NAV-12}" height="{rh-2}" rx="8" fill="{ACC}"/>'
        col = "#ffffff" if on else TXT
        if kind == "dir-open": b += f'<path d="M{ix+2} {ry+12}l5 5 5-5" fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        elif kind == "dir": b += f'<path d="M{ix+5} {ry+10}l5 5-5 5" fill="none" stroke="{col}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        else: b += file_icon(ix + 1, ry + 7.5, col)
        b += t(ix + 22, ry + 20, name, 13, col, 500 if on else 400)
    # outline panel left of the tab, the heading above the cursor highlighted
    OUT = 136
    b += f'<rect x="{x0+OUT}" y="{py}" width="1" height="{ph}" fill="#ffffff" fill-opacity=".08"/>'
    for i, (lvl, name) in enumerate(((0, "Garden plan"), (1, "Beds"), (1, "Tasks"), (1, "Schedule"))):
        ry = py + 8 + i * 34
        if name == "Schedule": b += f'<rect x="{x0}" y="{ry}" width="{OUT}" height="34" fill="{ACC}"/>'
        b += t(x0 + 14 + lvl * 12, ry + 22, name, 13, "#ffffff" if name == "Schedule" else TXT)
    # source
    sx = x0 + OUT + 1; SW = 412
    b += f'<rect x="{sx+SW}" y="{py}" width="1" height="{ph}" fill="#ffffff" fill-opacity=".1"/>'
    H1 = ACC_TXT; Q = "#82aaff"; Y = "#ffcb6b"; G = "#c3e88d"
    lines = [[("# Garden plan", H1)], [], [("> [!TIP]", Q)], [("> Water early, before the sun is up.", Q)], [],
             [("## Beds", H1)], [("- Vegetables", TXT)], [("  - Tomatoes", TXT)], [("  - ", TXT), ("**Runner beans**", Y)], [("- Herbs", TXT)], [],
             [("## Tasks", H1)], [("- [x] Order seeds", TXT)], [("- [x] Build the raised bed", TXT)], [("- [ ] Mulch the paths", TXT)], [],
             [("## Schedule", H1)], [("| Week | Job           | Hours |", G)], [("| ---: | ------------- | ----: |", MUTED)],
             [("|   12 | Sow indoors   |     2 |", G)], [("|   15 | Plant out     |     4 |", G)], [("|   18 | First harvest |     1 |", G)], [],
             [("```", TXT), ("mermaid", Y)], [("flowchart LR", TXT)], [("  Sow --> Plant --> Harvest", TXT)], [("```", TXT)], [],
             [("/ta", TXT)]]
    ly0 = py + 22; lh = 19; tx = sx + 46; cw = 6.95
    cur = len(lines) - 1
    b += f'<rect x="{sx}" y="{ly0 + cur*lh - 14}" width="{SW}" height="{lh}" fill="#ffffff" fill-opacity=".04"/>'
    for i, runs in enumerate(lines):
        ly = ly0 + i * lh
        b += t(sx + 34, ly, str(i + 1), 10, MUTED, anchor="end", op=.6)
        x = tx
        for s, col in runs:
            b += mono(x, ly, s, 11.5, col); x += len(s) * cw
    cy = ly0 + cur * lh
    b += f'<rect x="{tx + 3*cw + 1}" y="{cy-12}" width="1.6" height="15" fill="{TXT}"/>'
    # "/ta" filters the "/" menu to Task list and Table
    rows = [("Task list", "Ctrl + Enter", "acc"), ("Table", "|", "")]
    mx, my, mw = tx - 12, cy + 10, 250
    _, mh = popup_rows(0, 0, mw, rows)
    b += shadow_rect(mx, my, mw, mh, 12, "#262626")
    g, _ = popup_rows(mx, my, mw, rows); b += g
    # rendered preview
    rx = sx + SW + 28; rw = x0 + ww - rx - 28; y = py + 38
    b += t(rx, y, "Garden plan", 26, "#ffffff")
    y += 20
    g, h = alert(rx, y, rw, "Tip", ADD, "Water early, before the sun is up."); b += g
    y += h + 40
    def h2(y, s): return t(rx, y, s, 20, "#ffffff")
    b += h2(y, "Beds")
    for lvl, s, bold in ((0, "Vegetables", 0), (1, "Tomatoes", 0), (1, "Runner beans", 1), (0, "Herbs", 0)):
        y += 25; lx = rx + 6 + lvl * 22
        b += (f'<circle cx="{lx+3}" cy="{y-4.5}" r="2.6" fill="{TXT}"/>' if lvl == 0 else
              f'<circle cx="{lx+3}" cy="{y-4.5}" r="2.4" fill="none" stroke="{TXT}" stroke-width="1.2"/>')
        b += t(lx + 16, y, s, 13.5, "#ffffff" if bold else TXT, 700 if bold else 400)
    y += 42; b += h2(y, "Tasks")
    for done, s in ((1, "Order seeds"), (1, "Build the raised bed"), (0, "Mulch the paths")):
        y += 26
        b += checkbox(rx + 4, y, done) + t(rx + 26, y, s, 13.5)
    y += 42; b += h2(y, "Schedule")
    # table: header, rule, rows with lines between; numbers right-aligned as the source says
    cols = [(rx + 14, 46, "end"), (rx + 84, 0, "start"), (rx + 250, 0, "end")]
    rows = [("Week", "Job", "Hours"), ("12", "Sow indoors", "2"), ("15", "Plant out", "4"), ("18", "First harvest", "1")]
    tw = 270; y += 14
    for r, cells in enumerate(rows):
        ry = y + r * 30
        if r: b += f'<rect x="{rx}" y="{ry}" width="{tw}" height="1" fill="#ffffff" fill-opacity="{.22 if r == 1 else .1}"/>'
        for (cx, cwid, anc), s in zip(cols, cells):
            b += t(cx + cwid if anc == "end" and cwid else cx, ry + 20, s, 13.5, "#ffffff" if r == 0 else TXT, 600 if r == 0 else 400, anc)
    y += len(rows) * 30 + 16
    # Mermaid flowchart as the preview draws it: grey box, dark nodes, light lines
    bh = 74
    b += f'<rect x="{rx}" y="{y}" width="{rw}" height="{bh}" rx="3" fill="#333333"/>'
    nw, nh, gap = 92, 36, (rw - 24 - 3 * 92) / 2
    for i, s in enumerate(("Sow", "Plant", "Harvest")):
        nx_ = rx + 12 + i * (nw + gap); ny_ = y + (bh - nh) / 2
        b += f'<rect x="{nx_}" y="{ny_}" width="{nw}" height="{nh}" rx="3" fill="#1f1f1f" stroke="#cccccc" stroke-width="1"/>'
        b += t(nx_ + nw / 2, ny_ + 23, s, 13, "#ffffff", anchor="middle")
        if i < 2:
            ax = nx_ + nw; ay = y + bh / 2
            b += f'<path d="M{ax} {ay}H{ax+gap-2}" stroke="#cccccc" stroke-width="1.4"/><path d="M{ax+gap-8} {ay-4}l7 4-7 4z" fill="#cccccc"/>'
    return svg(W, H, b, (), wall=True, title="COSMIC Text Editor as a Markdown notes app: a folder of notes in the sidebar, the heading outline, Markdown source with the / menu, and the live preview with a tip, a nested list, ticked tasks, an aligned table and a Mermaid diagram")

def btn(x, y, label, primary=False):
    w = 20 + len(label) * 7
    return (f'<rect x="{x}" y="{y}" width="{w}" height="26" rx="13" fill="{ACC if primary else "#ffffff"}"' + ("" if primary else ' fill-opacity=".1"') + '/>'
            + t(x + w/2, y + 17, label, 12, "#ffffff", 500, "middle")), w

def callout(x, y, label, col):
    w = 16 + len(label) * 6.6
    return (f'<rect x="{x}" y="{y-13}" width="{w}" height="20" rx="10" fill="{col}" fill-opacity=".16" stroke="{col}" stroke-opacity=".6"/>'
            + t(x + w/2, y + 1, label, 11, col, 500, "middle")), w

def changes():
    W, H = 880, 440
    b, x0, py, ww, ph = app_frame(W, H, [("README.md", 0, 0), ("notes.md", 1, 1)], "source")
    # non-modal bar
    b += f'<rect x="{x0}" y="{py}" width="{ww}" height="40" fill="{WARN}" fill-opacity=".14"/><rect x="{x0}" y="{py+39}" width="{ww}" height="1" fill="{WARN}" fill-opacity=".4"/>'
    b += (f'<circle cx="{x0+22}" cy="{py+20}" r="8" fill="none" stroke="{WARN}" stroke-width="1.6"/><path d="M{x0+22} {py+15.5}v5.5" stroke="{WARN}" stroke-width="1.8" stroke-linecap="round"/><circle cx="{x0+22}" cy="{py+24.3}" r="1.1" fill="{WARN}"/>'
          + t(x0 + 40, py + 25, "notes.md was changed on disk.", 13, TXT))
    bx = x0 + ww - 12
    for lab, prim in (("Compare", 0), ("Keep mine", 0), ("Reload", 1)):
        w = 20 + len(lab) * 7; bx -= w
        g, _ = btn(bx, py + 7, lab, prim); b += g; bx -= 8
    lines = [("# Meeting notes", ACC_TXT, None), ("", None, None), ("## Agenda", ACC_TXT, None),
             ("- Review the release plan", TXT, "saved"), ("- Pick a date for the demo", TXT, "saved"),
             ("", None, None), ("## Decisions", ACC_TXT, None),
             ("- Ship version 1.3 on Friday", TXT, "unsaved", ["1.3", "Friday"]),
             ("- Move the docs to the wiki", TXT, "unsaved", ["wiki"]),
             ("", None, "del"),
             ("## Next steps", ACC_TXT, None), ("- [ ] Send the summary", TXT, None), ("- [ ] Book a room", TXT, None)]
    ly0 = py + 66; lh = 19; cw = 6.95; tx = x0 + 62
    for i, ln in enumerate(lines):
        line, col, mark = ln[:3]
        ly = ly0 + i * lh
        if mark == "unsaved":
            for word in ln[3]:
                k = line.index(word)
                b += f'<rect x="{tx + k*cw - 1}" y="{ly-12}" width="{len(word)*cw + 2}" height="16" rx="2" fill="{WARN}" fill-opacity=".22"/>'
        if mark in ("saved", "unsaved"):
            b += f'<rect x="{x0+12}" y="{ly-13}" width="3" height="{lh}" fill="{ADD if mark == "saved" else WARN}"/>'
        if mark == "del":  # removed line sits between this line and the one above
            b += f'<rect x="{x0+9}" y="{ly-16}" width="10" height="3" rx="1" fill="{WARN}"/>'
        b += t(x0 + 48, ly, str(i + 1), 10, MUTED, anchor="end", op=.6)
        if line: b += mono(tx, ly, line, 11.5, col)
    # callouts
    cxr = x0 + 470
    for idx, lab, col in ((3.5, "saved this session", ADD), (7.5, "unsaved", WARN), (9.2, "line deleted (unsaved)", WARN)):
        ly = ly0 + idx * lh - 4
        g, w = callout(cxr, ly, lab, col)
        b += f'<path d="M{cxr-8} {ly-3}H{x0+400}" stroke="{col}" stroke-opacity=".5" stroke-dasharray="3 3"/>' + g
    return svg(W, H, b, (), wall=True, title="COSMIC Text Editor marks unsaved and saved changes in the gutter and offers Reload, Keep mine or Compare when the file changes on disk")

def compare():
    W, H = 880, 430
    b, x0, py, ww, ph = app_frame(W, H, [("notes.md", 0, 1), ("notes.md ↔ saved", 1, 0)], None)
    half = ww / 2
    b += f'<rect x="{x0}" y="{py}" width="{ww}" height="28" fill="#ffffff" fill-opacity=".03"/>'
    b += t(x0 + 16, py + 19, "Saved on disk", 12, MUTED, 600) + t(x0 + half + 16, py + 19, "Current (unsaved)", 12, MUTED, 600)
    b += f'<rect x="{x0+half}" y="{py}" width="1" height="{ph}" fill="#ffffff" fill-opacity=".1"/>'
    # rows: (left_no, left, right_no, right, kind) kind: c context, d removed, m modified
    rows = [(1, "# Meeting notes", 1, "# Meeting notes", "c"), (2, "", 2, "", "c"), (3, "## Agenda", 3, "## Agenda", "c"),
            (4, "- Review the release plan", 4, "- Review the release plan", "c"), (5, "- Pick a date for the demo", 5, "- Pick a date for the demo", "c"),
            (6, "", 6, "", "c"), (7, "## Decisions", 7, "## Decisions", "c"),
            (8, "- Ship version 1.2 next week", 8, "- Ship version 1.3 on Friday", "m"),
            (9, "- Move the docs to the website", 9, "- Move the docs to the wiki", "m"),
            (10, "- Keep the old theme", None, "", "d"),
            (11, "", 10, "", "c"), (12, "## Next steps", 11, "## Next steps", "c"),
            (13, "- [ ] Send the summary", 12, "- [ ] Send the summary", "c"), (14, "- [ ] Book a room", 13, "- [ ] Book a room", "c")]
    y0 = py + 50; lh = 19
    for i, (ln, lt, rn, rt, k) in enumerate(rows):
        y = y0 + i * lh
        for side, no, txt in ((0, ln, lt), (1, rn, rt)):
            sx = x0 + side * half
            tint = None
            if k == "m": tint = DEL if side == 0 else ADD
            if k == "d" and side == 0: tint = DEL
            if tint:
                b += f'<rect x="{sx+1}" y="{y-14}" width="{half-2}" height="{lh}" fill="{tint}" fill-opacity=".16"/>'
                b += t(sx + 46, y, "−" if tint == DEL else "+", 12, tint, 600)
            elif no is None:
                b += f'<rect x="{sx+1}" y="{y-14}" width="{half-2}" height="{lh}" fill="#ffffff" fill-opacity=".025"/>'
            if no is not None: b += t(sx + 34, y, str(no), 10, MUTED, anchor="end", op=.6)
            if txt: b += mono(sx + 60, y, txt, 11.5, ACC_TXT if txt.startswith("#") else TXT)
    return svg(W, H, b, (), wall=True, title="COSMIC Text Editor compares the unsaved text with the saved file side by side")

def views():
    W, H = 880, 460
    b, x0, py, ww, ph = app_frame(W, H, None, "source")
    gap = 6; vw = (ww - gap) / 2; ty = py - 34
    b += f'<rect x="{x0+vw}" y="{ty}" width="{gap}" height="{ph+34}" fill="#1b1b1b"/><rect x="{x0+vw+gap/2-.5}" y="{ty}" width="1" height="{ph+34}" fill="#ffffff" fill-opacity=".1"/>'
    b += f'<rect x="{x0}" y="{ty}" width="{vw}" height="2" fill="{ACC}"/>'  # active view
    tabx = {}
    for vx, tabs in ((x0, [("notes.md", 1, 0), ("todo.md", 0, 0)]), (x0 + vw + gap, [("notes-v2.md", 1, 1)])):
        g, pos, _ = tab_row(vx, ty, tabs); b += g; tabx.update(pos)
    left = ["# Meeting notes", "", "## Agenda", "- Review the release plan", "- Pick a date for the demo", "",
            "## Decisions", "- Ship version 1.2 next week", "- Move the docs to the website", "",
            "## Next steps", "- [ ] Send the summary", "- [ ] Book a room"]
    right = left[:11] + ["- [ ] Send the summary today", "- [ ] Book a bigger room", "- [ ] Invite the design team"]
    ly0 = py + 26; lh = 19
    for vx, lines in ((x0, left), (x0 + vw + gap, right)):
        for i, line in enumerate(lines):
            ly = ly0 + i * lh
            b += t(vx + 34, ly, str(i + 1), 10, MUTED, anchor="end", op=.6)
            if line: b += mono(vx + 46, ly, line, 11.5, ACC_TXT if line.startswith("#") else TXT)
    # tab right-click menu on notes-v2.md
    mx = tabx["notes-v2.md"] + 30; my = ty + 26; mw, rh = 224, 28
    rows = [("n", "Close all"), ("n", "Close others"), ("n", "Close tabs to the right"), ("sep",),
            ("n", "Move to other view"), ("hover", "Clone to other view"), ("sep",), ("n", "Compare with", "sub")]
    mh = 12 + sum(13 if r[0] == "sep" else rh for r in rows)
    b += shadow_rect(mx, my, mw, mh, 12, "#262626")
    cy = my + 6
    for r in rows:
        if r[0] == "sep":
            b += f'<rect x="{mx+12}" y="{cy+6}" width="{mw-24}" height="1" fill="#ffffff" fill-opacity=".1"/>'; cy += 13; continue
        if r[0] == "hover": b += f'<rect x="{mx+6}" y="{cy}" width="{mw-12}" height="{rh}" rx="8" fill="#ffffff" fill-opacity=".09"/>'
        b += t(mx + 18, cy + 19, r[1], 13)
        if len(r) > 2: b += f'<path d="M{mx+mw-22} {cy+9}l5 5-5 5" fill="none" stroke="{TXT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        cy += rh
    return svg(W, H, b, (), wall=True, title="COSMIC Text Editor with two views side by side, each with its own tabs, and the tab menu to move, clone or compare a tab")

def popup_rows(x, y, w, rows, rh=32):
    """Menu rows in a popup. rows = (label, hint, state); state "", "acc" (picked with keys), "hover" or "sep"."""
    out = ""; cy = y + 6
    for lab, hint, st in rows:
        if st == "sep":
            out += f'<rect x="{x+12}" y="{cy+6}" width="{w-24}" height="1" fill="#ffffff" fill-opacity=".1"/>'; cy += 13; continue
        if st == "acc": out += f'<rect x="{x+6}" y="{cy}" width="{w-12}" height="{rh}" rx="8" fill="{ACC}"/>'
        if st == "hover": out += f'<rect x="{x+6}" y="{cy}" width="{w-12}" height="{rh}" rx="8" fill="#ffffff" fill-opacity=".09"/>'
        out += t(x + 18, cy + rh/2 + 5, lab, 13, "#ffffff" if st == "acc" else TXT, 500 if st == "acc" else 400)
        if hint == "sub":
            out += f'<path d="M{x+w-22} {cy+rh/2-5}l5 5-5 5" fill="none" stroke="{TXT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
        elif hint:
            out += mono(x + w - 18, cy + rh/2 + 4, hint, 11, "#ffffff" if st == "acc" else MUTED, anchor="end", op=.85 if st == "acc" else None)
        cy += rh
    return out, cy + 6 - y

def slash():
    W, H = 880, 560
    b, x0, py, ww, ph = app_frame(W, H, [("notes.md", 1, 1), ("todo.md", 0, 0)], "source")
    lines = ["# Weekly notes", "", "## Done", "- Fixed the login page", "- Wrote the release notes", "",
             "## Next", "/"]
    ly0 = py + 26; lh = 19; tx = x0 + 46; cw = 6.95
    cur = len(lines) - 1
    b += f'<rect x="{x0}" y="{ly0 + cur*lh - 14}" width="{ww}" height="{lh}" fill="#ffffff" fill-opacity=".04"/>'
    for i, line in enumerate(lines):
        ly = ly0 + i * lh
        b += t(x0 + 34, ly, str(i + 1), 10, MUTED, anchor="end", op=.6)
        if line: b += mono(tx, ly, line, 11.5, ACC_TXT if line.startswith("#") else TXT)
    cy = ly0 + cur * lh
    b += f'<rect x="{tx + cw + 1}" y="{cy-12}" width="1.6" height="15" fill="{TXT}"/>'  # text cursor
    # hints in libcosmic's shortcut style, as the app shows them
    rows = [("Heading 1", "Ctrl + Shift + 1", "acc"), ("Heading 2", "Ctrl + Shift + 2", ""), ("Heading 3", "Ctrl + Shift + 3", ""),
            ("Bulleted list", "-", ""), ("Numbered list", "1.", ""), ("Task list", "Ctrl + Enter", "hover"),
            ("Quote", ">", ""), ("Code block", "```", "")]
    mx, my, mw = tx - 12, cy + 10, 290
    _, mh = popup_rows(0, 0, mw, rows)
    b += shadow_rect(mx, my, mw, mh, 12, "#262626")
    g, _ = popup_rows(mx, my, mw, rows); b += g
    # scrollbar: more items below
    b += f'<rect x="{mx+mw-4}" y="{my+10}" width="2.5" height="{mh*0.45}" rx="1.25" fill="#ffffff" fill-opacity=".25"/>'
    # pointer over the hovered row
    px, py2 = mx + 190, my + 6 + 5 * 32 + 18
    b += f'<path d="M{px} {py2}l0 17 4.5-4.2 3 6.6 2.6-1.2-3-6.4 6-.4z" fill="#fff" stroke="#111" stroke-width="1.2" stroke-linejoin="round"/>'
    rx = x0 + 450; ry = py + 250
    b += t(rx, ry, "Type / at the start of a line", 15, "#ffffff", 600)
    for i, s in enumerate(["Type to filter: /h2, /todo, /table", "Up and Down choose, Enter or Tab inserts",
                           "Esc closes the menu and keeps the text", "The hint shows the shortcut or the Markdown",
                           "Stays closed in code blocks and front matter"]):
        b += t(rx, ry + 28 + i * 22, s, 13, MUTED)
    return svg(W, H, b, (), wall=True, title="COSMIC Text Editor: typing / in a Markdown file opens a menu of Markdown blocks, each with its shortcut or syntax as a hint")

def keycap(x, y, label):
    # flat key as the shortcuts panel draws it: "Ctrl + B" in mono on a rounded grey box
    w = 14 + len(label) * 6.9
    return (f'<rect x="{x}" y="{y}" width="{w}" height="21" rx="6" fill="#363636" stroke="#ffffff" stroke-opacity=".12"/>'
            + mono(x + 8, y + 14.5, label, 11.5, "#d6d6d6")), w

def mdedit():
    W, H = 880, 560
    b, x0, py, ww, ph = app_frame(W, H, [("trip.md", 1, 1), ("notes.md", 0, 0)], "source")
    H1 = ACC_TXT; LNK = "#82aaff"; G = "#c3e88d"
    # (text, colour) or a list of (text, colour) runs
    lines = [[("# Weekend trip", H1)], [], [("## Packing", H1)],
             [("- Clothes", TXT)], [("  - Rain jacket", TXT)], [("  - ", TXT), ("**Hiking boots**", "#ffcb6b")],
             [("- [x] Book the train", TXT)], [("- [ ] Print the tickets", TXT)], [],
             [("Route: ", TXT), ("[trail map]", LNK), ("(https://example.com/map)", MUTED)], [],
             [("| Day | Place    | Distance |", G)], [("| --- | -------- | -------: |", MUTED)],
             [("| Sat | Lakeside |    12 km |", G)], [("| Sun | Old town |     8 km |", G)]]
    ly0 = py + 26; lh = 19; tx = x0 + 46; cw = 6.95
    for i, runs in enumerate(lines):
        ly = ly0 + i * lh
        b += t(x0 + 34, ly, str(i + 1), 10, MUTED, anchor="end", op=.6)
        x = tx
        for s, col in runs:
            b += mono(x, ly, s, 11.5, col); x += len(s) * cw
    # web addresses in the text are links: underlined (a double-click opens them)
    uy = ly0 + 9 * lh + 3; ux = tx + (len("Route: [trail map]") + 1) * cw
    b += f'<rect x="{ux}" y="{uy}" width="{len("https://example.com/map") * cw}" height="1" fill="{MUTED}"/>'
    # selection on "Hiking boots" just made bold with Ctrl+B
    sy = ly0 + 5 * lh
    b += f'<rect x="{tx + 6*cw - 1}" y="{sy-13}" width="{12*cw + 2}" height="17" rx="2" fill="{ACC}" fill-opacity=".4"/>'
    # Markdown shortcuts (F1): a context drawer beside the editor, from under the header bar to the
    # bottom of the window, with Close at the top right, as the app draws it
    dw = 464; dx = x0 + ww - dw - 8; dy = py - 34 + 2; dh = ph + 34 - 10
    b += f'<rect x="{dx}" y="{dy}" width="{dw}" height="{dh}" rx="12" fill="#2a2a2a"/>'
    b += t(dx + 30, dy + 46, "Markdown shortcuts", 19, "#ffffff", 600)
    b += t(dx + dw - 58, dy + 45, "Close", 13.5, ACC_TXT, anchor="end")
    b += f'<path d="M{dx+dw-50} {dy+34}l5 6-5 6" fill="none" stroke="{ACC_TXT}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'
    b += t(dx + 30, dy + 92, "In Markdown files. The text shortcuts are also in the Edit menu.", 12, TXT)
    groups = [("Text", [("Ctrl + B", "bold"), ("Ctrl + I", "italic"), ("Ctrl + Shift + X", "strikethrough"), ("Ctrl + `", "inline code"), ("Ctrl + K", "link (or paste a URL)")]),
              ("Headings", [("Ctrl + Shift + 1…6", "heading level"), ("Ctrl + Shift + 0", "plain text")]),
              ("Lists", [("Enter", "next item"), ("Tab", "nest"), ("Shift + Tab", "un-nest"), ("Backspace", "after the marker: step back"), ("Ctrl + Enter", "tick a task")]),
              ("Tables", [("Tab", "next cell, columns aligned"), ("Shift + Tab", "previous cell"), ("Enter", "new row")]),
              ("Blocks", [("/", "at the start of a line: block menu")])]
    y = dy + 128
    for name, keys in groups:
        # the drawer scrolls; show only the sections that fit above the footer
        if y + 14 + len(keys) * 29 > dy + dh - 56:
            break
        b += t(dx + 30, y, name.upper(), 11.5, ACC_TXT, 600); y += 14
        for k, what in keys:
            g, w = keycap(dx + 30, y, k); b += g
            b += t(dx + 212, y + 15, what, 13.5, TXT)
            y += 29
        y += 22
    b += t(dx + 30, dy + dh - 30, "Edit > Format table aligns a table by hand", 11.5, TXT)
    return svg(W, H, b, (), wall=True, title="COSMIC Text Editor: a Markdown note with a nested list, tasks, a link and an aligned table, next to the Markdown shortcuts")

# Find and Replace window, as the app lays it out at its fixed size (find_ui.rs): the two tabs, the
# fields with their labels, the button column on the right, options and Search Mode below, status
# line at the bottom. Drawn at 1:1 with its top left at (0, 0); callers scale it.
FW, FH = 780, 460
MARK = f'fill="{ACC}" fill-opacity=".3"'  # the find highlight in the text and the results panel

def text_input(x, y, w, value, placeholder="", focused=False):
    out = (f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="8" fill="#ffffff" fill-opacity=".05" '
           f'stroke="{ACC if focused else "#ffffff"}" stroke-opacity="{1 if focused else .16}" stroke-width="{1.5 if focused else 1}"/>')
    if value:
        out += t(x + 12, y + 21, value, 14)
        if focused: out += f'<rect x="{x + 14 + len(value) * 6.9}" y="{y+8}" width="1.5" height="16" fill="{TXT}"/>'
    elif placeholder:
        out += t(x + 12, y + 21, placeholder, 14, MUTED)
    return out

def dialog_btn(x, y, w, label, primary=False):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="16" fill="{ACC if primary else "#ffffff"}"'
            + ("" if primary else ' fill-opacity=".1"') + '/>' + t(x + w / 2, y + 21, label, 14, "#ffffff" if primary else TXT, anchor="middle"))

def radio(x, y, on, label):
    # y is the label's baseline, as for checkbox()
    out = f'<circle cx="{x+7}" cy="{y-4.5}" r="7" fill="{ACC if on else "none"}" stroke="{ACC if on else MUTED}" stroke-width="1.4"/>'
    if on: out += f'<circle cx="{x+7}" cy="{y-4.5}" r="2.8" fill="#ffffff"/>'
    return out + t(x + 24, y, label, 14)

def find_window(tab, query, status, files=None):
    """tab "replace" or "files"; files = (filters, directory) for the Find in Files tab."""
    b = shadow_rect(0, 0, FW, FH, 12, "#1b1b1b")
    b += f'<path d="M0 12a12 12 0 0 1 12-12h{FW-24}a12 12 0 0 1 12 12v32H0z" fill="#262626"/>'
    b += t(FW / 2, 28, "Find and Replace", 14, TXT, 500, "middle")
    b += f'<path d="M{FW-26} {18}l8 8M{FW-18} {18}l-8 8" fill="none" stroke="{TXT}" stroke-width="1.5" stroke-linecap="round"/>'
    # tabs: a segmented control over the full width
    sw = FW - 32
    b += f'<rect x="16" y="56" width="{sw}" height="32" rx="16" fill="#ffffff" fill-opacity=".06"/>'
    for i, lab in enumerate(("Replace", "Find in Files")):
        on = (i == 1) == (tab == "files"); x = 16 + i * sw / 2
        if on: b += f'<rect x="{x+3}" y="59" width="{sw/2-6}" height="26" rx="13" fill="#ffffff" fill-opacity=".12"/>'
        b += t(x + sw / 4, 77, lab, 14, "#ffffff" if on else TXT, 500 if on else 400, "middle")
    BX = FW - 16 - 250; IX = 126; IW = BX - 16 - IX
    rows = [("Find what:", query, "Find...", True), ("Replace with:", "", "Replace...", False)]
    if tab == "files": rows += [("Filters:", files[0], "*.*", False), ("Directory:", files[1], "", False)]
    y = 100
    for lab, val, ph, foc in rows:
        b += t(16, y + 21, lab, 14)
        if lab == "Directory:":
            b += text_input(IX, y, IW - 40, val) + dialog_btn(IX + IW - 32, y, 32, "…")
        else:
            b += text_input(IX, y, IW, val, ph, foc)
        y += 40
    # options and Search Mode side by side, each half of the left column
    oy = y + 22; mx = 16 + (BX - 32) / 2 + 8
    opts = ([("Match whole word only", 0, 0), ("Match case", 0, 0), ("Wrap around", 1, 0), ("In selection", 0, 1)] if tab == "replace" else
            [("Match whole word only", 0, 0), ("Match case", 0, 0), ("In all sub-folders", 1, 0), ("In hidden folders", 0, 0), ("Follow current doc.", 0, 0)])
    for i, (lab, on, off) in enumerate(opts):
        g = checkbox(16, oy + i * 28, on) + t(38, oy + i * 28, lab, 14)
        b += f'<g opacity=".45">{g}</g>' if off else g
    b += t(mx, oy, "Search Mode", 14, "#ffffff", 600)
    for i, lab in enumerate(("Normal", "Extended (\\n, \\r, \\t, \\0, \\x...)", "Regular expression")):
        b += radio(mx, oy + 28 + i * 28, i == 0, lab)
    # ". matches newline" only applies to a regular expression: disabled in Normal mode
    b += f'<g opacity=".45">{checkbox(mx + 24, oy + 112, 0)}{t(mx + 46, oy + 112, ". matches newline", 14)}</g>'
    # the button column, as wide as Notepad++'s
    if tab == "replace":
        b += f'<path d="M{BX+10} {121}l6-6 6 6M{BX+16} {115}v12" fill="none" stroke="{TXT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
        b += dialog_btn(BX + 40, 100, 210, "Find next", True)
        labels = ["Find All in Current Document", "Find All in All Opened Documents", "Replace", "Replace all", "Close"]
    else:
        b += dialog_btn(BX, 100, 250, "Find All", True)
        labels = ["Replace in Files", "Close"]
    for i, lab in enumerate(labels):
        b += dialog_btn(BX, 140 + i * 40, 250, lab)
    b += t(16, FH - 20, status, 14)
    return b

def doc_lines(x0, ly0, lines, lh=19, cw=6.95, marks=(), sel=None):
    """Line numbers and mono text; marks = [(line, col, len)] get the find highlight, sel = (line, col, len)
    the selection. Lines starting with # are headings."""
    b = ""; tx = x0 + 46
    for li, col, n in marks:
        b += f'<rect x="{tx + col*cw - 1}" y="{ly0 + li*lh - 13}" width="{n*cw + 2}" height="17" rx="2" {MARK}/>'
    if sel:
        li, col, n = sel
        b += f'<rect x="{tx + col*cw - 1}" y="{ly0 + li*lh - 13}" width="{n*cw + 2}" height="17" rx="2" fill="{ACC}" fill-opacity=".7"/>'
    for i, line in enumerate(lines):
        ly = ly0 + i * lh
        b += t(x0 + 34, ly, str(i + 1), 10, MUTED, anchor="end", op=.6)
        if line: b += mono(tx, ly, line, 11.5, ACC_TXT if line.startswith("#") else TXT)
    return b

def word_marks(lines, word):
    out = []
    for i, line in enumerate(lines):
        k = line.lower().find(word)
        while k >= 0:
            out.append((i, k, len(word))); k = line.lower().find(word, k + 1)
    return out

INVOICES = ["# Invoices 2025", "", "Send each invoice within five days of the delivery.",
            "Number every invoice as INV-<year>-<number>.", "", "## Open",
            "- invoice INV-2025-014, Garden supplies, due 14 March", "- invoice INV-2025-015, Office chairs, due 21 March",
            "- INV-2025-016, Printer paper, invoice not sent yet", "", "## Paid",
            "- invoice INV-2025-011, paid 2 March", "- invoice INV-2025-012, paid 5 March", "- invoice INV-2025-013, paid 9 March"]

def find():
    W, H = 1000, 660
    b, x0, py, ww, ph = app_frame(W, H, [("invoices.md", 1, 0), ("suppliers.md", 0, 0)], "source")
    # Match case off: "Invoices" counts too, 9 matches; Find next has selected the third
    marks = word_marks(INVOICES, "invoice")
    b += doc_lines(x0, py + 26, INVOICES, marks=[m for m in marks if m != marks[2]], sel=marks[2])
    b += f'<g transform="translate(300 232) scale(.85)">{find_window("replace", "invoice", "3 of 9")}</g>'
    return svg(W, H, b, (), wall=True, title="COSMIC Text Editor with the Find and Replace window over it: Find what, Replace with, the options, Search Mode and the buttons; every match is tinted in the text and the status line says 3 of 9")

def find_files():
    W, H = FW + 32, FH + 38
    b = f'<g transform="translate(16 12)">{find_window("files", "invoice", 'Search "invoice" (7 hits in 3 files of 12 searched)', ("*.md *.txt", "/srv/demo/notes"))}</g>'
    return svg(W, H, b, (), wall=True, title="The Find in Files tab of the Find and Replace window: Find what, Replace with, Filters and Directory, the folder options, Search Mode, and Find All and Replace in Files")

def find_all():
    W, H = 1000, 640
    tabs = [("invoices.md", 1, 0), ("suppliers.md", 0, 0), ("todo.md", 0, 0)]
    b, x0, py, ww, ph = app_frame(W, H, tabs, "source")
    lines = ["# Orders 2025", "", "Send the invoice within five days of the delivery.", "", "## Open",
             "- INV-2025-014, Garden supplies, due 14 March", "- INV-2025-015, Office chairs, invoice sent 3 March",
             "- INV-2025-016, Printer paper", "", "## Questions", "- Ask if the invoice needs the order number"]
    # a click on "Line 7" went to the line and selected the match
    b += f'<rect x="{x0}" y="{py + 26 + 6*19 - 14}" width="{ww}" height="19" fill="#ffffff" fill-opacity=".04"/>'
    b += doc_lines(x0, py + 26, lines, sel=(6, lines[6].index("invoice"), 7))
    # Search results panel at the bottom: title row, then the searches, newest open, older folded
    PH = 292; top = py + ph - PH; rh = 22
    b += f'<rect x="{x0}" y="{top}" width="{ww}" height="{PH-12}" fill="#232323"/><path d="M{x0} {top+PH-12}a12 12 0 0 0 12 12h{ww-24}a12 12 0 0 0 12-12z" fill="#232323"/>'
    b += f'<rect x="{x0}" y="{top}" width="{ww}" height="1" fill="#ffffff" fill-opacity=".1"/>'
    b += t(x0 + 12, top + 24, "Search results", 14)
    b += f'<path d="M{x0+ww-24} {top+13}l8 8M{x0+ww-16} {top+13}l-8 8" fill="none" stroke="{TXT}" stroke-width="1.5" stroke-linecap="round"/>'
    def chevron(x, y, down):
        d = f"M{x+3} {y-7}l5 5 5-5" if down else f"M{x+5} {y-10}l5 5-5 5"
        return f'<path d="{d}" fill="none" stroke="{TXT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    q = "invoice"
    results = [("/srv/demo/notes/invoices.md", [(3, lines[2]), (7, lines[6]), (11, lines[10])]),
               ("/srv/demo/notes/suppliers.md", [(4, "Paper Shop: one invoice per order, invoice by mail")]),
               ("/srv/demo/notes/todo.md", [(2, "- [ ] Check the invoice from the paper shop"), (5, "- [ ] File the invoice for the chairs")])]
    y = top + 36; cw = 7.25
    def row(y, hover=False):
        return f'<rect x="{x0+6}" y="{y}" width="{ww-12}" height="{rh}" rx="6" fill="#ffffff" fill-opacity=".09"/>' if hover else ""
    b += chevron(x0 + 10, y + 16, True) + t(x0 + 32, y + 16, 'Search "invoice" (7 hits in 3 files of 3 searched)', 13.5, "#ffffff", 600)
    y += rh
    for name, hits in results:
        n = sum(text.lower().count(q) for _, text in hits)
        b += t(x0 + 30, y + 16, f"{name} ({n} hits)", 13.5)
        y += rh
        for ln, text in hits:
            b += row(y, name.endswith("invoices.md") and ln == 7)
            pre = f"Line {ln}: "; lx = x0 + 46; mx_ = lx + len(pre) * 6.4
            b += t(lx, y + 16, pre, 13.5)
            for _, k, nn in word_marks([text], q):
                b += f'<rect x="{mx_ + k*cw - 1}" y="{y+3}" width="{nn*cw + 2}" height="17" rx="2" {MARK}/>'
            b += mono(mx_, y + 16, text, 12)
            y += rh
    b += chevron(x0 + 10, y + 16, False) + t(x0 + 32, y + 16, 'Search "receipt" (4 hits in 2 files of 3 searched)', 13.5, "#ffffff", 600)
    return svg(W, H, b, (), wall=True, title="COSMIC Text Editor with the Search results panel at the bottom: the newest search open with its files and lines, the matches highlighted, an older search folded below")

def pin_glyph(x, y, col, s=12):
    # pushpin, s x s box at (x, y), tilted like the symbolic icon
    k = s / 12
    return (f'<g transform="translate({x} {y}) scale({k}) rotate(40 6 6)" fill="{col}">'
            f'<path d="M3.6 .8h4.8v1.4l-.9.6v3l2 1.6v1.1H2.5V7.4l2-1.6v-3l-.9-.6z"/>'
            f'<rect x="5.4" y="8.4" width="1.2" height="3.4" rx=".6"/></g>')

def wspin():
    W, H = 880, 380
    b = ""
    py = 306
    b += panel(16, py, W - 32, 56)
    y = py + 8; x = 28
    spec = [("browser", "Release notes", "4 tabs", 168, 0, 0, 0),
            ("chat", "(3) Team chat", "3 unread", 166, 0, 1, 0),
            ("term", "build.sh", "~/projects/demo", 172, 1, 0, 0),
            ("mail", "Inbox", "5 unread", 140, 0, 0, 1)]
    pos = {}
    for ic, ti, su, w, f, pinned, hv in spec:
        b += item(x, y, w, ic, ti, su, focused=bool(f), hover=bool(hv))
        if pinned:
            b += f'<circle cx="{x+33}" cy="{y+10}" r="7.5" fill="{PANEL}"/>' + pin_glyph(x + 27, y + 4, TXT)
        pos[ic] = (x, w); x += w + 6
    # menu above the hovered Inbox item
    rows = [("New window", "", ""), ("", "", "sep"), ("Minimize", "", ""), ("Maximize", "", ""),
            ("Move to workspace", "sub", ""), ("Always open on “Work”", "", "hover"),
            ("Pin to app tray", "", ""), ("", "", "sep"),
            ("Close window", "", "")]
    mw = 270
    _, mh = popup_rows(0, 0, mw, rows, 34)
    mx_, mw_ = pos["mail"]; mx = mx_ + mw_ / 2 - 60; my = py - mh - 12
    b += shadow_rect(mx, my, mw, mh, 12, "#262626")
    g, _ = popup_rows(mx, my, mw, rows, 34); b += g
    b += t(mx + mw - 18, my + 6 + 34 * 6 + 13 * 2 + 22, "middle-click", 12, MUTED, anchor="end")
    # pointer on the hovered row
    hy = my + 6 + 34 + 13 + 34 * 3 + 20
    b += f'<path d="M{mx+200} {hy}l0 17 4.5-4.2 3 6.6 2.6-1.2-3-6.4 6-.4z" fill="#fff" stroke="#111" stroke-width="1.2" stroke-linejoin="round"/>'
    b += t(36, 40, "Pin an app to a workspace", 15, "#ffffff", 600)
    for i, s in enumerate(["Right-click a window, choose “Always open on …”.", "Its new windows open on that workspace,",
                           "and starting it from anywhere takes you there.", "With Workspace Keeper installed."]):
        b += t(36, 66 + i * 20, s, 12.5, MUTED)
    # callout to the pin badge
    bx, _ = pos["chat"]; ax, ay = bx + 33, y + 3
    b += t(ax, 205, "pinned app", 12, MUTED, anchor="middle")
    b += f'<path d="M{ax} 213V{ay-4}" stroke="#8a8a8a" stroke-width="1"/><circle cx="{ax}" cy="{ay-4}" r="2.4" fill="#8a8a8a"/>'
    return svg(W, H, b, ALL, wall=True, title="Taskbar right-click menu with Always open on Work, and a pin on the icon of an app pinned to a workspace")

def browser_thumb(mx, my, mw, mh):
    # miniature browser window: tab strip with 4 tabs, address bar, a release-notes page
    b = f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" rx="6" fill="#1b1d22" stroke="#ffffff" stroke-opacity=".08"/>'
    b += f'<path d="M{mx} {my+6}a6 6 0 0 1 6-6h{mw-12}a6 6 0 0 1 6 6v14H{mx}z" fill="#2c2f36"/>'
    for k in range(4):
        tx = mx + 6 + k * 44
        if k == 0: b += f'<rect x="{tx}" y="{my+4}" width="40" height="12" rx="3" fill="#1b1d22"/>'
        b += f'<rect x="{tx+5}" y="{my+8}" width="{26 - (k%2)*6}" height="4" rx="2" fill="#ffffff" fill-opacity="{.5 if k == 0 else .22}"/>'
    b += f'<rect x="{mx}" y="{my+20}" width="{mw}" height="18" fill="#22252b"/>'
    b += f'<rect x="{mx+30}" y="{my+24}" width="{mw-60}" height="10" rx="5" fill="#ffffff" fill-opacity=".08"/>'
    cx = mx + 16; cy = my + 50
    b += f'<rect x="{cx}" y="{cy}" width="110" height="8" rx="4" fill="#ffffff" fill-opacity=".75"/>'
    cy += 18
    for n in (3, 2):
        b += f'<rect x="{cx}" y="{cy}" width="40" height="6" rx="3" fill="{ACC_TXT}" fill-opacity=".85"/>'
        cy += 12
        for j in range(n):
            b += f'<circle cx="{cx+3}" cy="{cy+2}" r="1.6" fill="#ffffff" fill-opacity=".4"/>'
            b += f'<rect x="{cx+10}" y="{cy}" width="{[120, 90, 130][j]}" height="4" rx="2" fill="#ffffff" fill-opacity=".25"/>'
            cy += 10
        cy += 6
    return b

def vertical():
    # Left panel taskbar: square items with pin and count badges, and the hover card beside it.
    W, H = 880, 520
    b = ""
    PX, PY, PW, PH = 12, 12, 56, H - 24
    IS, IG = 44, 8
    b += panel(PX, PY, PW, PH)
    b += launcher(PX + 10, PY + 10)
    b += f'<rect x="{PX+12}" y="{PY+58}" width="{PW-24}" height="1" fill="#ffffff" opacity=".12"/>'
    spec = [  # icon, title, second line, pinned, badge, unread, focused, hovered
        ("browser", "Release notes – Project site", "4 tabs", 0, "4", 0, 0, 1),
        ("music", "Music", "", 0, "", 0, 0, 0),
        ("chat", "(3) Team chat", "", 1, "3", 1, 0, 0),
        ("term", "build.sh", "", 0, "", 0, 1, 0),
        ("folder", "Downloads", "", 0, "12", 0, 0, 0),
        ("mail", "Inbox", "", 1, "", 0, 0, 0)]
    iy = lambda i: PY + 70 + i * (IS + IG)
    ix = PX + (PW - IS) / 2
    for i, (ic, ti, su, pinned, badge, unread, f, hv) in enumerate(spec):
        y = iy(i)
        if f: b += f'<rect x="{ix}" y="{y}" width="{IS}" height="{IS}" rx="8" fill="{FOC}"/>'
        elif hv: b += f'<rect x="{ix}" y="{y}" width="{IS}" height="{IS}" rx="8" fill="#ffffff" fill-opacity=".1"/>'
        b += icon(ic, ix + 9, y + 9, 26)
        if pinned: b += pin_glyph(ix + IS - 15, y + 2, "#ffffff" if f else TXT)
        if badge:
            w = 14 if len(badge) == 1 else 20
            fill = "#e5484d" if unread else "#54545a"
            b += f'<rect x="{ix+IS-2-w}" y="{y+IS-16}" width="{w}" height="14" rx="7" fill="{fill}"/>'
            b += t(ix + IS - 2 - w / 2, y + IS - 5.5, badge, 10, "#ffffff", 600, "middle")
    # tray and clock, stacked at the bottom of the panel
    by = PY + PH
    b += f'<rect x="{PX+12}" y="{by-112}" width="{PW-24}" height="1" fill="#ffffff" opacity=".12"/>'
    for k, kind in enumerate(("net", "vol")):
        b += tray(kind, PX + (PW - 20) / 2, by - 100 + k * 28)
    b += t(PX + PW / 2, by - 28, "14:32", 13, TXT, 500, "middle")
    b += t(PX + PW / 2, by - 12, "Nov 12", 10.5, TXT, anchor="middle", op=.75)
    # card right of the hovered item, centred on it: header above the live preview
    icy = iy(0) + IS / 2
    cw, ch = 256, 236
    cx = PX + PW + 8; cy = max(PY, icy - ch / 2)
    b += shadow_rect(cx, cy, cw, ch, 12, "#262626")
    b += icon("browser", cx + 8, cy + 12, 24)
    b += t(cx + 42, cy + 21, "Release notes – Project site", 14, TXT)
    b += t(cx + 42, cy + 37, "4 tabs", 12, TXT, op=.75)
    b += browser_thumb(cx + 8, cy + 52, cw - 16, ch - 60)
    hx = ix + 17; hy = iy(0) + 23
    b += f'<path d="M{hx} {hy}l0 17 4.5-4.2 3 6.6 2.6-1.2-3-6.4 6-.4z" fill="#fff" stroke="#111" stroke-width="1.2" stroke-linejoin="round"/>'
    b += t(400, 60, "Taskbar on a side panel", 15, "#ffffff", 600)
    for i, s in enumerate(["One square item per window, the focused one highlighted.",
                           "Top right: a pin for an app pinned to a workspace.",
                           "Bottom right: unread messages in red, else the tab",
                           "or item count in grey (99+ at most).",
                           "Hover: title, second line and live preview beside the panel."]):
        b += t(400, 86 + i * 20, s, 12.5, MUTED)
    return svg(W, H, b, ALL, wall=True, title="Taskbar on a left panel: square window items with pin and count badges, and the hover card with title, second line and live preview")

# Files: folder icons from .directory -------------------------------------------
# The icons are the real SVGs: COSMIC's own from cosmic-icons/ (copied from the Cosmic icon theme)
# and the code folder icon this repo installs (files-tabs/icons/).
SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_DIRS = (os.path.join(SRC_DIR, "cosmic-icons"), os.path.join(SRC_DIR, "..", "..", "..", "files-tabs", "icons"))

def theme_icon(name, key=None, col=None):
    """<symbol id="i-<key>"> from <name>.svg, its ids prefixed so icons with the same gradient ids do
    not clash. col recolours a symbolic icon (drawn in #232323), as the app does for its theme."""
    key = key or name
    path = next(os.path.join(d, name + ".svg") for d in ICON_DIRS if os.path.exists(os.path.join(d, name + ".svg")))
    src = open(path).read()
    root = re.search(r"<svg[^>]*>", src).group(0)
    vb = re.search(r'viewBox="([^"]+)"', root).group(1)
    fill = re.search(r'\sfill="([^"]+)"', root)
    inner = src[src.index(root) + len(root):src.rindex("</svg>")]
    inner = re.sub(r'id="([^"]+)"', lambda m: f'id="{key}-{m.group(1)}"', inner)
    inner = re.sub(r"url\(#([^)]+)\)", lambda m: f"url(#{key}-{m.group(1)})", inner)
    if col: inner = inner.replace("#232323", col)
    g = f'<g fill="{fill.group(1)}">{inner}</g>' if fill else inner
    return f'<symbol id="i-{key}" viewBox="{vb}">{g}</symbol>'

FILES_SIDE = [("Recents", "document-open-recent-symbolic"), ("Home", "user-home-symbolic"),
              ("Documents", "folder-documents-symbolic"), ("Downloads", "folder-download-symbolic"),
              ("Music", "folder-music-symbolic"), ("Pictures", "folder-pictures-symbolic"),
              ("Videos", "folder-videos-symbolic"), ("projects", "folder-development-symbolic"), None,
              ("Trash", "user-trash-symbolic"), None, ("Networks", "network-workgroup-symbolic")]

def files_window(W, H, crumbs, on=None):
    """The COSMIC Files window on the wallpaper, as the app lays it out: header with the sidebar
    button, File / Edit / View / Sort, search and the window controls; the sidebar card with Recents,
    the default favourites, a user-added `projects`, Trash and Networks (`on` highlighted); back /
    forward, the edit button and the crumbs of the path, the last one bold. Returns the body, the
    symbols it uses and the top left of the location bar."""
    wx, wy, ww, wh = 16, 16, W - 32, H - 32
    BG = "#1b1b1b"
    side = FILES_SIDE
    syms = "".join(theme_icon(n, n + "-t", TXT) for row in side if row for _, n in [row])
    syms += theme_icon("user-home-symbolic", "home-on", ACC_TXT)
    syms += "".join(theme_icon(n, n + "-t", TXT) for n in ("go-previous-symbolic", "go-next-symbolic", "edit-symbolic", "system-search-symbolic"))
    b = shadow_rect(wx, wy, ww, wh, 12, BG)
    # header: sidebar button, menus, search, minimize / maximize / close
    b += (f'<rect x="{wx+17}" y="{wy+17}" width="14" height="12" rx="2" fill="none" stroke="{TXT}" stroke-width="1.4"/>'
          f'<rect x="{wx+19}" y="{wy+19}" width="3.5" height="8" fill="{TXT}"/>')
    for lab, mx in (("File", 56), ("Edit", 102), ("View", 150), ("Sort", 200)):
        b += t(wx + mx, wy + 28, lab, 13.5, TXT)
    cx = wx + ww - 22; cy = wy + 23
    st = f'fill="none" stroke="{TXT}" stroke-width="1.5" stroke-linecap="round"'
    b += f'<path d="M{cx-4} {cy-4}l8 8M{cx+4} {cy-4}l-8 8" {st}/>'
    b += f'<path d="M{cx-36} {cy+4}l8-8M{cx-36} {cy+4}v-3.5M{cx-36} {cy+4}h3.5M{cx-28} {cy-4}h-3.5M{cx-28} {cy-4}v3.5" {st}/>'
    b += f'<path d="M{cx-68} {cy+3}h8" {st}/>'
    b += icon("system-search-symbolic-t", cx - 108, cy - 8, 16)
    # sidebar card
    sx, sy, sw = wx + 8, wy + 46, 272
    b += f'<rect x="{sx}" y="{sy}" width="{sw}" height="{wy+wh-8-sy}" rx="12" fill="#262626"/>'
    y = sy + 10
    for row in side:
        if row is None:
            b += f'<rect x="{sx+16}" y="{y+5}" width="{sw-32}" height="1" fill="#ffffff" fill-opacity=".12"/>'; y += 11; continue
        lab, n = row; hl = lab == on
        if hl: b += f'<rect x="{sx+8}" y="{y}" width="{sw-16}" height="32" rx="16" fill="#ffffff" fill-opacity=".08"/>'
        b += icon("home-on" if hl else n + "-t", sx + 24, y + 8, 16)
        b += t(sx + 48, y + 21, lab, 14, ACC_TXT if hl else TXT)
        y += 40
    # location bar: back, forward, edit, then the crumbs, with the accent line under them
    lx = sx + sw + 24; ly = wy + 52
    b += icon("go-previous-symbolic-t", lx + 8, ly + 4, 16) + icon("go-next-symbolic-t", lx + 40, ly + 4, 16)
    b += icon("edit-symbolic-t", lx + 88, ly + 4, 16)
    x = lx + 116
    for i, c in enumerate(crumbs):
        last = i == len(crumbs) - 1
        b += t(x, ly + 17, c, 14, ACC_TXT, 700 if last else 400)
        if not last:
            x += sum(4 if ch in "ijlt.1 " else 11 if ch in "mwDHMW" else 8 for ch in c) + 8  # about 14 px Inter
            b += f'<path d="M{x:.0f} {ly+8}l4 4-4 4" fill="none" stroke="{TXT}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
            x += 16
    b += f'<rect x="{lx}" y="{ly+28}" width="{wx+ww-24-lx}" height="1" fill="{ACC_TXT}" fill-opacity=".8"/>'
    return b, syms, lx, ly

def folder_icon():
    """COSMIC Files on the home folder in grid view: folders sorted by name. `projects` has a .directory
    file with Icon=folder-development, so it shows the code folder icon in the grid and its symbolic
    in the sidebar."""
    W, H = 1000, 530
    grid = [("Desktop", "user-desktop"), ("Documents", "folder-documents"), ("Downloads", "folder-download"),
            ("Music", "folder-music"), ("Pictures", "folder-pictures"), ("projects", "folder-development"),
            ("Videos", "folder-videos")]
    b, frame_syms, lx, ly = files_window(W, H, ["Home"], on="Home")
    syms = "".join(theme_icon(n) for _, n in grid) + frame_syms
    # grid: 64 px icons in 129 px cells, name under the icon
    gx, gy = lx, ly + 44
    for i, (lab, n) in enumerate(grid):
        x = gx + (i % 5) * 129; yy = gy + (i // 5) * 112
        b += icon(n, x + 32, yy, 64)
        b += t(x + 64, yy + 88, lab, 14, TXT, anchor="middle")
    s = svg(W, H, b, (), wall=True, title="COSMIC Files on the home folder in grid view: Desktop, Documents, Downloads, Music, Pictures and Videos with their own icons, and projects with the code folder icon from its .directory file, also in the sidebar")
    return s.replace("<defs>", "<defs>" + syms, 1)

def scene(kind, x, y, w, h, n):
    """A simple landscape, w x h, for a photo or its thumbnail; n makes its clip id unique."""
    sky, far, near, sun = {"sea": ("#8ecae6", "#219ebc", "#f2cc8f", .72), "hills": ("#f6bd60", "#84a59d", "#4d7c6f", .25),
                           "alps": ("#a9c9e8", "#7086a8", "#3d5a80", .8), "dusk": ("#e76f51", "#6d597a", "#355070", .5),
                           "field": ("#bde0fe", "#a7c957", "#6a994e", .3)}[kind]
    g = f'<clipPath id="ph{n}"><rect width="{w}" height="{h}"/></clipPath><g clip-path="url(#ph{n})"><rect width="{w}" height="{h}" fill="{sky}"/>'
    g += f'<circle cx="{w*sun:.0f}" cy="{h*.28:.0f}" r="{min(w,h)*.1:.0f}" fill="#fff4d6"/>'
    if kind == "sea":
        g += f'<rect y="{h*.5:.0f}" width="{w}" height="{h*.5:.0f}" fill="{far}"/><path d="M0 {h*.8:.0f}Q{w*.35:.0f} {h*.68:.0f} {w} {h*.86:.0f}V{h}H0z" fill="{near}"/>'
    elif kind == "alps":
        g += f'<path d="M0 {h*.75:.0f}L{w*.22:.0f} {h*.35:.0f}L{w*.4:.0f} {h*.6:.0f}L{w*.62:.0f} {h*.22:.0f}L{w} {h*.7:.0f}V{h}H0z" fill="{far}"/><path d="M{w*.62:.0f} {h*.22:.0f}L{w*.53:.0f} {h*.37:.0f}L{w*.6:.0f} {h*.34:.0f}L{w*.66:.0f} {h*.4:.0f}L{w*.72:.0f} {h*.35:.0f}z" fill="#fff"/><path d="M0 {h*.82:.0f}Q{w*.5:.0f} {h*.66:.0f} {w} {h*.84:.0f}V{h}H0z" fill="{near}"/>'
    else:
        g += f'<path d="M0 {h*.6:.0f}Q{w*.3:.0f} {h*.42:.0f} {w*.6:.0f} {h*.58:.0f}T{w} {h*.52:.0f}V{h}H0z" fill="{far}"/><path d="M0 {h*.8:.0f}Q{w*.45:.0f} {h*.62:.0f} {w} {h*.82:.0f}V{h}H0z" fill="{near}"/>'
    return f'<g transform="translate({x},{y})">{g}</g></g>'

def photo_preview():
    """The preview of COSMIC Files in a folder of photos: the header and location bar stay, the selected
    picture is large, its neighbours are in the strip, two are marked, and the bar of the marks is below."""
    W, H = 1000, 640
    b = f'<rect width="{W}" height="{H}" fill="#1b1b1b"/>'
    for i, s in enumerate(("File", "Edit", "View", "Sort")): b += t(56 + i * 58, 34, s, 13.5, ACC_TXT, 500)
    b += f'<path d="M{W-96} 34h10M{W-30} 24l10 10M{W-20} 24l-10 10" stroke="{TXT}" stroke-width="1.7" stroke-linecap="round"/><rect x="{W-63}" y="24" width="10" height="10" rx="2" fill="none" stroke="{TXT}" stroke-width="1.6"/>'
    b += f'<path d="M22 24h14M22 29h14M22 34h14" stroke="{ACC_TXT}" stroke-width="1.6" stroke-linecap="round"/>'
    arrow = 'fill="none" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"'
    b += "".join(t(x, 72, s, 14, ACC_TXT, w) for x, s, w in ((56, "Home", 400), (120, "Pictures", 400), (201, "Summer", 700)))
    b += "".join(f'<path d="M{x} 63l4 4-4 4" stroke="{TXT}" {arrow}/>' for x in (104, 186))
    b += f'<path d="M20 84h{W-40}" stroke="{ACC_TXT}" stroke-opacity=".8"/>'
    def check(x, y, col=ACC_TXT, tick="#10202e"):
        return f'<circle cx="{x}" cy="{y}" r="8" fill="{col}"/><path d="M{x-3.5} {y}l2.5 2.500 4.500-5" stroke="{tick}" {arrow}/>'
    # name, mark, place in the folder, close
    b += t(20, 110, "IMG_0214.jpg", 14, TXT, 700)
    b += f'<rect x="{W-202}" y="98" width="16" height="16" rx="4" fill="{ACC_TXT}"/><path d="M{W-198} 106l3 3 5-6" stroke="#10202e" {arrow}/>' + t(W - 178, 111, "Marked", 14) + t(W - 112, 111, "14 / 120", 14)
    b += f'<path d="M{W-32} 102l8 8M{W-24} 102l-8 8" stroke="{TXT}" {arrow}/>'
    b += scene("alps", 212, 126, 576, 348, 0)
    b += f'<path d="M34 294l-6 6 6 6M{W-34} 294l6 6-6 6" stroke="{TXT}" {arrow}/>'
    # the strip
    kinds = [("sea", 0), ("sea", 1), ("hills", 0), ("field", 0), ("alps", 1), ("dusk", 0), ("hills", 0), ("field", 0), ("sea", 0)]
    cell = 96
    for i, (kind, marked) in enumerate(kinds):
        x = (W - cell * 9 + 8) // 2 + i * cell; on = i == 4
        if on: b += f'<rect x="{x-4}" y="482" width="96" height="80" rx="8" fill="{ACC_TXT}"/>'
        tall = i in (2, 7)
        b += scene(kind, x + (20 if tall else 0), 488 if tall else 494, 48 if tall else 88, 68 if tall else 56, i + 1)
        if marked: b += check(x + 6, 492)
    # what can be done with the marked ones
    b += f'<rect x="12" y="580" width="{W-24}" height="48" rx="8" fill="#262626"/>' + t(28, 609, "12 marked", 14)
    b += f'<rect x="112" y="596" width="16" height="16" rx="4" fill="none" stroke="{MUTED}" stroke-width="1.5"/>' + t(136, 609, "Show only marked", 14)
    for x, w, s in ((270, 92, "Copy to..."), (372, 96, "Move to...")):
        b += f'<rect x="{x}" y="588" width="{w}" height="32" rx="16" fill="#454545"/>' + t(x + w / 2, 609, s, 14, TXT, 500, anchor="middle")
    b += t(488, 609, "Clear marks", 14, ACC_TXT, 500)
    return svg(W, H, b, (), title="The preview in COSMIC Files: a large photo, its neighbours in a strip below with the current one highlighted and two marked, and a bar to show, copy or move the 12 marked files")

def archive_browse():
    """COSMIC Files inside a zip in list view: the zip is a crumb like a folder, its folder and pictures
    with thumbnails, and the right-click menu of the empty space as the app builds it inside an archive:
    Extract all and Open in archive manager on top, Paste off, as nothing can be written there."""
    W, H = 1100, 640
    LINE = 'stroke="#ffffff" stroke-opacity=".1"'
    b, syms, lx, ly = files_window(W, H, ["Home", "Downloads", "Fotobuch 2022.zip", "Fotos"])
    rx = W - 16 - 24  # right end of the list
    xm, xs = lx + 470, rx - 12  # Modified, Size (right aligned)
    hy = ly + 62
    b += t(lx + 12, hy, "Name", 13.5, TXT, 600) + t(xm, hy, "Modified", 13.5, TXT, 600) + t(xs, hy, "Size", 13.5, TXT, 600, "end")
    b += f'<path d="M{lx+56} {hy-8}l4 4 4-4" fill="none" stroke="{TXT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>'
    rows = [("Edited", None, "14 Aug 2022 18:40", "9 items"),
            ("IMG_2041.jpg", ("sea", 0), "02 Aug 2022 10:12", "4.1 MB"),
            ("IMG_2042.jpg", ("alps", 0), "02 Aug 2022 10:15", "3.8 MB"),
            ("IMG_2057.jpg", ("hills", 0), "05 Aug 2022 16:03", "4.4 MB"),
            ("IMG_2063.jpg", ("hills", 1), "05 Aug 2022 18:27", "3.6 MB"),
            ("IMG_2078.jpg", ("field", 0), "09 Aug 2022 11:50", "4.0 MB"),
            ("IMG_2090.jpg", ("dusk", 0), "11 Aug 2022 20:31", "2.9 MB")]
    y = hy + 14
    for i, (name, thumb, mod, size) in enumerate(rows):
        b += f'<path d="M{lx} {y}h{rx-lx}" {LINE}/>'
        if thumb is None: b += icon("folder", lx + 8, y + 6, 32)
        else:
            kind, tall = thumb
            b += scene(kind, lx + 14, y + 6, 20, 32, i) if tall else scene(kind, lx + 8, y + 10, 32, 24, i)
        b += t(lx + 52, y + 27, name, 14) + t(xm, y + 27, mod, 14, MUTED) + t(xs, y + 27, size, 14, MUTED, anchor="end")
        y += 44
    # right click on the empty space below the list; the menu opens upwards, as it would not fit below
    px, py = lx + 222, H - 64
    mw, rh = 248, 32
    menu = [("Extract all", ""), ("Open in archive manager", ""), ("Open in terminal", ""), None,
            ("Select all", ""), ("Paste", "off"), None, ("Grid view", ""), ("List view", "tick"), None,
            ("Sort by name", "sort"), ("Sort by modified", ""), ("Sort by size", "")]
    mh = 12 + sum(13 if r is None else rh for r in menu)
    mx, my = px, py - mh
    b += shadow_rect(mx, my, mw, mh, 12, "#262626")
    cy = my + 6
    st = f'fill="none" stroke="{TXT}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    for r in menu:
        if r is None:
            b += f'<rect x="{mx+12}" y="{cy+6}" width="{mw-24}" height="1" fill="#ffffff" fill-opacity=".1"/>'; cy += 13; continue
        lab, kind = r
        if lab == "Extract all": b += f'<rect x="{mx+6}" y="{cy}" width="{mw-12}" height="{rh}" rx="8" fill="#ffffff" fill-opacity=".09"/>'
        # entries of a group with a mark keep room for it, so their labels line up
        tx = mx + 40 if lab.startswith(("Grid", "List", "Sort")) else mx + 18
        if kind == "tick": b += f'<path d="M{mx+17} {cy+16}l4 4 7-8" {st}/>'
        if kind == "sort": b += f'<path d="M{mx+18} {cy+11}h10M{mx+18} {cy+16}h7M{mx+18} {cy+21}h4" {st}/>'
        b += t(tx, cy + rh / 2 + 5, lab, 14, TXT, op=.4 if kind == "off" else None)
        cy += rh
    b += f'<path d="M{px} {py}l0 17 4.5-4.2 3 6.6 2.6-1.2-3-6.4 6-.4z" fill="#fff" stroke="#111" stroke-width="1.2" stroke-linejoin="round"/>'
    s = svg(W, H, b, ("folder",), wall=True, title="COSMIC Files inside the zip file Fotobuch 2022.zip in list view: the path bar shows the zip like a folder, the list shows a folder and six photos with thumbnails, dates and sizes, and the right-click menu offers Extract all and Open in archive manager, with Paste turned off because archives are read-only")
    return s.replace("<defs>", "<defs>" + syms, 1)

def transfers():
    W, H = 1000, 560
    LINE = 'stroke="#ffffff" stroke-opacity=".1"'
    b = f'<rect width="{W}" height="{H}" fill="#1b1b1b"/>'
    for i, s in enumerate(("File", "Edit", "View", "Sort")): b += t(56 + i * 58, 34, s, 13.5, ACC_TXT, 500)
    b += f'<path d="M{W-96} 34h10M{W-30} 24l10 10M{W-20} 24l-10 10" stroke="{TXT}" stroke-width="1.7" stroke-linecap="round"/><rect x="{W-63}" y="24" width="10" height="10" rx="2" fill="none" stroke="{TXT}" stroke-width="1.6"/>'
    b += f'<path d="M22 24h14M22 29h14M22 34h14" stroke="{ACC_TXT}" stroke-width="1.6" stroke-linecap="round"/>'
    # left: the target folder, with the files that arrived
    b += t(28, 82, "Backup", 19, TXT, 600)
    files = [("Alps.mkv", "4.2 GB", "#e8703a"), ("Beach.mkv", "3.8 GB", "#e8703a"), ("Castle.mkv", "1.9 GB", "#e8703a"),
             ("Song 1.flac", "31 MB", "#a55ae0"), ("Song 2.flac", "28 MB", "#a55ae0"), ("Song 3.flac", "35 MB", "#a55ae0")]
    for i, (name, size, col) in enumerate(files):
        y = 104 + i * 56
        b += f'<rect x="28" y="{y}" width="40" height="34" rx="6" fill="{col}"/>'
        if name.endswith("mkv"): b += f'<path d="M43 {y+10}l13 7-13 7z" fill="#fff"/>'
        else: b += f'<path d="M45 {y+24}v-14l10-2v14" fill="none" stroke="#fff" stroke-width="2"/><circle cx="42.5" cy="{y+24}" r="2.8" fill="#fff"/><circle cx="52.5" cy="{y+22}" r="2.8" fill="#fff"/>'
        b += t(82, y + 15, name, 14) + t(82, y + 32, size, 12, MUTED)
        if i < 5: b += f'<path d="M28 {y+45}h412" {LINE}/>'
    # right: the list of transfers
    X, PW = 470, 506
    b += f'<rect x="{X}" y="54" width="{PW}" height="410" rx="10" fill="#262626"/>' + t(X + 24, 90, "Edit history", 19, TXT, 600)
    def glyph(kind, x, y, col=TXT):
        d = {"pause": "M-3 -5v10M3 -5v10", "close": "M-4 -4l8 8M4 -4l-8 8", "up": "M-5 3l5-5 5 5", "down": "M-5 -3l5 5 5-5",
             "first": "M-5 4l5-5 5 5M0 -6v.1", "retry": "M4.500 -2.500a5 5 0 1 0 .5 3.500M5 -6v4h-4"}.get(kind)
        if kind == "play": return f'<path transform="translate({x},{y})" d="M-4 -6l10 6-10 6z" fill="{col}"/>'
        return f'<path transform="translate({x},{y})" d="{d}" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'
    def card(y, h): return f'<rect x="{X+24}" y="{y}" width="{PW-48}" height="{h}" rx="9" fill="#353535"/>'
    xl, xr = X + 42, X + PW - 42
    b += t(X + 24, 122, "Pending", 13.5, TXT, 600) + card(132, 184)
    b += f'<rect x="{xl}" y="154" width="340" height="4" rx="2" fill="#6a6a6a"/><rect x="{xl}" y="154" width="216" height="4" rx="2" fill="{ACC_TXT}"/>'
    b += glyph("pause", xr - 34, 156) + glyph("close", xr, 156)
    b += t(xl, 184, 'Copy "Alps.mkv" and 243 more to "Backup"', 14) + t(xl, 202, "64%", 12, MUTED) + t(xl + 40, 202, "Castle.mkv", 12, MUTED)
    b += t(xl, 220, "156 of 244 files · 9.9 GB of 15.4 GB · 112 MB/s · 0:49 left", 12, MUTED)
    b += f'<path d="M{X+24} 238h{PW-48}" {LINE}/>'
    b += t(xl, 264, 'Move "Photo 1.jpg" and 19,999 more to "Archive"', 14) + t(xl, 282, "waiting", 12, MUTED)
    for i, k in enumerate(("play", "first", "up", "down")): b += glyph(k, xl + 8 + i * 32, 300)
    b += glyph("close", xr, 300)
    b += t(X + 24, 344, "Failed", 13.5, TXT, 600) + card(354, 92)
    b += t(xl, 382, 'Could not copy "Concert.mkv" to "USB stick"', 14, TXT, 600)
    b += t(xl, 403, '"Concert.mkv": The file is too large for this drive.', 13) + t(xl, 422, "FAT32 drives take up to 4 GB per file.", 13)
    b += glyph("retry", xr, 400)
    # footer
    b += f'<rect x="12" y="476" width="{W-24}" height="72" rx="10" fill="#262626"/>'
    b += f'<rect x="28" y="496" width="868" height="4" rx="2" fill="#6a6a6a"/><rect x="28" y="496" width="556" height="4" rx="2" fill="{ACC_TXT}"/>'
    b += glyph("pause", 922, 498) + glyph("close", 956, 498)
    b += t(28, 528, 'Copying 244 items from "Summer holiday" to "Backup" (64%) · 1 waiting', 13.5) + t(W - 28, 528, "Details", 13.5, ACC_TXT, 500, "end")
    return svg(W, H, b, title="COSMIC Files with the list of transfers: one copy running with progress, speed and time left, a move of 20,000 files waiting with buttons to start it or change the order, and a failed copy with its reason and a retry button")

def transfer_dialogs():
    W, H = 1000, 500
    b = f'<rect width="{W}" height="{H}" fill="#1b1b1b"/>'
    def panel(x, w, h): return f'<rect x="{x}" y="24" width="{w}" height="{h}" rx="14" fill="#262626" stroke="#ffffff" stroke-opacity=".16"/>'
    # left: after a restart
    b += panel(24, 476, 276)
    b += '<rect x="52" y="56" width="34" height="34" rx="5" fill="#6c7ce0" transform="rotate(45 69 73)"/>' + t(69, 81, "?", 23, "#ffffff", 700, "middle")
    b += t(112, 70, "Continue interrupted transfers?", 19, TXT, 700) + t(112, 98, "Files that are already complete are not copied again.", 13.5)
    for i, s in enumerate(('Copy "Alps.mkv" and 243 more to "Backup"', 'Move "Photo 1.jpg" and 19,999 more to "Archive"', 'Copy "Concert.mkv" to "USB drive"')):
        b += t(112, 138 + i * 32, s, 14)
    b += dialog_btn(300, 244, 72, "Later") + dialog_btn(382, 244, 94, "Continue", True)
    # right: a new 7z archive
    X, PW = 520, 456
    def dropdown(x, y, w, label):
        return (f'<rect x="{x}" y="{y}" width="{w}" height="32" rx="8" fill="#ffffff" fill-opacity=".1"/>' + t(x + 12, y + 21, label, 14)
                + f'<path d="M{x+w-21} {y+14}l4 4 4-4" fill="none" stroke="{TXT}" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>')
    xl, w = X + 24, PW - 48
    b += panel(X, PW, H - 48) + t(xl, 62, "Create archive", 19, TXT, 700)
    b += t(xl, 94, "File name", 13.5) + text_input(xl, 102, w - 90, "Summer holiday") + dropdown(xl + w - 80, 102, 80, ".7z")
    b += t(xl, 158, "Password", 13.5) + text_input(xl, 166, w, "\u2022" * 12)
    b += checkbox(xl, 230, True) + t(xl + 24, 230, "Hide file names", 14)
    b += t(xl, 264, "Compression level", 13.5) + dropdown(xl, 272, 120, "Normal")
    b += t(xl, 330, "Split into files of", 13.5) + dropdown(xl, 338, 200, "4 GB (fits on FAT32)")
    b += dialog_btn(X + PW - 188, 420, 78, "Cancel") + dialog_btn(X + PW - 102, 420, 78, "Create", True)
    return svg(W, H, b, title="Two dialogs of COSMIC Files: one asks after a restart whether to continue three interrupted transfers, the other creates a 7z archive with a password, a compression level, a split size and hidden file names")

write("hero.svg", hero()); write("social.svg", social()); write("taskbar.svg", taskbar()); write("taskbar-preview.svg", preview())
write("taskbar-menu.svg", menus()); write("tray-colors.svg", traycol()); write("ws-keeper.svg", wsk()); write("show-desktop.svg", showd())
write("text-editor.svg", texteditor()); write("text-editor-changes.svg", changes()); write("text-editor-compare.svg", compare()); write("text-editor-views.svg", views())
write("text-editor-slash.svg", slash()); write("text-editor-markdown.svg", mdedit()); write("taskbar-pin.svg", wspin())
write("text-editor-hero.svg", editor_hero()); write("taskbar-vertical.svg", vertical())
write("text-editor-find.svg", find()); write("text-editor-find-all.svg", find_all()); write("text-editor-find-in-files.svg", find_files())
write("files-folder-icon.svg", folder_icon()); write("files-transfers.svg", transfers()); write("files-photos.svg", photo_preview()); write("files-dialogs.svg", transfer_dialogs())
write("files-archive.svg", archive_browse())
