# Patched Files: tab counts, transfer queue, 7z archives, photo folders (technical)

Patch for COSMIC Files. Each file manager writes its window title, tab count and the item count of
the active tab to a file, so the [taskbar](taskbar.md) can show "N tabs" or "M items" for file
manager windows. COSMIC Files does not expose its tabs otherwise. User overview:
[files-tabs/README.md](../files-tabs/README.md).

## How it works

- The patch in `files-tabs/patches/` adds `src/tab_publisher.rs` to cosmic-files.
- Each process has one main window (New window starts a new process). The patched app writes
  `$XDG_RUNTIME_DIR/cosmic-files-tabs/<pid>.json`:

  ```json
  {"windows":[{"title":"Downloads — COSMIC Files","tabs":N,"items":M}]}
  ```

- `title` is the exact title the app sets on the window. `items` counts what the active tab
  lists: files and folders, hidden ones only while "Show hidden files" is on, search results
  while a search runs. It comes from the app's own item list, not from a disk read.
- The app checks the counts on every view rebuild, but walks the item list only when the list
  was replaced or resized, the active tab changed or "Show hidden files" was toggled, and at most
  once per 500 ms otherwise. While a folder is still loading, `items` is 0.
- The file is rewritten atomically and only when the title, tab count or item count changes, from
  a writer thread off the UI thread. While a big folder loads, the count changes many times: the
  first change is written at once, then at most one write per 500 ms with the latest count.
- The file is removed when the window closes and when the app exits normally. A file left by a
  crashed process names a dead pid.
- The taskbar matches the file's entries to windows by title.

## Folder icons from `.directory`

A second patch adds `src/dir_icon.rs`: a folder with a `.directory` file (the KDE/Dolphin
convention) shows the icon named there instead of `folder` or the XDG special-folder icon.

![COSMIC Files on the home folder: projects shows folder-development in the grid and folder-development-symbolic in the sidebar](media/files-folder-icon.svg)

```ini
[Desktop Entry]
Icon=folder-development
```

- Only `Icon` in the `[Desktop Entry]` group counts; other groups, `#`/`;` comments, blank lines,
  CRLF line endings, a UTF-8 BOM and localized keys (`Icon[de]=`) are handled. `Icon=` is a theme
  icon name or an absolute path to an image file of at most 1 MB; relative paths are ignored.
- Used for the grid and list icons, and for the sidebar (`<name>-symbolic`). A name missing from
  the theme falls back to `folder` (`folder-symbolic` in the sidebar); an image path that does not
  exist keeps the normal icon.
- Reads at most the first 4 KB, only for directories. Folders below remote, FUSE and automount
  points (gvfs, smb/cifs, nfs, sshfs and other `fuse.*`, `autofs`; from `/proc/self/mountinfo`,
  re-read at most every 5 s) are skipped without any file access. A remote folder reached through
  a symlink is caught by the folder's own file system type (the app's `FsKind`).
- The result is cached per folder and checked against the size, mtime, inode and ctime of
  `.directory` on every lookup (one `stat`), so a new, edited or removed file shows the next time the parent folder is
  listed. A missing or unreadable file means the normal icon, logged at debug level only.
- The hooks are three lines each in `folder_icon` and `folder_icon_symbolic` (`src/item/mod.rs`). The
  desktop icons (`cosmic-files-applet`) stay the system build and do not show these icons.

## Transfer queue

`src/operation/queue.rs` decides what may run. Copy, Compress, Extract, Test archive and a Move between
mounts (`/proc/self/mountinfo`) are queued; everything else starts at once.

- Order within a window: the queue, changed by "run next", "move up" and "move down". "Start now" starts an
  operation next to the running one.
- Between windows (each is a process): an exclusive `flock` on
  `$XDG_RUNTIME_DIR/cosmic-files-tabs/queue.lock`, held while a queued operation runs. The kernel releases it
  when a process dies. Who gets it next is not ordered.
- A paused operation gives its turn to the next one, in this window or another. "Pause all" holds the queue of
  its window.
- Settings (cosmic-config of Files): `parallel_transfers` and `verify_transfers`, both `false`.

