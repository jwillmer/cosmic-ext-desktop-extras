#!/usr/bin/env bash
# End-to-end test of dragging a file over the taskbar, on an invisible desktop (headless sway, in it
# a nested cosmic-comp, the panel and the taskbar) with its own home, runtime folder and D-Bus. Your
# desktop is not touched. A window that offers a file covers one that takes files.
#
#   taskbar/e2e.sh            the last build, else the installed taskbar
#   taskbar/e2e.sh <binary>   another build of the patched taskbar
#
# E2E_KEEP=1 keeps the logs and screenshots. Needs sway, grim, dbus-run-session and python3-gi (GTK 3).
# The cases run at the same time, under a minute.
set -euo pipefail
R="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -z "${E2E_INNER:-}" ]]; then
  BIN="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/minimize-ws/cosmic-applets/target/release/cosmic-applet-minimize}"
  [[ -x "$BIN" ]] || BIN="$HOME/.local/bin/cosmic-applet-minimize-ws"
  [[ -x "$BIN" ]] || { echo "no patched taskbar: run taskbar/build.sh first" >&2; exit 1; }
  PANEL="$HOME/.local/bin/cosmic-panel"; [[ -x "$PANEL" ]] || PANEL=/usr/bin/cosmic-panel
  run_case() {
    local mode="$1" W; W="$(mktemp -d "${TMPDIR:-/tmp}/taskbar-e2e.XXXXXX")"
    mkdir -p "$W/home" "$W/run"; chmod 700 "$W/run"
    if env -i E2E_INNER=1 W="$W" PATH=/usr/bin:/bin HOME="$W/home" XDG_RUNTIME_DIR="$W/run" LANG=C.UTF-8 \
      XDG_CURRENT_DESKTOP=COSMIC GIO_USE_VFS=local NO_AT_BRIDGE=1 LIBGL_ALWAYS_SOFTWARE=1 WLR_BACKENDS=headless WLR_RENDERER=pixman \
      WLR_LIBINPUT_NO_DEVICES=1 timeout -k 5 90 dbus-run-session -- bash "$R/e2e.sh" "$mode" "$BIN" "$PANEL" > "$W/session.log" 2> "$W/errors.log"
    then
      echo "ok      $mode"
      if [[ -n "${E2E_KEEP:-}" ]]; then echo "        logs: $W"; else rm -rf "${W:?}"; fi
    else echo "FAILED  $mode: $(grep "^$mode: " "$W/errors.log" || echo "timeout or crash"), logs: $W"; return 1; fi
  }
  jobs=(); status=0
  for mode in hold minimized pass drop; do run_case "$mode" & jobs+=($!); done
  for job in "${jobs[@]}"; do wait "$job" || status=1; done
  exit "$status"
fi

MODE="$1" BIN="$2" PANEL="$3" PIDS=()
trap 'kill "${PIDS[@]}" 2>/dev/null || true; sleep 0.5; kill -9 "${PIDS[@]}" 2>/dev/null || true' EXIT
until_true() { local end=$((SECONDS + $1)); shift; until "$@"; do (( SECONDS < end )) || return 1; sleep 0.1; done; }
fail() { echo "$MODE: $1" >&2; exit 1; }
printf 'output HEADLESS-1 resolution 1280x800\ndefault_border none\n' > "$W/sway.conf"
sway --unsupported-gpu -c "$W/sway.conf" > "$W/sway.log" 2>&1 & PIDS+=($!)
until_true 20 test -S "$W/run/wayland-1" || fail "sway did not start"
WAYLAND_DISPLAY=wayland-1 COSMIC_BACKEND=winit /usr/bin/cosmic-comp > "$W/comp.log" 2>&1 & PIDS+=($!)
until_true 20 test -S "$W/run/wayland-2" || fail "cosmic-comp did not start"

