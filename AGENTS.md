# AGENTS.md

Guidance for AI coding agents (Claude Code, Codex and others) that help a user install, fix or
change this repository.

## This repository is public: keep private data out

Everything you write here (code, comments, tests, docs, images, commit messages, patch files,
issue and pull request text) is published. You usually work on a user's real desktop, so their
private data is right in front of you. None of it belongs in this repo.

- **Never copy anything from the user's machine into the repo**: user, host or machine names,
  home paths (`/home/<name>`), email addresses, employer or customer names, internal hostnames,
  IP addresses, SSH or VPN targets, workspace names, window titles, app lists, browser tabs, file
  names, log lines, or screenshots of their desktop.
- **Use made-up, generic values** in tests, examples and docs: `~/projects/demo`,
  `org.example.App`, "Workspace 2", "Release notes – Browser", `user@example.com`. Write paths as
  `~` or `$HOME`, never as an absolute home path.
- **Images are mockups** (`docs/media/src/gen.py`), except the Text Editor screenshots in `docs/media/screenshots/`. A real
  screenshot shows a clean test session with neutral content, and the user reviews it before it
  is committed.
- **No secrets**: no tokens, keys, passwords or private URLs, also not in examples or test fixtures.
- **Logs and journal output** pasted into docs, commits or issues are cut to the relevant lines
  and stripped of names, paths and titles.
- **Keep the code generic.** No settings, special cases or defaults that only fit one user's
  setup; make it a documented setting instead (e.g. `~/.config/minimize-ws/ignore`).
- **Check before every commit** and fix any hit that is not deliberate:

  ```sh
  git diff --cached | grep -nE "/home/[a-z]|@[a-z0-9-]+\.[a-z]{2,}|[0-9]{1,3}(\.[0-9]{1,3}){3}"
  ```

  Add the user's own name, username, hostname and employer to that pattern when you know them.
  The grep is a safety net, not the rule: read the diff.

## What this repo is

Add-ons for the COSMIC desktop on Pop!_OS 24.04, installed per user:

| Tool name | Folder | Kind | What it does |
|---|---|---|---|
| `taskbar` | `taskbar/` | Rust, patches on `pop-os/cosmic-applets` | Windows-style taskbar (patched "Minimized Windows" applet) and a patched App List |
| `terminal-tabs` | `terminal-tabs/` | Rust, patches on `pop-os/cosmic-term` | Terminal writes tab counts for the taskbar; optional copy on select; symbols stay on the character grid |
| `files-tabs` | `files-tabs/` | Rust, patches on `pop-os/cosmic-files` | Files writes tab and item counts for the taskbar; transfer queue, 7z archives, photo folders |
| `tray-colors` | `tray-colors/` | Rust, patch on `pop-os/cosmic-applets` | Tray icons keep their colours |
| `panel` | `panel/` | Rust, patch on `pop-os/cosmic-panel` | Panel and dock survive a popup with rounded corners that gets smaller |
| `text-editor` | `text-editor/` | Rust, patches on `pop-os/cosmic-edit` (and one on `pop-os/cosmic-files`) | Text Editor: Markdown views, one window, session restore with drafts, change history |
| `ws-keeper` | `ws-keeper/` | Python 3, two systemd user services | Moves windows back to their workspaces after login or a compositor crash |
| `show-desktop` | `show-desktop/` | Python 3, a COSMIC custom shortcut | Super+D minimizes/restores the current workspace |

`lib/` holds shared code: `patchset.sh` and `recut.sh` (patch series tooling), `panel-reload.sh` (reloads single
panel applets), `wsk.py` (minimal Wayland client used by ws-keeper and show-desktop).

Internal names are older than the folder names and must stay as they are: binaries
`cosmic-applet-minimize-ws`, `cosmic-app-list-ws`, `cosmic-term-tabs`, `cosmic-files-tabs`,
`cosmic-applet-status-area-color`, `cosmic-panel`, `cosmic-edit-md`; taskbar settings in `~/.config/minimize-ws/`; state in
`~/.local/state/{minimize-ws,term-tabs,files-tabs,tray-color,panel,edit-md,ws-keeper,show-desktop}`; caches in
`~/.cache/{minimize-ws,term-tabs,files-tabs,tray-color,panel,edit-md}`; units `minimize-ws-check.{service,timer}`,
`ws-keeper-watch.service`, `ws-keeper-restore.service`.