## Continuing transfers

`src/operation/transfer.rs` keeps a journal per copy or move in
`$XDG_STATE_HOME/cosmic-files-tabs/transfers/`: `<id>.json` (what goes where, state) and `<id>.log` (one line
per started, finished or removed file, and per complete item). The process that runs a transfer holds a `flock` on the log, so another window
does not offer a transfer that is still running.

- A file of 8 MiB or more is synced to the drive before it counts as finished. Smaller ones are
  synced in groups of 64 or with the whole file system (see below), and read back from the drive and compared
  on continue.
- A move removes originals only after all copies and their folders are synced, and keeps an original that
  changed after it was copied.
- The log is synced about once a second, so a power loss takes at most its last second.
- On continue, a finished file is skipped if the original still has the recorded size and time and the copy has
  them too. A copy with another time is compared with the original. The file that was started but not finished
  is removed and copied again, but only if it is the one this transfer created (by creation time, else because
  its content is the beginning of the original). The same goes for an incomplete file whose log line was lost:
  it must be newer than the transfer, and all its content the beginning of the original.
- Removing a transfer from the list removes its incomplete file, also without the original's drive. If the
  file system has no creation times to recognize it by, the transfer stays in the list until the drive is back.
- A missing source or target folder, or an empty mount point, is an error ("connect the drive"), never a
  finished transfer.
- A continued move removes the empty folder of an item that was complete, and takes a file that already has its
  new name (a hard link) as moved, without asking.
- The log is read where the transfer runs, so a long one does not freeze the window. Every waiting or failed
  transfer keeps its log open, so Files raises its limit of open files to 65,536.
- 50 finished transfers are kept, without their logs; cancelled ones are dropped.

The CRC check computes a CRC32 while copying, syncs the copy, drops it from the page cache
(`posix_fadvise`) and reads it back. A network server can still answer from its own cache.

## Small files

`src/operation/small.rs` copies files up to 1 MiB ahead of the normal one-by-one copy, 16 at a time, in rounds
of at most 256 files or 64 MiB.

- It only takes the simple case. An existing target, an error, a file reached twice and two targets with
  the same name are left to the normal copy, which asks and reports.
- On file systems of a local disk (ext4, btrfs, xfs, f2fs, FAT, exFAT, ntfs3, bcachefs) the files are flushed
  together by one `syncfs`, before a move removes originals. Elsewhere (network shares, FUSE), and with the
  CRC check on, every file is synced on its own, 16 at a time.
- Packing the files for the way was not worth it: a network share cannot unpack them at the other end, and the
  time goes into creating and flushing each file, not into sending its data.

| 1,000 files of 8 KiB, seconds | one by one | 16 at a time |
|---|---|---|
| SSD (ext4) | 4.3 | under 1 |
| SSD, CRC check | 6.1 | 0.7 to 1.3 |
| Network share (SMB) | 29.2 | 3.8 (3.1 to 4.9) |
| Network share, CRC check | 38.3 | 4.1 (3.5 to 4.6) |

Through the real window. The share with 16 at a time: average and range of four runs each, taken in turns; the
others: one run. For files this small the check costs little, because most of the time goes into creating them.

## Photo folders

`src/folder_view.rs` decides how a folder is shown: its own view, else the view of the nearest folder above that
passes it on, else the photo view if the setting `photo_folders` is on, else the default.

- Views are saved in the state of Files (cosmic-config, `folder_views`), never in the folder. Only differences to
  the default are kept, for the last 999 folders. The sorting was already saved per folder by COSMIC Files.
- Each window is a process and the state is written as a whole, so the list is read again right before a change.
- A photo folder has at least 3 pictures or videos, and they are more than half of its visible files. That is
  decided when the folder is opened, not while files come and go.
- Picking the grid in a photo folder starts at 256 px instead of 64 px, unless the folder has a size of its own.
- The right-click menu of a file offers the other view too: a long list has no empty space to click on.
- From 192 px on, the grid is compact: pictures grow to fill the row, and a zoom step goes on until the number
  of columns changes. The largest size is 512 px.

