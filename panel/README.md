# Panel fix

Panel and dock stay when a popup with rounded corners gets smaller. In COSMIC's own panel this can
end the panel's connection to the desktop: panel and dock vanish, the hidden panel process keeps one
CPU core busy and fills the log, and nothing restarts it.

## What changes

- A popup's corners are never rounder than its current size allows, also while it shrinks.
- Everything else about the panel stays as it is. That includes the rounded corners of the panel and the dock
  themselves: if those cause the crash, for example on leaving fullscreen, this patch does not prevent it.

## Upstream

The crash is tracked for COSMIC itself in
[cosmic-panel #700](https://github.com/pop-os/cosmic-panel/issues/700).

**The patch was written with AI.** Pop!_OS does not accept AI-generated contributions, so there is no
pull request. Treat it as a working example of the fix and a way to reproduce the crash
(`panel/e2e.sh`), not as code to merge.

## Install

```sh
./install.sh panel
```

Built from System76's source at the version the patch was tested on: needs Rust and a few build
packages (the installer offers to install them). **Log out and in afterwards:** the running panel is
not restarted.

## Uninstall

```sh
./install.sh --uninstall panel
```

COSMIC's own panel starts at the next login.

## Settings

None.

## Known limits

- It covers popups. The same error on the panel or dock itself, for example after a change of
  Settings > Desktop > Appearance > Style, is not fixed.
- The patched panel replaces the whole panel program. After a COSMIC update it stays on its tested
  version until `./install.sh --update` brings a newer one.

Technical details: [docs/panel.md](../docs/panel.md).
