---
title: Windows-style taskbar and Markdown notes editor for the COSMIC desktop
description: >-
  A Windows-style taskbar with live window previews and a Markdown notes editor with live preview
  and session restore for the COSMIC desktop on Pop!_OS 24.04, plus Workspace Keeper, Super+D Show
  Desktop and coloured tray icons. Free, open source, per user.
---

# A Windows-style taskbar and a Markdown notes editor for the COSMIC™ desktop

<p><em>An unofficial, personal project for the COSMIC™ desktop. It is not affiliated with or endorsed by
System76. COSMIC is a trademark of System76; see its <a href="https://github.com/pop-os/cosmic-epoch/blob/master/TRADEMARK.md">trademark policy</a>.</em></p>

<p class="lead">See every window on your workspace at a glance with live previews and move windows
between workspaces from a right-click. Write Markdown like in Obsidian or Typora and see it
rendered live, in plain files and inside COSMIC's own editor. Copy files in a queue that
continues after a restart, and look into zip files like folders. Plus windows that stay on their workspaces across logins and Super+D to show the desktop. For COSMIC on Pop!_OS 24.04
(Wayland).</p>

<div class="hero"><img src="media/hero.svg" width="1280" height="220" alt="The COSMIC panel with the taskbar, coloured tray icons and clock"></div>

<div class="hero"><a href="#text-editor"><img src="media/text-editor-hero.svg" width="1200" height="800" alt="The Text Editor as a Markdown notes app: a folder of notes, the outline, Markdown source with the / menu, and the live preview with a tip, ticked tasks, an aligned table and a Mermaid diagram"></a></div>

Pick the tools you want; each one installs on its own and uninstalls back to stock COSMIC.

<div class="buttons">
  <a class="primary" href="#install">Install</a>
  <a href="https://github.com/jwillmer/cosmic-ext-desktop-extras">GitHub repository</a>
  <a href="technical.html">Technical docs</a>
</div>

## Taskbar

One button per window on the current workspace, with icon, title and a second line that tells you
something: "3 tabs", the song that is playing, "4 unread". Middle-click to close, right-click to
pin an app to a workspace or to the app tray. The dock stops showing the same apps twice.

![Taskbar close-up](media/taskbar.svg)

**Live preview on hover.** Rest the pointer on a window and a live picture of it appears, so you
find the right one without switching to it. Minimized windows show their last picture.

![Live preview of a window when hovering its taskbar item](media/taskbar-preview.svg)

**Drag a file into a covered window.** Hold the dragged file on that window's taskbar item for a moment: the
window comes to the front, also when it is minimized, and you drop the file into it.

**Move a window to another workspace.** Right-click it in the taskbar, pick "Move to workspace" and
choose the target by name or number. No dragging through the workspace overview.

![Right-click menu with Move to workspace](media/taskbar-menu.svg)

**Pin an app to a workspace.** Right-click it and pick "Always open on “Work”": its windows open
there, and starting it from anywhere takes you along. A small pin marks pinned apps. Needs
Workspace Keeper.

![Always open on “Work” in the right-click menu, and a pinned app](media/taskbar-pin.svg)