User docs: [README.md](README.md) and the `README.md` in each tool folder. Technical docs:
[docs/](docs/README.md).

## Installing for a user

### 1. Preflight

Run these and read the output before installing:

```sh
cat /etc/os-release | grep -E '^(NAME|VERSION_ID)='        # expect Pop!_OS 24.04
echo "$XDG_CURRENT_DESKTOP $XDG_SESSION_TYPE"              # expect COSMIC wayland
dpkg-query -W cosmic-applets cosmic-term cosmic-files cosmic-panel cosmic-edit   # the installed COSMIC versions
python3 --version                                           # ws-keeper, show-desktop
command -v cargo || ls ~/.cargo/bin/cargo                   # Rust, only for the patched tools
id -u                                                       # must not be 0
```

Only Pop!_OS 24.04 with COSMIC is tested. On anything else, tell the user it is untested before
going on. The patched tools need COSMIC installed from apt: the build always uses the upstream
commit the patches were tested on (`patches/BASE`) and compares it with the package version (a newer
one gets a notice, an older one stops the build).

### 2. Ask which tools

Ask the user which tools they want; do not install everything by default. Name them with the
tool names above. `terminal-tabs` and `files-tabs` are only useful together with `taskbar` (except the
transfer queue, 7z archives, photo folders and folder icons of `files-tabs`).

### 3. Install

From a clone of the repo (preferred, so you can read the scripts first):

```sh
./install.sh --dry-run taskbar ws-keeper     # show what would happen
./install.sh taskbar ws-keeper               # install the named tools
```

Without a clone, the one-liner clones to `~/.local/share/cosmic-desktop-extras` and installs from
there (that folder must stay; the tools link into it):

```sh
curl -fsSL https://raw.githubusercontent.com/jwillmer/cosmic-ext-desktop-extras/main/install.sh | bash -s -- taskbar ws-keeper
```

Run the installer in a terminal the user can see: it may ask to install build packages with
`sudo apt install` (for the patched tools) and Rust with rustup. That `sudo` step is the only one
that needs root, and only with the user's approval. The build prerequisites, if you install them
by hand:

```sh
sudo apt install libxkbcommon-dev libfontconfig-dev libfreetype-dev libwayland-dev pkg-config
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh -s -- -y --profile minimal --no-modify-path
```

**Build time:** the first `taskbar` build takes several minutes (it clones `cosmic-applets` and
compiles two applets in release mode). `terminal-tabs`, `files-tabs`, `tray-colors` and
`text-editor` take a few minutes each. Use a long timeout or run it in the background; do not abort a build that is still
compiling.

### 4. Verify

```sh
./install.sh --list                                   # each chosen tool shows as installed
```

- **taskbar:** the panel shows one item per window instead of COSMIC's Minimized Windows icons.
  Check `ls -l ~/.local/bin/cosmic-applet-minimize-ws ~/.local/bin/cosmic-app-list-ws` and
  `systemctl --user status minimize-ws-check.timer`. Ask the user to look at the panel; you cannot
  see it.
- **terminal-tabs / files-tabs:** `command -v cosmic-term cosmic-files` points into `~/.local/bin`.
  The user must close and reopen open terminal and file manager windows; then the taskbar shows
  "N tabs".
- **tray-colors:** `ls -l ~/.local/bin/cosmic-applet-status-area-color`; coloured tray icons keep
  their colours.
- **panel:** after the user logged out and in, `readlink /proc/$(pgrep -x cosmic-panel)/exe` points at
  `~/.local/bin/cosmic-panel`. The build does not restart the running panel.
- **text-editor:** `grep ^Exec= ~/.local/share/applications/com.system76.CosmicEdit.desktop`
  points at `~/.local/bin/cosmic-edit-md`. The user closes and reopens the Text Editor and opens a
  `.md` file; it shows rendered.
- **ws-keeper:** `systemctl --user status ws-keeper-watch` is active (running), and
  `ws-keeper list` prints the windows with their workspaces.
