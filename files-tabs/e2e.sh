#!/usr/bin/env bash
# End-to-end test of the patched file manager: real windows, real key presses and clicks, on an
# invisible desktop (headless sway) with its own home folder, so it never touches yours.
#
#   files-tabs/e2e.sh [binary]     default: the last build, else the installed one
#
# E2E_DIR=<folder>   where the copies go, for example on a network share (default: a temp folder)
# E2E_MB=<n>         size of each of the three test files (default 3000; about 100 for a slow target).
#                    On a fast disk keep the default: small files finish before the waiting steps look.
# E2E_KEEP=1         keep the screenshots and logs
#
# Needs: sudo apt install sway wtype grim. Results are read from the files and the transfer journal,
# a screenshot is kept for every failed step. Clicks use fixed positions at 1100x900.
set -euo pipefail
R="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BIN="${1:-${XDG_CACHE_HOME:-$HOME/.cache}/files-tabs/cosmic-files/target/release/cosmic-files}"
[[ -x "$BIN" ]] || BIN="$HOME/.local/bin/cosmic-files-tabs"
MB="${E2E_MB:-3000}"
for tool in sway wtype grim swaymsg dbus-run-session python3; do
  command -v "$tool" >/dev/null || { echo "$tool not found: sudo apt install sway wtype grim" >&2; exit 2; }
done

W="$(mktemp -d)"                                  # home, runtime folder, sources, logs
OUT="$(mktemp -d "${E2E_DIR:-$W}/files-e2e.XXXXXX")"   # targets
SHM="$(mktemp -d /dev/shm/files-e2e.XXXXXX)"      # another file system, for moves
PIDS=()
cleanup() {
  local status=$?
  set +e
  kill $(jobs -p) "${PIDS[@]}" 2>/dev/null
  [[ -z "${SWAYSOCK:-}" ]] || swaymsg -q exit 2>/dev/null
  sleep 1
  # The D-Bus daemon and the gvfs services it started do not end by themselves. Each one left behind keeps
  # looking at every mounted drive. They are known by the runtime folder in their environment.
  for signal in TERM KILL; do
    for proc in /proc/[0-9]*; do
      ! grep -qzxF "XDG_RUNTIME_DIR=$W/run" "$proc/environ" 2>/dev/null || kill -$signal "${proc#/proc/}" 2>/dev/null
    done
    sleep 0.5
  done
  ! mountpoint -q "$W/run/gvfs" || fusermount3 -u "$W/run/gvfs" 2>/dev/null
  rm -rf "${OUT:?}" "${SHM:?}" "${W:?}/src" "${W:?}/moved"
  if [[ $status -ne 0 || -n "${E2E_KEEP:-}" ]]; then echo "Logs and screenshots: $W"
  else rm -rf --one-file-system "${W:?}"; fi
  exit "$status"
}
trap cleanup EXIT

mkdir -p "$W"/{home,run,src,shots}; chmod 700 "$W/run"
export HOME="$W/home" XDG_RUNTIME_DIR="$W/run"
export XDG_STATE_HOME="$HOME/.local/state" XDG_CONFIG_HOME="$HOME/.config"
export XDG_DATA_HOME="$HOME/.local/share" XDG_CACHE_HOME="$HOME/.cache"
export WLR_BACKENDS=headless WLR_RENDERER=pixman WLR_LIBINPUT_NO_DEVICES=1
export ICED_BACKEND=tiny-skia LIBGL_ALWAYS_SOFTWARE=1 LANG=C.UTF-8
unset DISPLAY WAYLAND_DISPLAY SWAYSOCK DBUS_SESSION_BUS_ADDRESS
CONFIG="$XDG_CONFIG_HOME/cosmic/com.system76.CosmicFiles/v1"
JOURNAL="$XDG_STATE_HOME/cosmic-files-tabs/transfers"
mkdir -p "$CONFIG"

# --- the invisible desktop -------------------------------------------------------------------------
cat > "$W/sway.conf" <<CONF
output HEADLESS-1 resolution 1100x900
default_border none
workspace_layout tabbed
exec sh -c 'env > "$W/env.tmp"; mv "$W/env.tmp" "$W/env"'
CONF
dbus-run-session -- sway --unsupported-gpu -c "$W/sway.conf" > "$W/sway.log" 2>&1 &
until_true() {   # until_true <seconds> <command...>
  local end=$((SECONDS + $1)); shift
  until "$@"; do (( SECONDS < end )) || return 1; sleep 0.1; done
}
until_true 20 test -e "$W/env" || { echo "sway did not start:" >&2; tail -5 "$W/sway.log" >&2; exit 1; }
for name in WAYLAND_DISPLAY SWAYSOCK DBUS_SESSION_BUS_ADDRESS; do
  export "$name=$(sed -n "s/^$name=//p" "$W/env")"
