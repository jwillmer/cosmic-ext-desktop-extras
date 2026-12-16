#!/usr/bin/env bash
# Tests for lib/patchset.sh against a local "upstream" repo in a temp dir: no network, no dpkg
# (every apply/check/dev gets its commit explicitly), no real cache (XDG_CACHE_HOME is temp).
#
#   lib/test_patchset.sh    prints ok / not ok per case, exit 1 if any failed
set -uo pipefail
PS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)/patchset.sh"
ROOT="$(mktemp -d)"
trap 'rm -rf "$ROOT"' EXIT
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL="$ROOT/gitconfig"
git config --file "$GIT_CONFIG_GLOBAL" user.name test
git config --file "$GIT_CONFIG_GLOBAL" user.email test@localhost
git config --file "$GIT_CONFIG_GLOBAL" commit.gpgsign false
git config --file "$GIT_CONFIG_GLOBAL" init.defaultBranch main
git config --file "$GIT_CONFIG_GLOBAL" advice.detachedHead false

fail() { echo "FAIL: $*" >&2; exit 1; }
ps() { "$PS" "$H" "$@"; }
line() { sed -n "${2}p" "$1"; }
commit_all() { git -C "$1" add -A && git -C "$1" commit -qm "$2"; }

# Fresh world per case in $T:
#   up.git  upstream: C1 (a.txt lines 1..10), C2 (C1 + line 5 changed, inside the diff context of our line 2), C3 (C1 + line 2 changed)
#   helper  patchset.conf + patches/, $SRC cache clone, $DEV dev worktree
setup() {
  T="$ROOT/$1"; mkdir -p "$T/helper"
  export XDG_CACHE_HOME="$T/cache" TMPDIR="$T/tmp"; mkdir -p "$TMPDIR"
  H="$T/helper"; SRC="$XDG_CACHE_HOME/app/up"; DEV="$XDG_CACHE_HOME/app/dev"
  printf 'UPSTREAM=file://%s\nPACKAGE=no-such-package\nNAME=app\n' "$T/up.git" > "$H/patchset.conf"
  git init -q --bare "$T/up.git"; git -C "$T/up.git" config uploadpack.allowFilter true
  local w="$T/work"; git clone -q "$T/up.git" "$w" 2>/dev/null
  seq 1 10 > "$w/a.txt"; commit_all "$w" C1; C1="$(git -C "$w" rev-parse HEAD)"
  sed -i 's/^5$/five upstream/' "$w/a.txt"; commit_all "$w" C2; C2="$(git -C "$w" rev-parse HEAD)"
  git -C "$w" checkout -q -b conflict "$C1"
  sed -i 's/^2$/two upstream/' "$w/a.txt"; commit_all "$w" C3; C3="$(git -C "$w" rev-parse HEAD)"
  git -C "$w" push -q origin main conflict 2>/dev/null
}

# Our series on C1: patch 1 changes line 2 of a.txt, patch 2 adds new.txt. Leaves $DEV in place.
make_series() {
  ps dev "$C1" >/dev/null
  sed -i 's/^2$/two ours/' "$DEV/a.txt"; commit_all "$DEV" "ours: line 2"
  echo new > "$DEV/new.txt"; commit_all "$DEV" "ours: new file"
  ps export >/dev/null
}
drop_dev() { git -C "$SRC" worktree remove --force "$DEV"; }
assert_patched() {   # assert_patched <tree> <base>
  [[ "$(git -C "$1" rev-list --count "$2..HEAD")" == 2 ]] || fail "not 2 commits on $2 in $1"
  [[ "$(line "$1/a.txt" 2)" == "two ours" ]] || fail "line 2 not patched in $1"
  [[ -f "$1/new.txt" ]] || fail "new.txt missing in $1"
}
assert_clean() { [[ -z "$(git -C "$1" status --porcelain --ignored)" ]] || fail "$1 not clean"; }
assert_no_am() { [[ ! -d "$(git -C "$1" rev-parse --git-path rebase-apply)" ]] || fail "git am in progress in $1"; }

t_export_writes_series() {
  make_series
  [[ "$(ls "$H/patches"/*.patch | wc -l)" == 2 ]] || fail "expected 2 patches"
  [[ "$(cat "$H/patches/BASE")" == "$C1" ]] || fail "BASE is not C1"
}

