#!/usr/bin/env bash
# Build cosmic-panel with the patches in patches/ and install it for this user: panel and dock no
# longer vanish when an applet's popup with rounded corners gets smaller.
#
#   panel/build.sh              build the tested cosmic-panel commit and install it
#   panel/build.sh --uninstall  remove the patched panel, back to the system one
#
# cosmic-session starts `cosmic-panel` by name, and the session PATH has ~/.local/bin first.
# The running panel is never restarted here: cosmic-session waits longer after every panel exit.
# The change takes effect at the next login.
# Needs the same Rust toolchain and build packages as taskbar/build.sh.
set -euo pipefail
R="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SRC="${XDG_CACHE_HOME:-$HOME/.cache}/panel/cosmic-panel"
BIN="$HOME/.local/bin/cosmic-panel"
STATE="${XDG_STATE_HOME:-$HOME/.local/state}/panel"

if [[ "${1:-}" == "--uninstall" ]]; then
  rm -f "$BIN" "$STATE/built-commit"
  echo "Removed the patched panel; the system one starts at the next login."
  exit 0
fi

export PATH="$HOME/.cargo/bin:$PATH"
command -v cargo >/dev/null || { echo "cargo not found: install rustup first" >&2; exit 1; }

# Always the upstream commit the series was tested on (patches/BASE): see lib/upstream.sh.
# shellcheck source=../lib/upstream.sh
. "$R/../lib/upstream.sh"
commit="$(upstream_commit "$R")"
echo "Building cosmic-panel $commit (the tested base) + patches/"

"$R/../lib/patchset.sh" "$R" apply "$commit"
upstream_notice panel "$R"

(cd "$SRC" && cargo build --release --bin cosmic-panel)
mkdir -p "$STATE"
# Next to the target, then a rename: a panel that starts meanwhile finds a complete file.
install -Dm755 "$SRC/target/release/cosmic-panel" "$BIN.new"
mv -f "$BIN.new" "$BIN"

# taskbar/check.sh compares this with patches/BASE.
echo "$commit" > "$STATE/built-commit"
echo "Installed $BIN (cosmic-panel $commit + patches/). It starts at the next login."