done
wtype -s 2000000000 & # keeps a virtual keyboard, so that windows get keyboard focus
mkfifo "$W/pointer"
exec 9<> "$W/pointer"
python3 -I "$R/e2e_pointer.py" <&9 > "$W/pointer.log" 2>&1 &
sleep 1

click() { echo "$1 $2" >&9; sleep 0.7; }
key() { wtype -s 200 -M ctrl -s 100 "$1" -s 100 -m ctrl -s 100; sleep 0.3; }
focus() { swaymsg -q "[title=\"^$1 \"] focus"; sleep 0.6; }
open_window() {   # open_window <folder>: one process per window, as from the launcher
  "$BIN" --no-daemon "$1" >> "$W/app.log" 2>&1 &
  PIDS+=("$!"); LAST=$!
  until_true 20 sh -c "swaymsg -t get_tree | grep -q '\"name\": \"$(basename "$1") '" || fail "no window for $1"
  sleep 1.5
}
close_all() { kill -9 "${PIDS[@]}" 2>/dev/null || true; wait "${PIDS[@]}" 2>/dev/null || true; PIDS=(); sleep 0.5; }
fail() { grim "$W/shots/failed.png" || true; echo "FAILED  $STEP: $1" >&2; exit 1; }
step() { STEP="$1"; }
ok() { echo "ok      $STEP"; }