t_dev_export_round_trip() {
  make_series; drop_dev
  cp -r "$H/patches" "$T/before"
  ps dev "$C1" >/dev/null
  ps export >/dev/null
  diff -r "$T/before" "$H/patches" || fail "export changed the patches"
}

t_apply_builds_tree() {
  make_series; drop_dev
  ps apply "$C1"
  assert_patched "$SRC" "$C1"
  assert_clean "$SRC"
}

t_apply_twice_idempotent() {
  make_series; drop_dev
  ps apply "$C1"
  echo junk > "$SRC/stray.txt"; echo edit >> "$SRC/a.txt"
  ps apply "$C1"
  assert_patched "$SRC" "$C1"
  assert_clean "$SRC"
  [[ "$(git -C "$SRC" rev-parse HEAD^^)" == "$C1" ]] || fail "second apply not on C1"
}

t_check_ok_and_conflict() {
  make_series; drop_dev
  local refs; refs="$(git -C "$SRC" for-each-ref refs/heads)"
  ps check "$C1" || fail "check C1 should pass"
  if ps check "$C3"; then fail "check C3 should fail"; fi
  [[ "$(git -C "$SRC" worktree list | wc -l)" == 1 ]] || fail "worktree left behind"
  [[ "$(git -C "$SRC" for-each-ref refs/heads)" == "$refs" ]] || fail "branch left behind"
  [[ -z "$(ls -A "$TMPDIR")" ]] || fail "temp dir left behind"
}

t_check_setup_failure_says_why() {
  make_series; drop_dev
  if ps check 0123456789abcdef0123456789abcdef01234567 2> "$T/err"; then fail "check of an unknown commit passed"; fi
  grep -qF "check failed: worktree setup at 0123456789abcdef" "$T/err" || fail "no setup error: $(cat "$T/err")"
  # git-lfs missing while a required lfs filter covers a checked-out file: the setup fails with a hint.
  echo '*.txt filter=lfs' > "$T/attributes"
  if GIT_CONFIG_COUNT=3 GIT_CONFIG_KEY_0=core.attributesFile GIT_CONFIG_VALUE_0="$T/attributes" \
     GIT_CONFIG_KEY_1=filter.lfs.process GIT_CONFIG_VALUE_1="git-lfs-not-here filter-process" \
     GIT_CONFIG_KEY_2=filter.lfs.required GIT_CONFIG_VALUE_2=true ps check "$C1" 2> "$T/err"; then
    fail "check passed although the worktree could not be checked out"
  fi
  grep -qF "check failed: worktree setup at $C1" "$T/err" || fail "no setup error: $(cat "$T/err")"
  grep -qxF "git-lfs not installed: sudo apt install git-lfs" "$T/err" || fail "no git-lfs hint: $(cat "$T/err")"
  [[ "$(git -C "$SRC" worktree list | wc -l)" == 1 ]] || fail "worktree left behind"
  [[ -z "$(ls -A "$TMPDIR")" ]] || fail "temp dir left behind: $(ls -A "$TMPDIR")"
}

t_check_conflict_names_patch() {
  make_series; drop_dev
  if ps check "$C3" 2> "$T/err"; then fail "check C3 should fail"; fi
  grep -qE "^check failed: 0001-ours-line-2\.patch does not apply to $C3: CONFLICT .*a\.txt" "$T/err" ||
    fail "failing patch or git error not named: $(cat "$T/err")"
  [[ "$(git -C "$SRC" worktree list | wc -l)" == 1 ]] || fail "worktree left behind"
}

