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

### Symbols on the grid

- `src/cell_fit.rs` (patch 0004). A character the terminal font lacks comes from another font. cosmic-text rounds
  its width to a multiple of the cell width in em instead of in pixels, a fraction of a pixel, so the rest of the
  row moved sideways: visible in every program that draws borders.
- Each non-ASCII character is laid out once on its own and gets the letter spacing it needs to fill its one or two
  cells. The result is cached by text, weight and cell count, and dropped when the font, its size or the cell
  width changes.
- Wide emoji are always taken from Noto Color Emoji. Before, the same emoji could be an outline from a text font or
  in colour, depending on its weight. Without that font the normal fallback applies.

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
- An emoji joined from several (skin tone, family, flag) is drawn as one but counted as several by the terminal, so
  the rest of its row still moves.
- Built from the `cosmic-term` commit the patches were tested on (`terminal-tabs/patches/BASE`),
  whatever version is installed: it is a self-contained binary. A newer `cosmic-term` from apt
  gets one notice during the build and needs no rebuild; `./install.sh --update` moves to a newer
  base when a release of this repo does. See [patch series](patch-series.md#what-the-user-builds).
