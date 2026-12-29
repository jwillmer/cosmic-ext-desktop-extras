# Files: photo folders, transfer queue, 7z archives, tab counts

Blog posts: [a transfer queue for COSMIC Files](https://jwillmer.de/blog/projects/cosmic-files-transfer-queue.html) ·
[folders with their own icons](https://jwillmer.de/blog/projects/cosmic-text-editor-find-and-folder-icons.html)

Lets the [Taskbar](../taskbar/README.md) show what each COSMIC Files window holds: "2 tabs" when
it has several tabs, or "14 items" for the folder you are looking at when it has one.

This add-on installs a patched COSMIC Files, built from System76's source at the version the patches
were tested on. It also:

- copies and moves [one after the other](#transfer-queue) instead of all at once, continues them
  after a crash or a restart, and can check every copy
- remembers the view of every folder, shows [pictures](#photo-folders) as a large grid, and has a preview and a
  way to pick the best ones
- opens, tests and creates [7z archives](#archives), and opens RAR and ISO files
- opens windows faster when many drives or network shares are connected, and folders with many pictures on a
  hard disk. A folder that takes a moment shows a loading bar instead of nothing
- gives folders [their own icon](#folder-icons)

The counts need the Taskbar; everything else works without it.

## What the count means

- "N tabs" when the window has more than one tab.
- "M items" with one tab: the files and folders the window shows, hidden files only while "Show
  hidden files" is on, and the search results while a search runs.

## Transfer queue

Copies, moves to another drive, and packing or unpacking archives run one at a time. The next one
starts when the one before it ends, also when they were started in different windows. Moves within
the same drive take no time and never wait.

![The list of transfers in COSMIC Files: a running copy with progress, speed and time left, a waiting move of 20,000 files, and a failed copy with its reason](../docs/media/files-transfers.svg)

Click **Details** below the progress bar, or open **Edit > History...**, to manage them:

- See the current file, how many files and how much is done, the speed and the time left.
- Pause, continue or cancel each one. Pausing one lets the next one start; the pause button below the
  progress bar stops them all.
- For a waiting one: start it now, run it next, or move it up or down.
- See in plain words why one failed, and retry it. Several failures share one message.

**Many small files.** Within one copy or move, files up to 1 MB are copied 16 at a time, because for them
most of the time goes into waiting for the drive or the server. 1,000 files of 8 KB to a network share
took about 4 seconds instead of 29, and to an SSD under a second instead of 4.

**Continue after a restart.** If the PC or Files stops in the middle of a copy or move, the next
Files window asks whether to continue. Files that are complete are not copied again; the file that
was cut off starts again from its beginning. The last 50 finished transfers stay in the list until
you clear it.

![Two dialogs of COSMIC Files: one asks whether to continue interrupted transfers, the other creates a 7z archive with a password, compression level and split size](../docs/media/files-dialogs.svg)

**Check copies (CRC).** Off by default. When on, Files reads every copy back from the drive and
compares it with the original. A copy that differs is removed and the original is kept. This takes
longer, because every file is read a second time.

## Photo folders

Right-click and choose **Grid view**. A folder that holds mostly pictures and videos then shows them large, with
little space between them, and opens like that from now on. Photos are shown upright, the way the camera was held.

To get this in every photo folder without choosing it, turn on **Open photo folders as a large grid** in the
settings. Subfolders do not count, so an album with a few folders in it is still an album.

**Every folder remembers its view.** Grid or list, the picture size (Ctrl and + or -) and the sorting belong to
the folder you set them in. Switch between grid and list by right click, with Ctrl+1 and Ctrl+2, or in the
**View** menu, which has the rest:

| Entry | What it does |
|---|---|
| Use this view for subfolders | The folders inside look the same, until you change one of them |
| Reset the view of this folder | Back to how it looked before you changed it |
| Use this view as the default | For all folders you did not set yourself |

![The preview in COSMIC Files: a large photo, its neighbours in a strip below with the current one highlighted and two marked, and a bar to show, copy or move the 12 marked files](../docs/media/files-photos.svg)

**Large preview.** Select a picture and press Space. It fills the tab, with its neighbours in a strip below. The
arrow keys, the mouse wheel or a click in the strip go to another one; after the last picture comes the first. Space or Esc closes the preview, and the
folder is still where you were. Delete moves a picture to the trash and shows the next one.

**Pick the best ones.** Press Insert to mark a file, or M in the preview. Marks stay while you browse on, also
into other folders. The bar at the bottom shows how many there are, and can show only the marked ones, or copy
or move them all together. Marks are gone when you close the tab.

## Archives

A double click on a zip or tar file (also `.tar.gz`, `.tar.xz`, `.tar.bz2`, `.tar.zst`) opens it like a
folder in the same tab, as in Windows Explorer. The path bar shows it as `Downloads › Photos.zip › Folder`
and Back leaves it again. If opening takes a moment, the tab says so with a moving bar.

![COSMIC Files inside a zip file in list view: the path bar shows the zip like a folder, the list shows a folder and photos with thumbnails, and the right-click menu offers Extract all and Open in archive manager, with Paste turned off](../docs/media/files-archive.svg)

- **Read-only.** Nothing can be written into an archive: rename, delete, paste and new folder are off, and
  dragging files out copies them. Files says so when something tries.
- **Opening a file** inside opens a temporary copy, so the app can work normally. Changes stay in that copy,
  not in the archive. Copies older than a day are removed when Files starts. Pictures open straight from
  the archive instead, so the picture viewer can go to the others next to them.
- **Extract all** and **Open in archive manager** are in the File menu and on a right click inside.
- A program inside an archive is not started from there; extract it first.
- A damaged archive shows a message with a button for Archive Manager. A password-protected zip opens, but
  its files cannot be read: use Archive Manager or Extract for those.

Other archive types (7z, RAR, ISO) open in the default app for their type, such as Archive Manager.
Without one, the extract dialog opens, as stock Files always does. **Extract** and **Extract To...** stay in
the right-click menu.

With 7-Zip installed (`sudo apt install 7zip`, for compressed RAR files also `7zip-rar`), the right-click
menu can do more:

- **Extract** also opens 7z (with split `.7z.001` files), RAR and ISO files.
- **Test archive** reads an archive and names the files that are broken.
- **Compress** offers `.7z` with a password, hidden file names, a compression level and a split size
  (the right dialog in the picture above).

Without 7-Zip these entries are missing and zip and tar work as before.

## Folder icons

A folder can show its own icon, the way Music shows the music icon. The patched Files reads the
icon from a small `.directory` file inside the folder, the same file KDE's Dolphin uses.

![COSMIC Files on the home folder: the standard folders with their icons, and projects with the code folder icon, also in the sidebar](../docs/media/files-folder-icon.svg)

To give your projects folder the code folder icon:

1. Create the file `~/projects/.directory` with these two lines:

   ```ini
   [Desktop Entry]
   Icon=folder-development
   ```

2. In Files, open the folder that lists `projects` (here your home folder) and press F5 to reload it.

`folder-development` is a COSMIC-style folder with `</>` that this tool installs (see
[icons/](icons/README.md)). `Icon=` takes any icon name from your icon theme, or an absolute path
to an image of up to 1 MB. An icon name the theme does not have shows the plain folder. If the
folder is in the sidebar, it shows the matching small icon there too.

Stock COSMIC Files has no custom folder icons yet; these requests track
it: [cosmic-files #591](https://github.com/pop-os/cosmic-files/issues/591) and
[cosmic-files #1427](https://github.com/pop-os/cosmic-files/issues/1427) (closed as a duplicate).

## Drag onto a tab

Hold dragged files over another tab and that tab opens after 0.8 s, so you can drop them into its folder.
Stock Files waits 1.6 s. Folders inside the view keep the 1.6 s, so a drag across the view does not
open every folder it passes. Moving off the tab before the time is up cancels it.

## Install

```sh
./install.sh files-tabs
```

Needs Rust and a few build packages (the installer offers to install them). File manager windows
that are already open keep running the old version until you close them.

## Uninstall

```sh
./install.sh --uninstall files-tabs
```

The launcher, the dock and "Show in folder" open COSMIC's own file manager again. The desktop
icons are not affected either way.

## Settings

| Setting | Where | Default | What it does |
|---|---|---|---|
| One transfer at a time | **Edit > History...** | on | Off: transfers run at the same time, as in stock COSMIC Files |
| Check copies (CRC) | **Edit > History...** | off | Compares every copy with its original |
| Open photo folders as a large grid | **View > Settings...** | off | Folders of mostly pictures or videos start as a large grid, until you choose another view |

## Known limits

- Two file manager windows with exactly the same title get no count.
- Folder icons from `.directory` show in the file manager windows and their sidebar, not in the
  desktop icons (those are COSMIC's own). Folders on network shares (smb, sftp, nfs) keep the
  plain icon. After you add or edit a `.directory` file, reload the folder that lists it (F5).
- Folders on network shares that Files opens itself (smb, sftp) have no small pictures, so they do not count as a
  photo folder. Shares mounted by the system do.
- The preview shows pictures and texts, not videos.
- Only copies and moves can continue after a restart, not packing and unpacking. A transfer you cancel
  is not kept.
- Closing the window while a transfer runs lets it finish. A paused one, or one that has a question, stops;
  the next Files window asks whether to continue it.
- Between windows, transfers take turns, but not always in the order you started them.
- Transfers from windows that still run the old version do not wait for the new ones.
- 7-Zip cannot tell a wrong password from a damaged archive, so Files says it may be either.
- While a large folder is still loading, the count starts at 0 and climbs until the folder is loaded.
- A COSMIC update needs no rebuild: it is always built from the tested version. `./install.sh --update`
  brings new releases, which move the patches to newer COSMIC versions.

Technical details: [docs/files-tabs.md](../docs/files-tabs.md).