# all check: one series that applies, one with a broken patch, one whose upstream cannot be cloned.
# Each is checked against the "installed" commit (dpkg-query stub), the failures listed at the end.
t_check_all_goes_on_and_sums_up() {
  make_series; drop_dev
  cp -r "$H" "$T/broken"; sed -i 's/^NAME=app$/NAME=broken/' "$T/broken/patchset.conf"
  sed -i -e 's/^index .*/index 1111111..2222222 100644/' -e 's/^-2$/-zwei/' "$T/broken/patches/0001-ours-line-2.patch"
  cp -r "$H" "$T/noclone"; printf 'UPSTREAM=file://%s/gone.git\nPACKAGE=x\nNAME=noclone\n' "$T" > "$T/noclone/patchset.conf"
  mkdir -p "$T/bin"; printf '#!/bin/sh\necho "1.0~%s"\n' "$C1" > "$T/bin/dpkg-query"; chmod +x "$T/bin/dpkg-query"
  if PATH="$T/bin:$PATH" "$PS" all check "$H" "$T/broken" "$T/noclone" > "$T/out" 2>&1; then
    fail "all check passed with two failing series: $(cat "$T/out")"
  fi
  grep -qx "ok      helper" "$T/out" || fail "good series not ok: $(cat "$T/out")"
  grep -qx "2 of 3 series failed:" "$T/out" || fail "no summary: $(cat "$T/out")"
  grep -qE "^  broken: check failed: 0001-ours-line-2\.patch does not apply" "$T/out" || fail "broken series not summed up: $(cat "$T/out")"
  grep -qE "^  noclone: check failed: clone/fetch " "$T/out" || fail "clone failure not summed up: $(cat "$T/out")"
}

t_apply_three_way() {
  make_series; drop_dev
  ps apply "$C2"
  assert_patched "$SRC" "$C2"
  [[ "$(line "$SRC/a.txt" 5)" == "five upstream" ]] || fail "upstream line 5 lost"
}

t_rebase_then_export() {
  make_series
  ps rebase "$C2" >/dev/null
  ps export >/dev/null
  [[ "$(cat "$H/patches/BASE")" == "$C2" ]] || fail "BASE is not C2"
  [[ "$(ls "$H/patches"/*.patch | wc -l)" == 2 ]] || fail "expected 2 patches"
  drop_dev
  ps check "$C2" || fail "rebased series does not apply to C2"
}

t_failed_apply_hint() {
  make_series; drop_dev
  if ps apply "$C3" 2> "$T/err"; then fail "apply C3 should fail"; fi
  grep -qF "dev $C3" "$T/err" || fail "no dev hint: $(cat "$T/err")"
  assert_no_am "$SRC"
  assert_clean "$SRC"
}

t_apply_refuses_older_than_base() {
  make_series
  ps rebase "$C2" >/dev/null
  ps export >/dev/null
  drop_dev
  if ps apply "$C1" 2> "$T/err"; then fail "apply C1 should fail: BASE is C2"; fi
  grep -qF "older than the COSMIC release these patches need ($C2)" "$T/err" || fail "no update hint: $(cat "$T/err")"
  grep -qF "sudo apt full-upgrade" "$T/err" || fail "no update command: $(cat "$T/err")"
  ps apply "$C2" || fail "apply C2 should pass"
  assert_patched "$SRC" "$C2"
}

# lib/recut.sh: dev worktree on C1 whose commits mix our new files with a change to upstream's
# a.txt, and patch-groups with two feature groups and the hooks block.
RECUT="$(dirname "$PS")/recut.sh"
make_recut_world() {
  ps dev "$C1" >/dev/null
  mkdir -p "$DEV/src"
  echo one > "$DEV/src/one.txt"; sed -i 's/^2$/two ours/' "$DEV/a.txt"; commit_all "$DEV" "mixed 1"
  echo two > "$DEV/src/two.txt"; echo extra > "$DEV/notes.txt"; commit_all "$DEV" "mixed 2"
  echo 11 >> "$DEV/a.txt"; echo one more >> "$DEV/src/one.txt"; commit_all "$DEV" "mixed 3"
  cat > "$H/patch-groups" <<'G'
# test groups
subject: Feature one
body: Adds one.
body: Trailer: test
files: src/one.txt

subject: Feature two
files: src/two.txt
files: notes.txt

subject: Hook the features in
body: Every change to upstream files.
G
  mkdir -p "$H/patches"; echo "$C1" > "$H/patches/BASE"
}

