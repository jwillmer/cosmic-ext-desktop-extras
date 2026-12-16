# Panel fix (technical)

Patch for `cosmic-panel`. User overview: [panel/README.md](../panel/README.md).

## The bug

An applet's popup exists twice: the applet's own popup, and a popup the panel shows in its place.
The panel forwards the applet's corner radius (`cosmic_corner_radius_toplevel_v1`) and sets the
window geometry of its own popup. When an applet repositions its popup to a smaller size:

1. cosmic-comp configures the panel's popup, and the panel sets the smaller geometry.
2. The applet sends a smaller radius only after it was configured too, so the panel's popup still
   has the old radius.
3. The panel commits. A radius above half of the smaller side is the fatal error
   `radius_too_large`, and cosmic-comp ends the panel's connection.

The panel does not notice the dead connection and loops on it, so cosmic-session does not start a
new one. The log shows `corner radius too large`, then `Protocol error 1` without end. The patch
removes the cause; it does not add a restart.

## The fix

`panel/patches/` changes `PanelPopup`: it keeps the radius the applet asked for and the last window
geometry. Both `set_window_geometry()` and a new radius send `limit_corners(radius, geometry)`, in
the same commit as the size. The full radius returns as soon as it fits. The overflow popup, which
sets its own radius, uses the same limit.

## Installed files

| Path | What |
|---|---|
| `~/.local/bin/cosmic-panel` | The patched panel. cosmic-session starts `cosmic-panel` by name, and the session `PATH` has `~/.local/bin` first. |
| `~/.local/state/panel/built-commit` | Upstream commit it was built from |
| `~/.cache/panel/cosmic-panel` | Upstream source clone |

`panel/build.sh` never restarts the panel: cosmic-session doubles its wait after every panel exit.

## Tests

Unit tests in the patch cover the limit. `panel/e2e.sh` reproduces the crash: with
`/usr/bin/cosmic-panel` the `shrink` case fails, with the patched panel all cases pass
([testing](testing.md)).

## Limits

- The layer surfaces of panel and dock have their own radius code, which is not changed.
- The panel talks to the applets and to cosmic-comp of the installed COSMIC version. Move the patch
  to the new base soon after a COSMIC release: [patch series](patch-series.md).
