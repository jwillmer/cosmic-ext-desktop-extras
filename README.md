# Desktop Extras for COSMIC™

Website: [jwillmer.github.io/cosmic-ext-desktop-extras](https://jwillmer.github.io/cosmic-ext-desktop-extras/) ·
Blog posts: [why and how it was built](https://jwillmer.de/blog/projects/cosmic-desktop-extras.html) ·
[the Text Editor](https://jwillmer.de/blog/projects/cosmic-text-editor.html) ·
[writing Markdown in the Text Editor](https://jwillmer.de/blog/projects/cosmic-text-editor-writing-markdown.html) ·
[Find like Notepad++ and folder icons](https://jwillmer.de/blog/projects/cosmic-text-editor-find-and-folder-icons.html) ·
[a transfer queue for Files](https://jwillmer.de/blog/projects/cosmic-files-transfer-queue.html) ·
[zip files like folders, and photo folders](https://jwillmer.de/blog/projects/cosmic-files-zip-photo-folders.html)

A Windows-style taskbar and a Markdown notes editor for the COSMIC™ desktop on Pop!_OS, plus a
few small helpers.

_An unofficial, personal project for the COSMIC™ desktop. It is not affiliated with or endorsed by
System76. COSMIC is a trademark of System76; see its [trademark policy](https://github.com/pop-os/cosmic-epoch/blob/master/TRADEMARK.md)._

Formerly `cosmic-desktop-extras`; old links redirect.

- **Taskbar:** see every window on your workspace at a glance with live previews, and move windows
  between workspaces from a right-click.
- **Text Editor:** write Markdown like in Obsidian or Typora and see it rendered live, in plain
  files and inside COSMIC's own editor. Every tab comes back after a restart, unsaved drafts
  included.
- **Files:** copies and moves wait in a queue, continue after a restart and are faster with many small
  files. Folders of pictures open as a large grid with a preview, zip and tar files open like folders, and 7z archives work too.
- **Helpers:** windows stay on their workspaces across logins, Super+D shows the desktop, and tray
  icons keep their colours.

![The COSMIC panel with the taskbar](docs/media/hero.svg)

[![The Text Editor as a Markdown notes app: a folder of notes, the outline, Markdown source with the "/" menu, and the live preview with a tip, ticked tasks, an aligned table and a Mermaid diagram](docs/media/text-editor-hero.svg)](#text-editor)

Pick the tools you want; each one installs on its own and uninstalls back to stock COSMIC.

## What you get

### Taskbar

One button per window on the current workspace, with icon, title and a second line that tells you
something: "3 tabs", the song that is playing, "4 unread". Live preview on hover, middle-click to
close, right-click to move a window to another workspace, to pin its app there (a small pin
marks pinned apps) or to pin the app to the app tray. The dock stops showing the same apps
twice.

[![Taskbar close-up](docs/media/taskbar.svg)](taskbar/README.md)

**Live preview on hover.** Rest the pointer on a window and a live picture of it appears, so you
find the right one without switching to it. Minimized windows show their last picture.

[![Live preview of a window when hovering its taskbar item](docs/media/taskbar-preview.svg)](taskbar/README.md)

**Drag a file into a covered window.** Hold the dragged file on that window's taskbar item for a moment: the
window comes to the front, also when it is minimized, and you drop the file into it.

**Move a window to another workspace.** Right-click it in the taskbar, pick "Move to workspace" and
choose the target by name or number. No dragging through the workspace overview.

[![Right-click menu with Move to workspace](docs/media/taskbar-menu.svg)](taskbar/README.md)

**Pin an app to a workspace.** Right-click it and pick "Always open on “Work”": its windows open
there, and starting it from anywhere takes you along. A small pin marks pinned apps. Needs
[Workspace Keeper](ws-keeper/README.md).

[![Always open on “Work” in the right-click menu, and a pinned app](docs/media/taskbar-pin.svg)](taskbar/README.md)

Install: `./install.sh taskbar` · [More about the taskbar](taskbar/README.md)

### Files

COSMIC's own file manager, with a transfer queue, 7z archives and faster copies.

**Transfer queue.** Copies and moves run one after the other instead of all at once. See the speed and the time
left, and pause, reorder or retry each one. A failed copy names the file and the reason.

[![The list of transfers in COSMIC Files: a running copy with progress, speed and time left, a waiting move of 20,000 files, and a failed copy with its reason](docs/media/files-transfers.svg)](files-tabs/README.md#transfer-queue)

**Continue after a restart.** If the PC or Files stops in the middle of a copy or move, the next window asks
whether to continue. Files that are complete are not copied again. If you like, every copy is compared with its
original.

**Fast with many small files.** 1,000 files of 8 KB to a network share take about 4 seconds instead of 29.

**Photo folders.** Switch a folder of pictures to a large grid by right click, and it stays that way: every folder
remembers its view. Look through the pictures in a large preview, mark the best ones with one key, and copy or
move them together.

**Zip and tar like folders.** Double-click a zip or tar to look inside without extracting, open single files, or copy them out.

[![COSMIC Files inside a zip file in list view: the path bar shows the zip like a folder, the list shows a folder and photos with thumbnails, and the right-click menu offers Extract all and Open in archive manager, with Paste turned off](docs/media/files-archive.svg)](files-tabs/README.md#archives)

**7z, RAR and ISO.** Create 7z archives with a password, test them for errors, and open 7z, RAR and ISO files.
Needs the `7zip` package.

[![Two dialogs of COSMIC Files: one asks whether to continue interrupted transfers, the other creates a 7z archive with a password, compression level and split size](docs/media/files-dialogs.svg)](files-tabs/README.md#archives)

**Folder icons.** A folder shows its own icon, set in a small `.directory` file inside it (as in KDE's Dolphin).
A code folder icon for your projects folder comes with it.

[![COSMIC Files on the home folder: the standard folders with their icons, and projects with the code folder icon](docs/media/files-folder-icon.svg)](files-tabs/README.md#folder-icons)

With the taskbar, each Files window also shows "2 tabs" or "14 items".

Install: `./install.sh files-tabs` · [More about Files](files-tabs/README.md)

### Terminal

With the taskbar, each COSMIC Terminal window shows how many tabs it has: "3 tabs".

**Copy on select.** Optional: text selected with the mouse in the patched Terminal goes straight to the
clipboard. Other apps are left alone, so Ctrl+A in a browser field never overwrites what you copied
([how to turn it on](terminal-tabs/README.md#settings)).

**Symbols in line.** Emoji, arrows and Asian text no longer push the rest of a row sideways, so borders in
terminal programs stay straight.

Install: `./install.sh terminal-tabs` · [More about the Terminal](terminal-tabs/README.md)

### Tray colors

Tray icons keep their colours: a red unread badge stays red instead of turning into a flat
monochrome icon.

[![Tray icons before and after](docs/media/tray-colors.svg)](tray-colors/README.md)

Install: `./install.sh tray-colors` · [More about tray colors](tray-colors/README.md)

### Panel fix

Panel and dock stay when a popup with rounded corners gets smaller. Without the fix they can
vanish until the panel is restarted.

Install: `./install.sh panel` · [More about the panel fix](panel/README.md)

### Text Editor

**A Markdown notes editor that keeps your files plain: write like in Obsidian or Typora, inside
COSMIC's own editor.**

- **Write Markdown fast.** Type `/` for a menu of blocks. Ctrl+B, Ctrl+K and Ctrl+Shift+1…6 make
  bold, links and headings; lists continue, tasks tick and tables align themselves as you type.
- **See it rendered live.** Preview, Source or Split, with tables, alerts, Mermaid diagrams,
  coloured code and an outline of the headings. Zoom with Ctrl+wheel and images grow with the text.
- **Never lose a tab.** Every tab from last time comes back, unsaved drafts included, and changed
  lines stay marked until you save. The window is up in under a second, also with two dozen tabs.
- **Fast, also with big files.** No built-in browser: the editor opens instantly, and large files
  and long notes stay quick.
- **The comforts of Notepad++.** One window with tabs, two views side by side, compare, column
  selection, folding, Go to line, a Find and Replace window with Find All and Find in Files, a
  language per tab, a status bar with the zoom level and JSON tools.

[![A Markdown note with a nested list, tasks, a link and an aligned table, next to the Markdown shortcuts](docs/media/text-editor-markdown.svg)](text-editor/README.md)

More in detail:

- **Your notes folder:** open a folder as a project, browse it in the sidebar and search or replace
  in it with Find in Files. Files open as tabs in the running editor.
- **Links that work:** web addresses in the text are underlined and open on double-click.
- **README-ready preview:** the HTML READMEs use (badges, centred logos, fold-out sections), and
  text in the preview can be selected and copied.
- **Safe from outside changes:** when another program changes a file you are editing, the editor
  asks before anything is lost, and "Compare with saved" shows old against new.
- **Tabs and views:** close all, others or to the right with one prompt; clones work as in
  Notepad++; the tab menu copies the file path or opens its folder.

**Coming from Obsidian or Typora?**

| | Works the same | Not there |
|---|---|---|
| Writing | The `/` menu, Markdown shortcuts, lists and tables that format themselves | Spell check, pasting images, typing in the rendered page (typing in Preview switches to Source) |
| Reading | Live Split preview, heading outline, Mermaid, alerts, coloured code | Export to PDF or HTML |
| Your notes | Plain `.md` files in a folder, opened as a project and searchable | Wiki-links (`[[…]]`), backlinks, graph view, plugins |

Install: `./install.sh text-editor` · [More about the Text Editor](text-editor/README.md)

### Workspace Keeper

Remembers which workspace each window is on and moves the windows back after you log in again or
after the desktop crashes and restarts. Pin an app to a workspace and its windows always open
there: start a pinned chat app from anywhere and you land on your work workspace with it.

[![Windows back on their workspaces](docs/media/ws-keeper.svg)](ws-keeper/README.md)

Install: `./install.sh ws-keeper` · [More about Workspace Keeper](ws-keeper/README.md)

### Show Desktop

Super+D minimizes the windows of the current workspace, like on Windows. Press it again and they
come back, with the window you were in on top.

[![Super+D before and after](docs/media/show-desktop.svg)](show-desktop/README.md)

Install: `./install.sh show-desktop` · [More about Show Desktop](show-desktop/README.md)

## Quick install

Open a terminal and run:

```sh
curl -fsSL https://raw.githubusercontent.com/jwillmer/cosmic-ext-desktop-extras/main/install.sh | bash
```

A menu lets you pick the tools; Taskbar, Workspace Keeper and Show Desktop are preselected. To skip the menu, name the
tools:

```sh
curl -fsSL https://raw.githubusercontent.com/jwillmer/cosmic-ext-desktop-extras/main/install.sh | bash -s -- taskbar ws-keeper
```

The one-liner clones the repo to `~/.local/share/cosmic-desktop-extras`. The tools link into that
folder, so leave it in place.

Prefer to look before you run? Clone the repo and use the installer from there:

```sh
git clone https://github.com/jwillmer/cosmic-ext-desktop-extras.git
cd cosmic-ext-desktop-extras
./install.sh --dry-run all     # show what would happen
./install.sh                   # menu
```

All installer commands:

```text
./install.sh                         interactive menu, recommended tools preselected
./install.sh taskbar ws-keeper ...   install the named tools
./install.sh all                     install everything
./install.sh --list                  tools and whether they are installed
./install.sh --uninstall <tool...>   back to stock COSMIC (your settings files are kept)
./install.sh --update                git pull, then re-install/rebuild the installed tools
./install.sh --dry-run <...>         show what would happen
```

Tool names: `taskbar`, `terminal-tabs`, `files-tabs`, `tray-colors`, `panel`, `text-editor`,
`ws-keeper`, `show-desktop`.

### What the build takes

The taskbar, the two tab-count add-ons, tray colors, the panel fix and the Text Editor are compiled from System76's source code,
at the System76 commit the patches were tested on. That needs Rust and a few `-dev` packages; the
installer offers to install them and asks for your password only for that step. The first taskbar
build takes several minutes.

Workspace Keeper and Show Desktop need only Python 3, which Pop!_OS already has.

## Requirements

- **Tested on Pop!_OS 24.04 with COSMIC 1.12.** With an older COSMIC the patched tools refuse to build: update
  the system first.
- Other distributions with COSMIC are untested. The patched tools compare the installed COSMIC
  version from the apt package (`cosmic-applets`, `cosmic-term`, `cosmic-files`, `cosmic-panel`, `cosmic-edit`)
  with the one they were tested on, so they need a Debian-style COSMIC install.
- Disk space for System76's source code and the Rust build of the patched tools, kept under
  `~/.cache` so updates build faster.

## Uninstall

```sh
./install.sh --uninstall taskbar ws-keeper     # or any other tool names
```

Each tool goes back to stock COSMIC. Your settings files (for example `~/.config/minimize-ws/`)
are kept, so a reinstall picks them up again.

## FAQ

**Is it safe? Does it change system files?**
No system files are replaced. Everything installs for your user only, in `~/.local` and
`~/.config`. A patched app is a user copy that COSMIC picks up instead of the system one (a desktop
entry with the same id, or a link in `~/.local/bin`). Uninstall removes those copies and COSMIC
uses its own apps again. The only step that needs `sudo` is installing the build packages, and the
installer asks first.

**What happens when COSMIC updates?**
Nothing breaks and nothing needs a rebuild. Each patched tool is always built from the System76
commit its patches were tested on (`patches/BASE`), not from whatever version Pop!_OS installed, so
`./install.sh --update` never applies the patches to code they were not tested on. When Pop!_OS
ships a newer version, the build says so and still builds the tested one; the patches move to the
new version in a later release of this repo. Run `./install.sh --update` to get that release; the
taskbar's daily check reminds you when the patches moved and your tools still run the old build.

**Why patches instead of a separate app?**
COSMIC's "Minimized Windows" applet and App List already do most of the work: window tracking,
icons, previews, the panel look. Patching them keeps everything that already works and matches
the rest of the panel, instead of rebuilding it. Each patch is small and kept as its own commit, so
it can be moved to a new COSMIC version quickly. Terminal and Files
have no way to tell other programs how many tabs they have, so those need a small patch too, and
the Text Editor features are patches on the editor itself.

**Can I use just one tool?**
Yes. Every tool installs and uninstalls on its own. The only dependency: the terminal and Files tab
counts are shown by the taskbar, so they are only useful with it.

**Something broke. How do I go back?**
`./install.sh --uninstall <tool>` puts COSMIC's own version back. See the tool's page for logs and
known limits.

## Documentation

| Page | For |
|---|---|
| [taskbar/README.md](taskbar/README.md) | Taskbar features and settings |
| [terminal-tabs/README.md](terminal-tabs/README.md) | Terminal tab counts, copy on select, symbols in line |
| [files-tabs/README.md](files-tabs/README.md) | Files tab counts, transfer queue, photo folders, 7z archives and folder icons |
| [tray-colors/README.md](tray-colors/README.md) | Tray colors |
| [panel/README.md](panel/README.md) | Panel fix |
| [text-editor/README.md](text-editor/README.md) | Text Editor |
| [ws-keeper/README.md](ws-keeper/README.md) | Workspace Keeper |
| [show-desktop/README.md](show-desktop/README.md) | Show Desktop |
| [docs/](docs/README.md) | Technical documentation: how each tool works, installed files, settings reference, patch maintenance, tests |
| [docs/launcher-entry.md](docs/launcher-entry.md) | For app developers: put your own text on the taskbar's second line |
| [AGENTS.md](AGENTS.md) | For AI coding agents installing or working on this repo |

Run the tests with `./test.sh` (`./test.sh --fast` skips the Rust builds). See
[docs/testing.md](docs/testing.md).

## Upstream requests

These issues in System76's projects track some of the features that this repo implements, in whole or
in part. They show where a feature may come to COSMIC itself; this repo is not part of that work.
Questions and problems with this repo belong in [its own issues](https://github.com/jwillmer/cosmic-ext-desktop-extras/issues).

| Feature in this repo | Tracked upstream in |
|---|---|
| One item per window, with its title | [cosmic-applets #297](https://github.com/pop-os/cosmic-applets/issues/297) |
| Live preview on hover | [cosmic-applets #1405](https://github.com/pop-os/cosmic-applets/issues/1405) |
| Shrinking items and the overflow popup | [cosmic-applets #1399](https://github.com/pop-os/cosmic-applets/issues/1399) |
| Move to workspace from the right-click menu | [cosmic-applets #1623](https://github.com/pop-os/cosmic-applets/issues/1623) |
| Second line with tabs, media, unread or progress | [cosmic-applets #1624](https://github.com/pop-os/cosmic-applets/issues/1624) |
| Tray icons keep their colours | [cosmic-applets #1625](https://github.com/pop-os/cosmic-applets/issues/1625) |
| Pin an app to a workspace | [cosmic-workspaces-epoch #186](https://github.com/pop-os/cosmic-workspaces-epoch/issues/186) |
| Windows back on their workspaces after login or a crash | [cosmic-epoch #3833](https://github.com/pop-os/cosmic-epoch/issues/3833) (my cosmic-comp #3060 was closed as its duplicate) |
| Markdown preview and writing helpers in the Text Editor | [cosmic-edit #247](https://github.com/pop-os/cosmic-edit/issues/247) |
| Large files open fast | [cosmic-edit #182](https://github.com/pop-os/cosmic-edit/issues/182) (causes: [cosmic-text #552](https://github.com/pop-os/cosmic-text/issues/552), [iced #3547](https://github.com/iced-rs/iced/issues/3547)) |
| Keep unsaved changes across restarts | [cosmic-edit #94](https://github.com/pop-os/cosmic-edit/issues/94) |
| Restore the last session | [cosmic-edit #134](https://github.com/pop-os/cosmic-edit/issues/134) |
| Compare with saved and with another file | [cosmic-edit #495](https://github.com/pop-os/cosmic-edit/issues/495) |
| Open files in the running window | [cosmic-edit #261](https://github.com/pop-os/cosmic-edit/issues/261) |
| Two views side by side | [cosmic-edit #136](https://github.com/pop-os/cosmic-edit/issues/136) |
| Format and minify JSON | [cosmic-edit #644](https://github.com/pop-os/cosmic-edit/issues/644) |
| Show and convert line endings | [cosmic-edit #542](https://github.com/pop-os/cosmic-edit/issues/542) |
| Ask before overwriting a file changed on disk | [cosmic-edit #660](https://github.com/pop-os/cosmic-edit/issues/660) |
| Column (block) selection | [cosmic-edit #661](https://github.com/pop-os/cosmic-edit/issues/661) |
| Speed and time left for copies and moves in Files | [cosmic-files #1283](https://github.com/pop-os/cosmic-files/issues/1283) |
| Say which file could not be copied, and why | [cosmic-files #998](https://github.com/pop-os/cosmic-files/issues/998) |
| A list of transfers that survives a restart | [cosmic-files #2189](https://github.com/pop-os/cosmic-files/issues/2189) (asks for more than this repo does) |
| 7z and RAR archives in Files | [cosmic-files #1009](https://github.com/pop-os/cosmic-files/issues/1009) |
| A folder's own icon in Files | [cosmic-files #591](https://github.com/pop-os/cosmic-files/issues/591), [cosmic-files #1427](https://github.com/pop-os/cosmic-files/issues/1427) (closed as a duplicate) |
| Panel and dock survive a popup that gets smaller | [cosmic-panel #700](https://github.com/pop-os/cosmic-panel/issues/700) (also covers crashes that this repo does not fix) |

Overview for the COSMIC community: [Show and tell discussion](https://github.com/pop-os/cosmic-epoch/discussions/4002).
All posts and comments with their dates: [docs/posts.md](docs/posts.md).

## Credits and license

Built on System76's [COSMIC](https://github.com/pop-os/cosmic-epoch) desktop. The taskbar and tray
colors patch [pop-os/cosmic-applets](https://github.com/pop-os/cosmic-applets), the tab-count
add-ons patch [pop-os/cosmic-term](https://github.com/pop-os/cosmic-term) and
[pop-os/cosmic-files](https://github.com/pop-os/cosmic-files), and the Text Editor patches
[pop-os/cosmic-edit](https://github.com/pop-os/cosmic-edit). All of them are GPL-3.0, and so is
this project: see [LICENSE](LICENSE).

This project is not affiliated with or endorsed by System76. COSMIC is a trademark of System76.