state_of() {   # state_of <target folder>: state of its newest transfer
  python3 -I - "$JOURNAL" "$1" <<'PY'
import json, pathlib, sys
found = ""
for path in sorted(pathlib.Path(sys.argv[1]).glob("*.json")):
    record = json.loads(path.read_text())
    if record["to"].rstrip("/") == sys.argv[2]:
        found = record["state"]
print(found)
PY
}
is_state() { [[ "$(state_of "$1")" == "$2" ]]; }
has_part_of() { [[ -s "$1" ]]; }
same() { diff -rq "$W/src" "$1" > "$W/diff.log" || fail "$1 differs: $(head -3 "$W/diff.log")"; }
highlighted_button() {   # prints the middle of the dialog's highlighted button, if there is one
  grim -t ppm - | python3 -I -c '
import sys
data = sys.stdin.buffer.read()
head = data.split(b"\n", 3)
width, height = map(int, head[1].split())
pixels = head[3]
found = []
for y in range(250, height - 120):
    for x in range(560, 860):
        r, g, b = pixels[3 * (y * width + x):][:3]
        if abs(r - 99) < 12 and abs(g - 208) < 12 and abs(b - 223) < 12:
            found.append((x, y))
if len(found) > 1000:
    xs, ys = zip(*found)
    print((min(xs) + max(xs)) // 2, (min(ys) + max(ys)) // 2)'
}
dialog_open() { BUTTON="$(highlighted_button)"; [[ -n "$BUTTON" ]]; }
# The second click only moves the mouse away: a button under it has another colour.
confirm() { until_true "$1" dialog_open || fail "no dialog"; click $BUTTON; click 150 700; }
copy_sources() { focus src; click 700 800; key a; key "$1"; sleep 0.5; }
paste_into() { focus "$(basename "$1")"; click 700 700; key v; }

PAUSE="1032 799"; CLOSE="1076 49"

for i in 1 2 3; do   # random start, so that a mixed up file is noticed
  head -c 1M /dev/urandom > "$W/src/film$i.bin"; truncate -s "${MB}M" "$W/src/film$i.bin"
done
mkdir "$W/src/small"; for i in $(seq 1500); do echo "$i" > "$W/src/small/$i"; done
mkdir "$OUT"/{one,two,three}
WAIT=$((120 + MB / 5))

step "a second window waits for the first"
open_window "$W/src"; open_window "$OUT/one"; open_window "$OUT/two"
copy_sources c; paste_into "$OUT/one"; paste_into "$OUT/two"
until_true 20 has_part_of "$OUT/one/film1.bin" || fail "the first copy did not start"
[[ -z "$(ls "$OUT/two")" ]] || fail "both copies run"
is_state "$OUT/two" Open || fail "the second copy is not in the journal"
ok

step "pausing lets the other window go on"
until_true "$WAIT" has_part_of "$OUT/one/film2.bin" || fail "no second file"
focus one; click $PAUSE
until_true 20 has_part_of "$OUT/two/film1.bin" || fail "the second copy did not start"
is_state "$OUT/one" Open || fail "paused copy ended"
ok

step "closing a window with a paused copy ends it and keeps it for later"
one=${PIDS[1]}; focus one; click $CLOSE
until_true 20 sh -c "! kill -0 $one 2>/dev/null" || fail "the process still runs"
is_state "$OUT/one" Open || fail "it would not be offered again"
ok

step "a crash in the middle of a file"
until_true "$WAIT" has_part_of "$OUT/two/film2.bin" || fail "no second file"
close_all
is_state "$OUT/two" Open || fail "state is $(state_of "$OUT/two")"
inode="$(stat -c %i "$OUT/two/film1.bin")"
ok

step "continuing without the source is an error, not a finished copy"
mv "$W/src" "$W/unplugged"
open_window "$OUT/three"; confirm 10   # "Continue interrupted transfers?"
until_true 30 is_state "$OUT/two" Failed || fail "state is $(state_of "$OUT/two")"
until_true 30 is_state "$OUT/one" Failed || fail "state is $(state_of "$OUT/one")"
ok

step "retry copies the rest and keeps what is complete"
mv "$W/unplugged" "$W/src"
confirm 10                            # Retry, in one dialog or in two
! until_true 3 dialog_open || click $BUTTON
until_true $((2 * WAIT)) is_state "$OUT/one" Done || fail "first copy: $(state_of "$OUT/one")"
until_true $((2 * WAIT)) is_state "$OUT/two" Done || fail "second copy: $(state_of "$OUT/two")"
same "$OUT/one"; same "$OUT/two"
[[ "$(stat -c %i "$OUT/two/film1.bin")" == "$inode" ]] || fail "film1.bin was copied again"
close_all
ok

step "copy with CRC check"
# Nothing has to be caught in the middle from here on, so the files can be smaller.
truncate -s "$((MB / 10 + 1))M" "$W"/src/film?.bin
echo true > "$CONFIG/verify_transfers"
open_window "$W/src"; open_window "$OUT/three"
before="$(ls "$JOURNAL"/*.log)"
copy_sources c; paste_into "$OUT/three"
# The log is emptied when the transfer is done, so it is recorded while the copy runs.
new_log() { log="$(comm -13 <(echo "$before") <(ls "$JOURNAL"/*.log))"; [[ -n "$log" ]]; }
until_true "$WAIT" new_log || fail "no transfer started"
tail -n +1 -f "$log" > "$W/checked.log" 2>/dev/null & PIDS+=($!)
until_true $((3 * WAIT)) is_state "$OUT/three" Done || fail "state is $(state_of "$OUT/three")"
same "$OUT/three"
# Without the check, small files are not "safe" yet when they are logged.
while read -r name; do
  grep -F '"Done"' "$W/checked.log" | grep -F "/$name\"" | grep -q '"safe":true' || fail "$name was not checked"
done < <(find "$W/src" -type f -size -1024k -printf '%f\n')
! grep -q '"safe":false' "$W/checked.log" || fail "not every file was checked"
[[ ! -s "$log" ]] || fail "the log of the finished copy was not emptied"
close_all; rm "$CONFIG/verify_transfers"
ok

step "move to another file system"
mkdir "$W/moved"; cp -r "$W/src/small" "$W/moved/"; mkdir "$SHM/target"
open_window "$W/moved"; open_window "$SHM/target"
focus moved; click 700 700; key a; key x; sleep 0.5; paste_into "$SHM/target"
until_true 60 is_state "$SHM/target" Done || fail "state is $(state_of "$SHM/target")"
diff -rq "$W/src/small" "$SHM/target/small" >/dev/null || fail "copies differ"
[[ -z "$(ls "$W/moved")" ]] || fail "originals are still there"
close_all
ok

step "300 failures are one dialog"
mkdir "$OUT/four"
python3 -I - "$JOURNAL" "$W/missing" "$OUT/four/" <<'PY'
import json, sys
journal, source, target = sys.argv[1:]
for i in range(300):
    name = f"{source}/{'a very long name ' * 12}{i}"
    record = {"moving": None, "paths": [name], "to": target, "verify": False, "state": "Open"}
    open(f"{journal}/{9000 + i}.log", "w").close()
    json.dump(record, open(f"{journal}/{9000 + i}.json", "w"))
PY
open_window "$OUT/four"; confirm 10
all_failed() { [[ "$(grep -l '"state": *"Failed"' "$JOURNAL"/9*.json | wc -l)" == 300 ]]; }
until_true 60 all_failed || fail "not all failed"
until_true 10 dialog_open || fail "no dialog"
read -r x y <<< "$BUTTON"; click $((x - 78)) "$y"   # Cancel, left of Retry
click 150 700
! until_true 2 dialog_open || fail "there is another dialog"
close_all
ok

! grep -i "panicked" "$W/app.log" || fail "the file manager crashed"
echo "All end-to-end tests passed ($BIN)."