[More about the taskbar](https://github.com/jwillmer/cosmic-ext-desktop-extras/blob/main/taskbar/README.md)

## Files

COSMIC's own file manager, with a transfer queue, 7z archives and faster copies.

**Transfer queue.** Copies and moves run one after the other instead of all at once. See the speed and the time
left, and pause, reorder or retry each one. A failed copy names the file and the reason.

![The list of transfers in COSMIC Files: a running copy with progress, speed and time left, a waiting move of 20,000 files, and a failed copy with its reason](media/files-transfers.svg)

**Continue after a restart.** If the PC or Files stops in the middle of a copy or move, the next window asks
whether to continue. Files that are complete are not copied again. If you like, every copy is compared with its
original.

**Fast with many small files.** 1,000 files of 8 KB to a network share take about 4 seconds instead of 29.

**Photo folders.** Switch a folder of pictures to a large grid by right click, and it stays that way: every folder
remembers its view. Look through the pictures in a large preview, mark the best ones with one key, and copy or
move them together.

**Zip and tar like folders.** Double-click a zip or tar to look inside without extracting, open single files, or copy them out.

![COSMIC Files inside a zip file in list view: the path bar shows the zip like a folder, the list shows a folder and photos with thumbnails, and the right-click menu offers Extract all and Open in archive manager, with Paste turned off](media/files-archive.svg)

**7z, RAR and ISO.** Create 7z archives with a password, test them for errors, and open 7z, RAR and ISO files.
Needs the `7zip` package.

![Two dialogs of COSMIC Files: one asks whether to continue interrupted transfers, the other creates a 7z archive with a password, compression level and split size](media/files-dialogs.svg)

**Folder icons.** A folder shows its own icon, set in a small `.directory` file inside it (as in KDE's Dolphin).
A code folder icon for your projects folder comes with it.

![COSMIC Files on the home folder: the standard folders with their icons, and projects with the code folder icon](media/files-folder-icon.svg)

With the taskbar, each Files window also shows "2 tabs" or "14 items".

[More about Files](https://github.com/jwillmer/cosmic-ext-desktop-extras/blob/main/files-tabs/README.md)

## Terminal

With the taskbar, each COSMIC Terminal window shows how many tabs it has: "3 tabs". Optional: text selected with
the mouse goes straight to the clipboard, without touching other apps.

Emoji, arrows and Asian text no longer push the rest of a row sideways, so borders in terminal programs stay
straight.

[More about the Terminal](https://github.com/jwillmer/cosmic-ext-desktop-extras/blob/main/terminal-tabs/README.md)

## Tray colors

Tray icons keep their colours: a red unread badge stays red instead of turning into a flat
monochrome icon.

![Tray icons before and after](media/tray-colors.svg)

[More about tray colors](https://github.com/jwillmer/cosmic-ext-desktop-extras/blob/main/tray-colors/README.md)

## Panel fix

Panel and dock stay when a popup with rounded corners gets smaller. Without the fix they can
vanish until the panel is restarted.

[More about the panel fix](https://github.com/jwillmer/cosmic-ext-desktop-extras/blob/main/panel/README.md)

## Text Editor

<p class="lead">A Markdown notes editor that keeps your files plain: write like in Obsidian or
Typora, inside COSMIC's own editor.</p>

- **Write Markdown fast.** Type `/` for a menu of blocks. Ctrl+B, Ctrl+K and Ctrl+Shift+1…6 make
  bold, links and headings; lists continue, tasks tick and tables align themselves as you type.
- **See it rendered live.** Preview, Source or Split (Ctrl+Alt+1 / 2 / 3), with tables, alerts,
  Mermaid diagrams, coloured code and an outline of the headings. Zoom with Ctrl+wheel and images
  grow with the text.
- **Never lose a tab.** Files open as tabs in one window, and every tab of your last session comes
  back, unsaved drafts included. The window is up in under a second, also with two dozen tabs.
- **Fast, also with big files.** No built-in browser: the editor opens instantly, and large files
  and long notes stay quick.
- **The comforts of Notepad++.** Two views side by side, compare, column selection, folding and
  JSON tools.

![The "/" menu in a Markdown file, with shortcuts as hints](media/text-editor-slash.svg)

![A Markdown note with a nested list, tasks, a link and an aligned table, next to the Markdown shortcuts](media/text-editor-markdown.svg)

**Coming from Obsidian or Typora?**

| | Works the same | Not there |
|---|---|---|
| Writing | The `/` menu, Markdown shortcuts, lists and tables that format themselves | Spell check, pasting images, typing in the rendered page (typing in Preview switches to Source) |
| Reading | Live Split preview, heading outline, Mermaid, alerts, coloured code, zoom that scales images too | Export to PDF or HTML |
| Your notes | Plain `.md` files in a folder, opened as a project and searchable | Wiki-links (`[[…]]`), backlinks, graph view, plugins |

**Never lose an edit.** Changed lines and words stay marked until you save. When another program
changes a file you are editing, a bar asks Reload, Keep mine or Compare instead of one version
silently winning.

**Tools for code and config files.** JSON format, minify and validate, visible whitespace and line
endings, column selection with Alt+drag, code folding, Close all tabs, and two views side by side
with synchronized scrolling, Notepad++-style clones and Compare.

![Two views side by side, each with its own tabs](media/text-editor-views.svg)

**Files and tabs.** Large files open fast. The Open dialog opens a path you type, or a copied one
with just Ctrl+V; the tab menu copies a file's path or opens its folder, and the sidebar can be
resized.

[More about the Text Editor](https://github.com/jwillmer/cosmic-ext-desktop-extras/blob/main/text-editor/README.md)

## Workspace Keeper

Remembers which workspace each window is on and moves the windows back after you log in again or
after the desktop crashes and restarts. Pin an app to a workspace and its windows always open
there: start a pinned chat app from anywhere and you land on your work workspace with it.

![Windows back on their workspaces](media/ws-keeper.svg)

[More about Workspace Keeper](https://github.com/jwillmer/cosmic-ext-desktop-extras/blob/main/ws-keeper/README.md)

## Show Desktop

Super+D minimizes the windows of the current workspace, like on Windows. Press it again and they
come back, with the window you were in on top.

![Super+D before and after](media/show-desktop.svg)

[More about Show Desktop](https://github.com/jwillmer/cosmic-ext-desktop-extras/blob/main/show-desktop/README.md)

## Install

Open a terminal and run:

```sh
curl -fsSL https://raw.githubusercontent.com/jwillmer/cosmic-ext-desktop-extras/main/install.sh | bash
```

A menu lets you pick the tools. Uninstall any tool with `./install.sh --uninstall <tool>`.
Everything installs for your user only; no system files are replaced. Tested on Pop!_OS 24.04
with COSMIC. Build steps, requirements and the FAQ:
[README on GitHub](https://github.com/jwillmer/cosmic-ext-desktop-extras#quick-install).

## Learn more

- [Source code and issues on GitHub](https://github.com/jwillmer/cosmic-ext-desktop-extras)
- [Blog post: why and how it was built](https://jwillmer.de/blog/projects/cosmic-desktop-extras.html)
- [Blog post: a Notepad++-style Text Editor for COSMIC](https://jwillmer.de/blog/projects/cosmic-text-editor.html)
- [Blog post: COSMIC Text Editor, from reading Markdown to writing it](https://jwillmer.de/blog/projects/cosmic-text-editor-writing-markdown.html)
- [Blog post: Find like Notepad++, and folders with their own icons](https://jwillmer.de/blog/projects/cosmic-text-editor-find-and-folder-icons.html)
- [Blog post: a transfer queue for COSMIC Files](https://jwillmer.de/blog/projects/cosmic-files-transfer-queue.html)
- [Blog post: zip files like folders, and photo folders for COSMIC Files](https://jwillmer.de/blog/projects/cosmic-files-zip-photo-folders.html)
- [Requests to COSMIC upstream](https://github.com/jwillmer/cosmic-ext-desktop-extras#upstream-requests): the issues that track some of these features for COSMIC itself, and the [Show and tell discussion](https://github.com/pop-os/cosmic-epoch/discussions/4002)
- [Technical documentation](technical.md): how each tool works, installed files, settings, patch maintenance, tests
- [For app developers](launcher-entry.md): put your own text on the taskbar's second line

Built on System76's [COSMIC](https://github.com/pop-os/cosmic-epoch) desktop. GPL-3.0. This
project is not affiliated with or endorsed by System76. COSMIC is a trademark of System76.