t_recut_layout_and_tree() {
  make_recut_world
  local final; final="$(git -C "$DEV" rev-parse HEAD)"
  "$RECUT" "$H" >/dev/null
  [[ "$(cd "$H/patches" && ls ./*.patch | tr '\n' ' ')" == \
     "./0001-Feature-one.patch ./0002-Feature-two.patch ./0003-Hook-the-features-in.patch " ]] ||
    fail "wrong patches: $(ls "$H/patches")"
  [[ "$(grep '^diff --git' "$H/patches/0001-Feature-one.patch")" == "diff --git a/src/one.txt b/src/one.txt" ]] ||
    fail "patch 1 touches more than src/one.txt"
  [[ "$(grep -c '^new file mode' "$H/patches/0002-Feature-two.patch")" == 2 ]] || fail "patch 2 does not add two files"
  [[ "$(grep '^diff --git' "$H/patches/0003-Hook-the-features-in.patch")" == "diff --git a/a.txt b/a.txt" ]] ||
    fail "hooks patch touches more than a.txt"
  grep -qx 'Trailer: test' "$H/patches/0001-Feature-one.patch" || fail "second body paragraph missing"
  grep -q '^From 0000000000000000000000000000000000000000' "$H/patches/0001-Feature-one.patch" || fail "no --zero-commit"
  [[ "$(cat "$H/patches/BASE")" == "$C1" ]] || fail "BASE is not C1"
  cp -r "$H/patches" "$T/first"
  "$RECUT" "$H" "$final" >/dev/null
  diff -r "$T/first" "$H/patches" || fail "a second re-cut of the same ref changed the patches"
  [[ "$(git -C "$SRC" worktree list | wc -l)" == 2 ]] || fail "re-cut worktree left behind"
  drop_dev
  ps apply "$C1"
  git -C "$SRC" diff --quiet "$final" HEAD || fail "applied series differs from the final tree"
}

t_recut_new_file_in_no_group() {
  make_recut_world
  echo stray > "$DEV/src/stray.txt"; commit_all "$DEV" "stray"
  echo old > "$H/patches/0001-old.patch"
  if "$RECUT" "$H" 2> "$T/err"; then fail "re-cut should fail on a new file in no group"; fi
  grep -qx 'src/stray.txt' "$T/err" || fail "stray file not named: $(cat "$T/err")"
  [[ "$(ls "$H/patches")" == "$(printf '0001-old.patch\nBASE')" ]] || fail "patches changed on failure"
  [[ "$(git -C "$SRC" worktree list | wc -l)" == 2 ]] || fail "re-cut worktree left behind"
}

t_recut_rejects_bad_groups() {
  make_recut_world
  echo old > "$H/patches/0001-old.patch"
  printf 'files: src/one.txt\n' > "$H/patch-groups"
  if "$RECUT" "$H" 2> "$T/err"; then fail "files before subject should fail"; fi
  grep -qF "before the first 'subject:'" "$T/err" || fail "no parse error: $(cat "$T/err")"
  printf 'subject: One\nfiles: src/one.txt src/two.txt notes.txt\n' > "$H/patch-groups"
  if "$RECUT" "$H" 2> "$T/err"; then fail "missing hooks block should fail"; fi
  grep -qF "must have no 'files:'" "$T/err" || fail "no hooks error: $(cat "$T/err")"
  printf 'subject: One\nfiles: src/one.txt src/two.txt notes.txt a.txt\n\nsubject: Hooks\n' > "$H/patch-groups"
  if "$RECUT" "$H" 2> "$T/err"; then fail "an upstream file in a group should fail"; fi
  grep -qx 'a.txt' "$T/err" || fail "a.txt not named: $(cat "$T/err")"
  printf 'subject: One\nfiles: src/one.txt src/two.txt\nsubject: Two\nfiles: notes.txt src/one.txt\n\nsubject: Hooks\n' > "$H/patch-groups"
  if "$RECUT" "$H" 2> "$T/err"; then fail "a file in two groups should fail"; fi
  grep -qF 'listed twice' "$T/err" || fail "no duplicate error: $(cat "$T/err")"
  [[ "$(ls "$H/patches")" == "$(printf '0001-old.patch\nBASE')" ]] || fail "patches changed on failure"
  [[ "$(git -C "$SRC" worktree list | wc -l)" == 2 ]] || fail "re-cut worktree left behind"
}

