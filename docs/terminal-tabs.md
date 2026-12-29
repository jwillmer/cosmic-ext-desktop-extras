# Terminal tab counts (technical)

Patch for COSMIC Terminal. Each terminal writes its window titles and tab counts to a file, so the
[taskbar](taskbar.md) can show "N tabs" for terminals. COSMIC Terminal does not expose its tabs
otherwise. User overview: [terminal-tabs/README.md](../terminal-tabs/README.md).

## How it works

- The patches in `terminal-tabs/patches/` add `src/tab_publisher.rs` to cosmic-term.
- Whenever the terminal sets a window title, it writes
  `$XDG_RUNTIME_DIR/cosmic-term-tabs/<pid>.json`:

  ```json
  {"windows":[{"title":"…","tabs":N}]}
  ```

- The file is rewritten atomically and only when a window's title or tab count changes. It is
  removed when the terminal exits.
- The taskbar matches the file's entries to windows by title.

### Copy on select

- `src/copy_on_select.rs` (patch 0003). On every left mouse release, cosmic-term already writes
  the selection to the primary selection (middle-click paste). With the switch on, it writes it to
  the clipboard as well.
- Switch: the file `$XDG_CONFIG_HOME/term-tabs/copy-on-select` (`~/.config/...` when unset)
  exists. It is checked on each release (one `stat`), so no restart is needed.
- Why inside the terminal and not a global `wl-paste --primary --watch wl-copy`: a global watcher
  copies every selection in every app, so Ctrl+A in a browser field to clear it overwrites the
  clipboard you were about to paste.

### Drop files on a tab

- Patch 0004. The tab bar gets drag handlers: `on_dnd_enter` starts a 0.8 s timer
  (`TAB_HOVER_DURATION`) for that pane and tab; when it fires and the drag is still on the same tab,
  the pane gets focus and the tab opens. Leaving the tab bar (`on_dnd_leave`) cancels it.
- A drag of our own tabs (mime `x-cosmic-term/tab`, used to reorder them) never starts the timer.
- `on_dnd_drop` on a tab opens it and pastes the dropped paths there, the same way a drop on the
  terminal area does (`Message::Drop`, shell-quoted paths).

## Installed files

`terminal-tabs/build.sh` (run by `./install.sh terminal-tabs`) installs:

| Path | What |
|---|---|
| `~/.local/bin/cosmic-term-tabs` | The patched terminal |
| `~/.local/bin/cosmic-term` | Link to it. Super+T starts the terminal by name, and the session `PATH` has `~/.local/bin` first. |
| `~/.local/share/applications/com.system76.CosmicTerm.desktop` | Copy of the system entry pointing at the patched terminal (launcher, dock) |
| `~/.local/state/term-tabs/built-commit` | Upstream commit it was built from |
| `~/.cache/term-tabs/cosmic-term` | Upstream source clone |

## Commands

```text
./install.sh terminal-tabs               build the installed cosmic-term version + patches, install per user
./install.sh --uninstall terminal-tabs   back to the system terminal
terminal-tabs/build.sh [--uninstall]     the same steps without the installer
```

Needs the same Rust toolchain as the taskbar, see [taskbar](taskbar.md#commands).

## Configuration

| File | Effect |
|---|---|
| `~/.config/term-tabs/copy-on-select` | Exists: mouse selections also go to the clipboard. Content is ignored. |

## Limits

- Only terminals started after the install use it: close and reopen open terminal windows.
- Tabs of split panes are summed.
- Two windows with the same title get no count.
- Built from the `cosmic-term` commit the patches were tested on (`terminal-tabs/patches/BASE`),
  whatever version is installed: it is a self-contained binary. A newer `cosmic-term` from apt
  gets one notice during the build and needs no rebuild; `./install.sh --update` moves to a newer
  base when a release of this repo does. See [patch series](patch-series.md#what-the-user-builds).