`src/picture.rs` turns pictures upright by their EXIF orientation, for thumbnails and the preview. Thumbnails that an
older version saved on their side are made again.

The preview (`src/tab/gallery.rs`) is a layer over the files in the tab, so the grid keeps its position. It loads
the current picture and one on each side in the background, two at a time and no larger than the window needs, and
frees all others. Until a picture is there, its thumbnail stands in at the same size.

Marks (`src/tab/marks.rs`) are paths, kept per tab and only in memory. A mark goes away when its file is moved or
deleted, or is gone when its folder is read again.

Two rules protect files:

- An action takes only files the user sees (`Tab::acts_on`): marked ones while "Show only marked" is on, and in
  the preview only the picture it shows.
- Marked files from several folders can have the same name. Stock COSMIC Files renames all moved files at once, so
  the last one replaced the others without a question. Such files now go the way that asks and can keep both.
  "Replace" for all means files that were there before, never those that were moved together.

## Opening a window

The sidebar shows a full or an empty trash can, and stock COSMIC Files asks the trash service (`gvfsd-trash`) for
that about 20 times while a window opens. The window stands still for each answer, and the service looks for a
trash folder on every mounted drive and network share each time. With many shares a window needs seconds to
appear. `Trash::is_empty` (`src/trash/mod.rs`) now remembers the answer for 10 seconds, or until the trash reports
a change.

Time until a window shows its first picture, with 18 network shares, five runs each:

| | Seconds |
|---|---|
| Stock COSMIC Files | 1.0 to 2.9 |
| Remembered answer | 0.2 to 0.5 |

## Opening a folder

The type of a file comes from its name when only one type fits. COSMIC Files reads the start of every file before
it looks at the name, which changes nothing in that case. Measured on a hard disk with 344 pictures that were not
read before: 2.8 seconds for these reads, 0.5 seconds for all the rest.

While a folder is being read, the tab shows a moving bar, from 0.2 seconds on so that fast folders do not flicker.
A local folder that cannot be read says so instead of "Empty folder".

## Lists and messages

`src/operation/words.rs` (texts) and `src/operation_list.rs` (widgets) keep dialogs and the history readable with
any number of files and operations:

- Names are cut in the middle at 60 characters, paths at 100, and errors after 10 lines. Files are named as
  "first file and 243 more".
- A dialog lists at most 20 operations, a section of the history 100, then "and N more".
- Failures that were not answered yet share one dialog.
- The cause of an error is taken from the system error (drive full, no permission, read-only, connection lost,
  too large for FAT32, ...). The technical text goes to the log.

## Archives

### Browsing zip and tar

