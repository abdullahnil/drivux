Name:           drivux
Version:        %{surum}
Release:        1%{?dist}
Summary:        Google Drive client for Linux: mount Drive as a disk and two-way sync folders
License:        MIT
URL:            https://github.com/abdullahnil/drivux
BuildArch:      noarch

Requires:       python3
Requires:       python3-gobject
Requires:       gtk4
Requires:       libadwaita >= 1.5
Requires:       fuse3
Requires:       libnotify
Recommends:     rclone
Recommends:     libappindicator-gtk3
Recommends:     (gnome-shell-extension-appindicator if gnome-shell)

%description
Drivux is a GNOME-style Google Drive client built on rclone. It mounts
Google Drive as a disk in the file manager and keeps selected folders in
two-way sync. A first-run wizard installs rclone and connects the account.

%install
cp -a %{kaynak}/. %{buildroot}/

%files
%license /usr/share/licenses/drivux/LICENSE
%doc /usr/share/doc/drivux/README.md
%doc /usr/share/doc/drivux/README.tr.md
/usr/bin/drivux
/usr/share/drivux/
/usr/share/applications/io.github.abdullahnil.Drivux.desktop
/usr/share/icons/hicolor/scalable/apps/io.github.abdullahnil.Drivux.svg
/usr/share/icons/hicolor/symbolic/apps/io.github.abdullahnil.Drivux-symbolic.svg
%config(noreplace) /etc/xdg/autostart/io.github.abdullahnil.Drivux.tray.desktop
/usr/lib/systemd/user/drivux.service
/usr/lib/systemd/user/drivux-disk.service

%changelog
* Wed Dec 23 2026 abdullahnil - 1.7.1-1
- Updates are verified: the downloaded file is checked against its SHA256 checksum before
  it is installed, and nothing is installed if it doesn't match
- Settings changed while a long first sync is running are no longer lost, and that first
  sync is no longer repeated
- Setup wizard: choosing a connection that already exists now really switches to it
- The mass-deletion warning says what the limit is: more than 50% of the files, not 50 files

* Sun Dec 13 2026 abdullahnil - 1.7.0-1
- Removed files go to the trash: when a sync deletes a file on the computer (because it
  was deleted on Drive) or replaces it with a newer version from Drive, the local copy is
  moved to the trash instead of being lost. Restore in Files puts it back in its folder;
  a replaced file is trashed as "name (old version DATE)" so restoring it never
  overwrites the new one. On by default; can be turned off in Settings

* Wed Dec 02 2026 abdullahnil - 1.6.1-1
- Folder cache fills even when Google rate-limits: after mounting, Drivux asks rclone
  (over a private socket) to read the whole folder tree and retries if it fails. In
  1.6.0 the refresh gave up on the first "rate limit exceeded", leaving Files and file
  dialogs to list every folder live
- Step-by-step guide for your own Google client ID (linked from the setup wizard)

* Wed Dec 02 2026 abdullahnil - 1.6.0-1
- Faster on big drives: the mount reads the whole folder tree in the background right
  after it starts (--vfs-refresh), so folders open instantly at any depth, not only the
  first three levels
- More Drive API calls per second (10 → 100), 8 parallel transfers, 32 MiB upload
  chunks, large files read in 4 parallel streams; file details cached for 10 s
- Folder sync uses batched listings (--fast-list)

* Thu Nov 26 2026 abdullahnil - 1.5.4-1
- Status icons show again on Adwaita 50+: Drivux ships its own fallback for icons the theme no longer has

* Thu Nov 26 2026 abdullahnil - 1.5.3-1
- Adding a folder creates it on Drive right away; the first sync no longer fails with "directory not found"
- Sync errors show the real rclone error instead of "bisync aborted"
- Only retry with --resync when the previous sync records are really missing

* Mon Nov 23 2026 abdullahnil - 1.5.2-1
- Always run the installed code: a "drivux" folder in the current directory no longer shadows it

* Mon Nov 23 2026 abdullahnil - 1.5.1-1
- "Update available" in the top bar menu opens the update dialog directly
- New command: drivux update

* Mon Nov 23 2026 abdullahnil - 1.5.0-1
- Built-in updates: checks GitHub once a day, installs the new .rpm/.deb or source release

* Mon Nov 23 2026 abdullahnil - 1.4.0-1
- Top bar (tray) icon with status and quick actions
- Faster browsing: the first folder levels are read in advance after mounting

* Mon Nov 23 2026 abdullahnil - 1.3.0-1
- New name: Drivux. English interface (Turkish follows the system language)
- Storage view shows Drive, Gmail and Google Photos usage separately
* Mon Nov 23 2026 abdullahnil - 1.2.0-1
- Yeni ad: G-Drivux; yeni uygulama simgesi; eski Drive Bağlantı kurulumundan otomatik geçiş
* Mon Nov 23 2026 abdullahnil - 1.1.0-1
- Kurulum sihirbazı, rclone'un otomatik kurulumu, Google Docs kısayolları, .rpm/.deb paketleri