t_recut_identity_and_base() {
  make_recut_world
  git -C "$DEV" -c user.name=Someone -c user.email=someone@example.org commit -q --allow-empty -m final
  local final; final="$(git -C "$DEV" rev-parse HEAD)"
  # No identity at all for the person re-cutting: the commits take the final commit's author.
  GIT_CONFIG_GLOBAL=/dev/null "$RECUT" "$H" "$final" >/dev/null || fail "re-cut needs a git identity"
  grep -qx 'From: Someone <someone@example.org>' "$H/patches/0001-Feature-one.patch" || fail "author is not the final commit's"
  # An explicit final ref uses patches/BASE, not the dev worktree's base.
  echo "$C2" > "$XDG_CACHE_HOME/app/dev.base"
  "$RECUT" "$H" "$final" >/dev/null || fail "explicit final should use patches/BASE ($C1)"
  if "$RECUT" "$H" 2> "$T/err"; then fail "without a final ref the base is dev.base ($C2), not an ancestor"; fi
  grep -qF "is not based on" "$T/err" || fail "no base error: $(cat "$T/err")"
}

# lib/upstream.sh: dpkg-query is a stub on PATH that reports version 1.0~$INSTALLED.
stub_dpkg() {
  mkdir -p "$T/bin"
  printf '#!/bin/sh\necho "1.0~$INSTALLED"\n' > "$T/bin/dpkg-query"; chmod +x "$T/bin/dpkg-query"
  export PATH="$T/bin:$PATH"
}
notice() { ( source "$(dirname "$PS")/upstream.sh"; upstream_notice app "$H" ); }

t_apply_defaults_to_base_not_installed() {
  make_series; drop_dev; stub_dpkg
  INSTALLED="$C2" ps apply || fail "apply without a commit failed"
  assert_patched "$SRC" "$C1"
}

t_apply_explicit_commit_wins() {
  make_series; drop_dev; stub_dpkg
  INSTALLED="$C1" ps apply "$C2" || fail "apply C2 failed"
  assert_patched "$SRC" "$C2"
}

t_notice_installed_newer() {
  make_series; drop_dev; stub_dpkg
  [[ "$( source "$(dirname "$PS")/upstream.sh"; upstream_commit "$H" )" == "$C1" ]] || fail "upstream_commit is not BASE"
  ps apply "$C1"
  INSTALLED="$C2" notice > "$T/out" 2>&1 || fail "notice failed: $(cat "$T/out")"
  grep -qxF "app: Pop!_OS has a newer no-such-package ($C2) than the tested base ($C1); building the tested base. The patches will move to the new version in a later release." "$T/out" \
    || fail "no notice: $(cat "$T/out")"
}

t_notice_quiet_at_base() {
  make_series; drop_dev; stub_dpkg
  ps apply "$C1"
  INSTALLED="${C1:0:7}" notice > "$T/out" 2>&1 || fail "notice failed: $(cat "$T/out")"
  [[ ! -s "$T/out" ]] || fail "expected no output: $(cat "$T/out")"
}

t_notice_unknown_commit_differs() {
  make_series; drop_dev; stub_dpkg
  ps apply "$C1"
  INSTALLED=1234567 notice > "$T/out" 2>&1 || fail "notice failed: $(cat "$T/out")"
  grep -qF "app: Pop!_OS has no-such-package 1234567, which differs from the tested base ($C1); building the tested base." "$T/out" \
    || fail "no notice: $(cat "$T/out")"
}

t_notice_refuses_older_install() {
  make_series
  ps rebase "$C2" >/dev/null
  ps export >/dev/null
  drop_dev; stub_dpkg
  ps apply "$C2"
  if INSTALLED="$C1" notice 2> "$T/err"; then fail "older install accepted"; fi
  grep -qF "older than the COSMIC release these patches need ($C2)" "$T/err" || fail "no update hint: $(cat "$T/err")"
}

