#!/usr/bin/env bash
# End-to-end test of the panel patch on an invisible desktop (headless sway, in it a nested
# cosmic-comp and the panel), with its own home, runtime folder and D-Bus. Your desktop is not
# touched. A small applet (e2e_applet.py) opens popups with rounded corners and changes their size.
#
#   panel/e2e.sh                        the last build, else the installed patched panel
#   panel/e2e.sh /usr/bin/cosmic-panel  another binary; the unpatched panel fails at "shrink"
#
# Needs sway and dbus-run-session. About 15 seconds per case.
set -euo pipefail
R="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -z "${E2E_INNER:-}" ]]; then
  PANEL="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/panel/cosmic-panel/target/release/cosmic-panel}"
  [[ -x "$PANEL" ]] || PANEL="$HOME/.local/bin/cosmic-panel"
  [[ -x "$PANEL" ]] || { echo "no patched panel: run panel/build.sh first" >&2; exit 1; }
  status=0
  for mode in shrink grow control noradius; do
    W="$(mktemp -d "${TMPDIR:-/tmp}/panel-e2e.XXXXXX")"; mkdir -p "$W/home" "$W/run"; chmod 700 "$W/run"
    if env -i E2E_INNER=1 W="$W" PATH=/usr/bin:/bin HOME="$W/home" XDG_RUNTIME_DIR="$W/run" LANG=C.UTF-8 \
      XDG_CURRENT_DESKTOP=COSMIC LIBGL_ALWAYS_SOFTWARE=1 WLR_BACKENDS=headless WLR_RENDERER=pixman \
      WLR_LIBINPUT_NO_DEVICES=1 timeout -k 5 90 dbus-run-session -- bash "$R/e2e.sh" "$mode" "$PANEL"
    then echo "ok      $mode"; rm -rf "${W:?}"
    else echo "FAILED  $mode, logs: $W"; status=1; fi
  done
  exit "$status"
fi

MODE="$1" PANEL="$2" PIDS=()
trap 'kill "${PIDS[@]}" 2>/dev/null || true; sleep 0.5; kill -9 "${PIDS[@]}" 2>/dev/null || true' EXIT
until_true() { local end=$((SECONDS + $1)); shift; until "$@"; do (( SECONDS < end )) || return 1; sleep 0.1; done; }
echo "output HEADLESS-1 resolution 1280x800" > "$W/sway.conf"
sway --unsupported-gpu -c "$W/sway.conf" > "$W/sway.log" 2>&1 & PIDS+=($!)
until_true 20 test -S "$W/run/wayland-1" || { echo "sway did not start" >&2; exit 1; }
WAYLAND_DISPLAY=wayland-1 COSMIC_BACKEND=winit /usr/bin/cosmic-comp > "$W/comp.log" 2>&1 & PIDS+=($!)
until_true 20 test -S "$W/run/wayland-2" || { echo "cosmic-comp did not start" >&2; exit 1; }

C="$HOME/.config/cosmic" A="$HOME/.local/share/applications"
P="$C/com.system76.CosmicPanel.Panel/v1"
mkdir -p "$C/com.system76.CosmicPanel/v1" "$A"
cp -r /usr/share/cosmic/com.system76.CosmicPanel.Panel "$C/"
echo '["Panel"]' > "$C/com.system76.CosmicPanel/v1/entries"
echo 'Some(([], []))' > "$P/plugins_wings"
echo 'Some(["org.example.E2e"])' > "$P/plugins_center"
printf '[Desktop Entry]\nType=Application\nName=e2e\nExec=python3 -I %s %s %s\nNoDisplay=true\nX-CosmicApplet=true\n' \
  "$R/e2e_applet.py" "$MODE" "$W/applet.log" > "$A/org.example.E2e.desktop"
WAYLAND_DISPLAY=wayland-2 "$PANEL" > "$W/panel.log" 2>&1 & PANEL_PID=$!; PIDS+=("$PANEL_PID")

finished() {
  grep -qs "ALL ROUNDS DONE" "$W/applet.log" || grep -qs "Protocol error" "$W/panel.log" || ! kill -0 "$PANEL_PID" 2>/dev/null
}
until_true 60 finished || { echo "timeout" >&2; exit 1; }
if grep -m1 "corner radius too large" "$W/panel.log" >&2; then exit 1; fi
grep -q "ALL ROUNDS DONE" "$W/applet.log" && ! grep -q "Protocol error" "$W/panel.log" && kill -0 "$PANEL_PID"