- **show-desktop:** `command -v show-desktop`; the user presses Super+D.

## Troubleshooting

- **Moving the patches to a new COSMIC version** (maintainers; users keep building `patches/BASE`): check with
  `lib/patchset.sh <folder> check` (all at once: `lib/patchset.sh all check`). If it does not apply, follow
  [docs/patch-series.md](docs/patch-series.md) ("After an apt update"): `dev` at the old base,
  `rebase` onto the new commit, fix the conflicts, run the tests, `export`. Tell the user what
  conflicted before changing patch content.
- **Build fails on missing headers or `cargo` not found:** install the prerequisites above; rustup
  installs to `~/.cargo/bin`, which may not be on `PATH` in the current shell.
- **Taskbar not in the panel:** the taskbar replaces the "Minimized Windows" applet. Stock COSMIC has it in the
  dock (`plugins_center` of `com.system76.CosmicPanel.Dock`), not in the panel. The user adds it
  to the panel with `cosmic-settings panel-applet` (COSMIC Settings → Desktop → Panel → Applets). Do not edit the panel config files for them.
- **Taskbar disappeared or crashed:** the panel does not restart an applet that exits. Read
  `journalctl --user --since "1 hour ago" | grep -E 'cosmic-applet-minimize-ws|cosmic-app-list-ws'`
  (panics and Wayland protocol errors). The daily check reports them too:
  `taskbar/check.sh --print`. Re-running `./install.sh taskbar` rebuilds and reloads the applets.
- **Taskbar still old after an update:** `./install.sh --update`.
- **ws-keeper did not move windows:** `journalctl --user -u ws-keeper-restore -u ws-keeper-watch`,
  then `ws-keeper restore --dry-run` to see what it would match. Unpinned workspaces get renumbered;
  suggest pinning (Super+W, right-click, Pin).
- **Super+D does nothing:** check that the custom shortcut exists in COSMIC Settings and that
  `show-desktop` runs from a terminal.

## Safety rules for agents

- **Never run the installer, builds or tools as root.** Everything is per user. The only root step
  is the `apt install` of build packages, and only after the user approved it.
- **Never restart `cosmic-panel` by killing it**, and never kill `cosmic-comp` or the session. The
  build scripts reload only the applets they replace (`lib/panel-reload.sh`); the rest of the panel
  keeps running.
- **Do not edit system files** (`/usr`, `/etc`, system desktop entries). Overrides go in
  `~/.local/share/applications` and `~/.local/bin` only, which is what the build scripts do.
- **Do not delete the user's settings** in `~/.config/minimize-ws/` or the ws-keeper snapshots;
  uninstall keeps them on purpose.
- Ask before `./install.sh --uninstall` or `--update` on a working setup, and say what it changes.
- Do not open issues or pull requests on `pop-os/*` from here: Pop!_OS does not accept
  LLM-generated contributions.

## Repo layout

```text
install.sh            installer (menu, named tools, --list, --uninstall, --update, --dry-run)
test.sh               all tests (--fast skips the Rust builds)
taskbar/              patches/, patchset.conf, build.sh, check.sh (daily update check), systemd/
terminal-tabs/        patches/, patchset.conf, build.sh
files-tabs/           patches/, patchset.conf, build.sh, e2e.sh (end-to-end test on an invisible desktop)
tray-colors/          patches/, patchset.conf, build.sh
panel/                patches/, patchset.conf, build.sh, e2e.sh (end-to-end test on an invisible desktop)
text-editor/          patches/, patches-cosmic-files/, patchset.conf, patch-groups, build.sh (--test)
ws-keeper/            ws-keeper.py, tests, systemd/
show-desktop/         show-desktop.py, tests
lib/                  patchset.sh, recut.sh, panel-reload.sh, wsk.py and their tests
docs/                 technical docs; docs/media/ images
```

## Tests

```sh
./test.sh          # everything; builds the patched tools and runs their Rust tests
./test.sh --fast   # Python and shell tests only
```

After a change to `files-tabs`, also run `files-tabs/e2e.sh`: real windows on an invisible desktop.
After a change to `panel`, run `panel/e2e.sh`.