# taskbar/check.sh --print: runs from a copy of the repo layout in $T/repo whose patches/BASE
# files all hold C4; dpkg-query is a stub on PATH that reports $INSTALLED, the cache clone is made
# from the local upstream beforehand (so check.sh never clones from GitHub), and C4 on upstream
# master changes the applet folder.
setup_check_sh() {
  local w="$T/work"
  git -C "$w" checkout -q main
  mkdir -p "$w/cosmic-applet-minimize"; echo x > "$w/cosmic-applet-minimize/x"
  commit_all "$w" "applet: upstream change"; C4="$(git -C "$w" rev-parse HEAD)"
  git -C "$w" push -q origin main:master 2>/dev/null   # cosmic-applets uses master
  git clone -q "$T/up.git" "$XDG_CACHE_HOME/minimize-ws/cosmic-applets"
  mkdir -p "$T/bin" "$T/state/minimize-ws"
  printf '#!/bin/sh\necho "1.0~$INSTALLED"\n' > "$T/bin/dpkg-query"; chmod +x "$T/bin/dpkg-query"
  printf '#!/bin/sh\necho "$*" >> "%s/journal-args"\ncat "%s/journal" 2>/dev/null\n' "$T" "$T" > "$T/bin/journalctl"
  printf '#!/bin/sh\necho "$*" >> "%s/notified"\n' "$T" > "$T/bin/gdbus"
  chmod +x "$T/bin/journalctl" "$T/bin/gdbus"
  export PATH="$T/bin:$PATH" XDG_STATE_HOME="$T/state"
  local d
  for d in taskbar terminal-tabs files-tabs text-editor tray-colors panel; do
    mkdir -p "$T/repo/$d/patches"; echo "$C4" > "$T/repo/$d/patches/BASE"
  done
  cp "$(dirname "$PS")/../taskbar/check.sh" "$T/repo/taskbar/"
  CHECK="$T/repo/taskbar/check.sh"
}

t_check_sh_update_and_upstream_change() {
  setup_check_sh
  echo "$C1" > "$T/state/minimize-ws/built-commit"
  INSTALLED="$C2" "$CHECK" --print > "$T/out"
  grep -qF "The taskbar patches moved to a new cosmic-applets base ($C1 -> $C4)" "$T/out" || fail "no rebuild notice: $(cat "$T/out")"
  grep -qF "1 commit(s) since $C1" "$T/out" || fail "no upstream notice: $(cat "$T/out")"
  [[ ! -e "$T/state/minimize-ws/seen-upstream" ]] || fail "--print wrote seen-upstream"
}

t_check_sh_quiet_when_current() {
  setup_check_sh
  echo "$C4" > "$T/state/minimize-ws/built-commit"
  INSTALLED="$C4" "$CHECK" --print > "$T/out"
  [[ ! -s "$T/out" ]] || fail "expected no output: $(cat "$T/out")"
}

t_check_sh_quiet_when_pop_is_newer() {
  setup_check_sh
  echo "$C4" > "$T/state/minimize-ws/built-commit"
  mkdir -p "$T/state/edit-md"; echo "$C4" > "$T/state/edit-md/built-commit"
  INSTALLED=1234567 "$CHECK" --print > "$T/out"
  [[ ! -s "$T/out" ]] || fail "expected no output: a newer package needs no rebuild: $(cat "$T/out")"
}

t_check_sh_applet_errors() {
  setup_check_sh
  echo "$C4" > "$T/state/minimize-ws/built-commit"
  cat > "$T/journal" <<'J'
com.system76.CosmicAppList: thread 'main' (1) panicked at src/app.rs:10:5:
com.system76.CosmicAppletMinimize: Protocol error 1 on object ext_image_copy_capture_session_v1@8
com.system76.CosmicAppletMinimize: Protocol error 1 on object ext_image_copy_capture_session_v1@9
com.system76.CosmicPanelAppButton: thread 'main' (2) panicked at lib.rs:94:39:
cosmic-panel: unrelated line
J
  INSTALLED="$C4" "$CHECK" --print > "$T/out"
  grep -qF "1 panic(s), 2 protocol error line(s)" "$T/out" || fail "wrong counts: $(cat "$T/out")"
  grep -qF "CosmicAppList: thread 'main' (1) panicked" "$T/out" || fail "no first line: $(cat "$T/out")"
  [[ ! -e "$T/state/minimize-ws/errors-since" ]] || fail "--print wrote errors-since"
  INSTALLED="$C4" "$CHECK"
  grep -qF "1 panic(s)" "$T/notified" || fail "no notification sent"
  [[ -s "$T/state/minimize-ws/errors-since" ]] || fail "errors-since not written"
  since="$(cat "$T/state/minimize-ws/errors-since")"
  : > "$T/journal-args"
  INSTALLED="$C4" "$CHECK" --print > /dev/null
  grep -qF -- "--since @$since " "$T/journal-args" || fail "next check does not start at the last one: $(cat "$T/journal-args")"
}