# One bottom panel with the taskbar at its left end; every item has the same width.
C="$HOME/.config/cosmic" A="$HOME/.local/share/applications"
P="$C/com.system76.CosmicPanel.Panel/v1" ID=com.system76.CosmicAppletMinimize
mkdir -p "$C/com.system76.CosmicPanel/v1" "$A" "$HOME/.config/minimize-ws"
cp -r /usr/share/cosmic/com.system76.CosmicPanel.Panel "$C/"
echo '["Panel"]' > "$C/com.system76.CosmicPanel/v1/entries"
echo "Some(([\"$ID\"], []))" > "$P/plugins_wings"
echo 'Some([])' > "$P/plugins_center"
echo Bottom > "$P/anchor"
sed "s|^Exec=.*|Exec=$BIN|" "/usr/share/applications/$ID.desktop" > "$A/$ID.desktop"

window() {
  WAYLAND_DISPLAY=wayland-2 GDK_BACKEND=wayland python3 -I "$R/e2e_window.py" "$1" "$W/windows.log" "$MODE" 2> "$W/$1.log" &
  PIDS+=($!)
  until_true 20 grep -qs "^$1: active=True" "$W/windows.log" || fail "the $1 window did not open"
}
touch "$W/windows.log"
window target; window source
[[ "$MODE" != minimized ]] || until_true 5 grep -qs "^target: minimized" "$W/windows.log" || fail "the target window did not minimize"
# Both items are on screen: the highlighted one of the source window starts right of the first item.
items_shown() {
  WAYLAND_DISPLAY=wayland-1 grim -t ppm - | python3 -I -c '
import sys
_, size, _, pixels = sys.stdin.buffer.read().split(b"\n", 3)
width = int(size.split()[0])
row = [pixels[3 * (772 * width + x):][:3] for x in range(400)]
teal = [x for x, (r, g, b) in enumerate(row) if b > 100 and b - r > 50]
sys.exit(not (len(teal) > 60 and 90 < teal[0] < 200))'
}
# Now and then the panel stays an empty line on the nested desktop, with any taskbar: start it again.
for try in 1 2 3; do
  WAYLAND_DISPLAY=wayland-2 "$PANEL" > "$W/panel.log" 2>&1 & PANEL_PID=$!; PIDS+=("$PANEL_PID")
  if until_true 15 items_shown; then break; fi
  [[ $try -lt 3 ]] || { WAYLAND_DISPLAY=wayland-1 grim "$W/before.png"; fail "the taskbar does not show both windows"; }
  kill "$PANEL_PID"; wait "$PANEL_PID" 2>/dev/null || true
done
sleep 1
PID_FILE="$W/run/minimize-ws/taskbar.pid"

shot() { WAYLAND_DISPLAY=wayland-1 grim "$W/$1.png"; }
mouse() {   # runs the lines of its input, returns when the last one is done
  WAYLAND_DISPLAY=wayland-1 python3 -I "$R/e2e_pointer.py" > "$W/pointer.log" 2>&1 || fail "the virtual mouse failed"
}
# The item of the target window is the first one, at the bottom left.
shot before
: > "$W/windows.log"
start="move 640 400|down|move 640 440|move 640 500" item="move 55 784"
case "$MODE" in
  hold | minimized) steps="$start|$item|wait 1.6|move 640 400|wait 0.3|up" ;;
  pass) steps="$start|$item|wait 0.05|move 640 300|wait 1.2|up" ;;
  drop) steps="$start|$item|wait 0.05|up|wait 1.2" ;;
esac
tr '|' '\n' <<<"$steps" | mouse
sleep 1
shot after

saw() { grep -qs "$1" "$W/windows.log"; }
saw "source: drag begins" || fail "no drag started"
! saw "DELETE" || fail "the source was asked to delete its file"
kill -0 "$(<"$PID_FILE")" 2>/dev/null || fail "the taskbar ended"
case "$MODE" in
  hold | minimized) saw "target: received \['file:///tmp/e2e-file'\]" || fail "the file did not reach the covered window" ;;
  *) ! saw "target: " || fail "the covered window came to the front" ;;
esac