Details and coverage: [docs/testing.md](docs/testing.md). Visual behaviour (panel, previews,
menus, moving windows) is tested by hand; say so when you report.

## Lessons that shaped the code (don't relearn them)

- **cosmic-panel does not restart an applet that exits**, cleanly or killed by a signal. Taking it
  out of the panel config and putting it back restarts it (`lib/panel-reload.sh`). So an applet
  must never exit on an error it could recover from.
- **Never restart the panel to load a new build.** cosmic-session counts every panel exit and
  doubles the wait before the next start, and the count does not reset for the session (one
  restart waited over 15 minutes). Use `reload_panel_applets`. If the panel is gone anyway, start a
  temporary `/usr/bin/cosmic-panel` with the session environment (copied from
  `/proc/<cosmic-launcher pid>/environ`, under `setsid`), and stop it and its applets by pid once
  the session's own panel is back.
- **Screen capture (ext-image-copy-capture):** never create the next frame inside the previous
  frame's ready/failed handler; cosmic-client-toolkit destroys that frame after the handler
  returns, and the compositor kills the connection with `duplicate_frame`. Schedule it on the
  event loop.
- **COSMIC minimizes a window moved to a background workspace.** Undo it with `unset_minimized`
  when the window was open before the move.
- **cosmic-comp sends toplevel state after sync replies.** Wait until every window has reported
  instead of sleeping a fixed time (`wsk.State(fast=True)`).
- **cosmic-comp does not advertise every request it handles.** It binds
  `zcosmic_toplevel_manager_v1` at v4 and handles `move_to_ext_workspace`, but lists only the old
  `move_to_workspace` capability; gating on the advertised list hid the move menu. Before gating
  on a protocol capability, capture what the compositor really sends
  (`WAYLAND_DEBUG=1 timeout 3 <applet>`) and use that list as a unit-test fixture.
- **Super+T starts `cosmic-term` by name**, not through its desktop entry. The session `PATH` has
  `~/.local/bin` first, which is why terminal-tabs installs a `cosmic-term` link there.
- **Unit tests are not enough for anything the user sees.** The move menu passed its unit tests
  and never worked. Every visible change gets one live check on a real COSMIC desktop before it is
  called done.
- **Process matching:** `pgrep -f <name>` inside a shell loop matches the loop's own command line,
  and a fixed-name `pkill -f` once hit an unrelated process. Match exact names (`-x`) or pids, and
  never sweep over terminals or close or move the user's real windows in tests (do not run
  `show-desktop` itself in a test).
- **Prove new tests can fail:** break the logic once on purpose (a temporary commit, never
  `git stash`) and see them go red.
- **Your own look at the screen:** `cosmic-screenshot --interactive=false --modal=false
  --notify=false --save-dir <tmp>`; delete the screenshot afterwards, it shows whatever is open.

## Contributing

- **Patched System76 code:** never edit `*/patches/*.patch` by hand. Use the patch series workflow:

  ```sh
  lib/patchset.sh taskbar dev            # worktree ~/.cache/minimize-ws/dev with the series as commits
  # edit in the dev worktree, cargo test, git commit (one commit per feature)
  lib/patchset.sh taskbar export         # writes taskbar/patches/*.patch and patches/BASE
  ./test.sh
  ```

  One commit per feature, with its tests in the same series. Put new logic in new files and keep
  hooks in upstream files small, so the series keeps applying to new COSMIC versions. Never commit
  `Cargo.lock` in a patch. Rules: [docs/patch-series.md](docs/patch-series.md).
  The Text Editor series is cut by feature (new files per feature, all upstream changes in the
  last patch): commit on top in its dev worktree, then `lib/recut.sh text-editor` instead of
  `export` ([Layout of the Text Editor series](docs/patch-series.md#layout-of-the-text-editor-series)).
- **Python tools:** standard library only, run with `python3 -I`. Keep logic testable without
  Wayland (see `decide()` in `show-desktop.py`) and add unit tests next to the code.
- Update the tool's `README.md` (user view) and its `docs/` page (technical view) with any
  behaviour change. Do not claim features the code does not have.
- Match the style of the surrounding code and docs.