`src/archive_browse.rs` holds everything archive-specific. A zip or tar is mounted through the GVFS archive
backend (`archive://` + the file URI escaped twice) and shown as a plain `Location::Path` of its FUSE folder
(`$XDG_RUNTIME_DIR/gvfs/archive:host=...`). `parse(path)` turns such a path back into the archive file and
the path inside; the path bar, title, Up, sidebar and recents use it. GVFS cannot mount 7z ("does not
support seeking"), so 7z, RAR and ISO are not browsed.

- Mounts this process made are tracked and unmounted when no tab shows them, not while an operation runs.
  An archive stays mounted while the clipboard of this window holds files from it, and a copy whose
  archive was unmounted since (for example pasted in another window) mounts it again, once. Back or Forward
  into an unmounted archive mounts it again. A crash leaves the mount until the next start of Files: at start,
  with no other Files process running, it unmounts every archive mount (`$XDG_RUNTIME_DIR/gvfs/archive:*`)
  that no process of the user has a file, mapped file or working folder in (`/proc/*/fd`, `maps`, `cwd`).
- `Location::is_read_only()` gates menus, shortcuts, drops and dialogs; `guard()` in `App::operation` is the
  last check: a Move out of an archive becomes a Copy, any write into one is refused with a toast.
- Opening a file inside copies it to `~/.cache/cosmic-files-tabs/archive-open/<archive>-<hash>/` off the UI
  thread and opens the copy. Programs and desktop files are not started from there.
- Listing a folder inside an archive reads nothing from the files: upstream reads the size of every picture on a
  GVFS mount while scanning (`item_from_gvfs_info`), which unpacks each one; that is skipped inside archives.
- Pictures (`image/*`) open from the FUSE path instead, so a viewer finds the siblings. The archive stays
  mounted while the app runs: its program name is looked up in `/proc/*/comm` every 20 s, after a grace of
  60 s for the start. When its window closes, Files waits in the background for such apps before it
  unmounts and exits. Apps started through `flatpak` or a script, or by `xdg-open`, cannot be told: their
  archive stays mounted until Files closes.
- GVFS on damaged and password zips: garbage or a zip damaged in the middle fails to mount (toast with an
  Archive Manager button); a password zip or a truncated one mounts, but reads fail with EIO, shown as "could
  not be read from the archive".

### Other archives

`App::open_file` sends other archives to the extract dialog only when no default app is set for their type
(`has_default_app`: the first app in the MIME cache is marked default and is not Files itself). COSMIC
ships `cosmic-mimeapps.list` with Archive Manager as the default, so a double click opens it there.

`src/sevenzip.rs` runs `7z` or `7zz` from `PATH` for 7z, RAR and ISO files, for testing, and for
creating 7z files. Zip and tar keep the built-in code.

- The password goes through standard input, never through the command line or the environment. Failed
  operations do not keep it; a retry asks again.
- On Linux 5.13 and later the program runs under Landlock and can only write to its output folder. Links that
  lead out of that folder are dropped and named in the error.
- A new archive is made in a hidden folder next to the target and renamed when complete, never over an existing
  file. A crash can leave that `.cosmic-files-7z-*` folder behind.
- Pause and cancel use `SIGSTOP` and `SIGKILL`.
- The built-in zip code refuses an entry that would be written through a link from the same zip.

## Installed files

`files-tabs/build.sh` (run by `./install.sh files-tabs`) installs:

| Path | What |
|---|---|
| `~/.local/bin/cosmic-files-tabs` | The patched file manager |
| `~/.local/bin/cosmic-files` | Link to it. "Show in folder" in other apps (`org.freedesktop.FileManager1`, served by `cosmic-files-applet`) and other launches by name start `cosmic-files` from the session `PATH`, which has `~/.local/bin` first. |
| `~/.local/share/applications/com.system76.CosmicFiles.desktop` | Copy of the system entry pointing at the patched file manager (launcher, dock, folders opened through the `inode/directory` type) |
| `~/.local/share/icons/hicolor/scalable/places/folder-development{,-symbolic}.svg` | The code folder icon for `Icon=folder-development` in a `.directory` file (COSMIC has none) |
| `~/.local/state/files-tabs/built-commit` | Upstream commit it was built from |
| `~/.cache/files-tabs/cosmic-files` | Upstream source clone |

No D-Bus service override: no package ships an activatable `org.freedesktop.FileManager1`
service; `cosmic-files-applet` (desktop icons, started by the session) owns the name and starts
`cosmic-files` by name. The desktop icons themselves stay the system `cosmic-files-applet`.

## Commands

```text
./install.sh files-tabs               build the installed cosmic-files version + patches, install per user
./install.sh --uninstall files-tabs   back to the system file manager
files-tabs/build.sh [--uninstall]     the same steps without the installer
```

Needs the same Rust toolchain as the taskbar, see [taskbar](taskbar.md#commands). `build.sh` does
not restart the panel and does not close file manager windows.

## Configuration

See [the settings](../files-tabs/README.md#settings).

## Limits

- Only windows opened after the install use it: open file manager windows keep the old binary
  until they are closed.
- The file of a process killed by a signal stays until its pid is reused or the session ends.
- Two windows with the same title get no count.
- Built from the `cosmic-files` commit the patches were tested on (`files-tabs/patches/BASE`),
  whatever version is installed: it is a self-contained binary. A newer `cosmic-files` from apt
  gets one notice during the build and needs no rebuild; `./install.sh --update` moves to a newer
  base when a release of this repo does. See [patch series](patch-series.md#what-the-user-builds).