t_check_sh_ignores_other_applets() {
  setup_check_sh
  echo "$C4" > "$T/state/minimize-ws/built-commit"
  echo "com.system76.CosmicPanelAppButton: thread 'main' (2) panicked at lib.rs:94:39:" > "$T/journal"
  INSTALLED="$C4" "$CHECK" --print > "$T/out"
  [[ ! -s "$T/out" ]] || fail "expected no output: $(cat "$T/out")"
}

t_check_sh_files_tabs_update() {
  setup_check_sh
  echo "$C4" > "$T/state/minimize-ws/built-commit"
  INSTALLED="$C4" "$CHECK" --print > "$T/out"
  [[ ! -s "$T/out" ]] || fail "expected no output before files-tabs is built: $(cat "$T/out")"
  mkdir -p "$T/state/files-tabs"; echo "$C1" > "$T/state/files-tabs/built-commit"
  INSTALLED="$C4" "$CHECK" --print > "$T/out"
  grep -qF "The files-tabs patches moved to a new base ($C1 -> $C4)" "$T/out" || fail "no files-tabs notice: $(cat "$T/out")"
  grep -qF "reopen file manager windows" "$T/out" || fail "no next step: $(cat "$T/out")"
  echo "$C4" > "$T/state/files-tabs/built-commit"
  INSTALLED="$C4" "$CHECK" --print > "$T/out"
  [[ ! -s "$T/out" ]] || fail "expected no output when files-tabs is current: $(cat "$T/out")"
}

t_check_sh_text_editor_update() {
  setup_check_sh
  echo "$C4" > "$T/state/minimize-ws/built-commit"
  mkdir -p "$T/state/edit-md"; echo "$C1" > "$T/state/edit-md/built-commit"
  INSTALLED="$C4" "$CHECK" --print > "$T/out"
  grep -qF "The text-editor patches moved to a new base ($C1 -> $C4)" "$T/out" || fail "no text-editor notice: $(cat "$T/out")"
  grep -qF "reopen the Text Editor" "$T/out" || fail "no next step: $(cat "$T/out")"
  echo "$C4" > "$T/state/edit-md/built-commit"
  INSTALLED="$C4" "$CHECK" --print > "$T/out"
  [[ ! -s "$T/out" ]] || fail "expected no output when text-editor is current: $(cat "$T/out")"
}

t_check_sh_offline_goes_on() {
  setup_check_sh
  echo "$C1" > "$T/state/minimize-ws/built-commit"
  mv "$T/up.git" "$T/up.gone"   # upstream unreachable
  INSTALLED="$C2" "$CHECK" --print > "$T/out" 2> "$T/err" || fail "check.sh failed offline: $(cat "$T/err")"
  grep -qF "The taskbar patches moved to a new cosmic-applets base ($C1 -> $C4)" "$T/out" || fail "no rebuild notice: $(cat "$T/out")"
  grep -qF "could not fetch cosmic-applets" "$T/err" || fail "fetch failure not logged: $(cat "$T/err")"
}

t_check_sh_quiet_without_taskbar() {
  setup_check_sh
  INSTALLED="$C4" "$CHECK" --print > "$T/out"
  [[ ! -s "$T/out" ]] || fail "expected no output when the taskbar is not built: $(cat "$T/out")"
  [[ ! -e "$T/state/minimize-ws/errors-since" ]] || fail "taskbar checks ran without the taskbar"
}

failed=0
for t in $(declare -F | awk '$3 ~ /^t_/ {print $3}'); do
  name="${t#t_}"
  ( set -e; setup "$name"; "$t" ) > "$ROOT/$name.log" 2>&1
  if [[ $? -eq 0 ]]; then echo "ok - $name"
  else echo "not ok - $name"; sed 's/^/#   /' "$ROOT/$name.log"; failed=1; fi
done
exit "$failed"
