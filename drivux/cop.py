"""Files removed or replaced on the computer by a sync go to the system trash.

When a file is deleted on Drive (on the web, a phone or another computer), the sync
deletes it on this computer too, and when a newer version comes from Drive it replaces
the local one. rclone bisync --backup-dir1 moves those local files into a staging
folder instead of deleting them. After each sync, this module moves them on to the
freedesktop trash (the same one Files uses) and records each file's original place,
so "Restore" in Files puts it back where it was.

A replaced file is trashed under a name like "report (old version 2026-12-13 01.10).pdf",
so restoring it never overwrites the newer file.
"""

import hashlib
import os
import shutil
import time
from pathlib import Path
from urllib.parse import quote

from . import ortak
from .ceviri import _

BEKLEME = ortak._data / "drivux" / "silinenler"   # rclone puts the files here first
COP = ortak._data / "Trash"                        # the user's home trash (freedesktop spec)


def bekleme_klasoru(yerel: str) -> Path | None:
    """Staging folder for one synced folder; None if it would overlap the synced folder."""
    kok = ortak.yol(yerel).resolve()
    hedef = BEKLEME / hashlib.sha1(str(kok).encode()).hexdigest()[:12]
    if kok == hedef or kok in hedef.parents or hedef in kok.parents:
        return None   # rclone refuses a backup folder inside the synced folder
    return hedef


def _eski_surum_adi(yol: Path) -> Path:
    tarih = time.strftime("%Y-%m-%d %H.%M")
    if yol.is_dir():
        kok, uzanti = yol.name, ""
    else:
        kok, uzanti = os.path.splitext(yol.name)
    return yol.with_name(f"{kok} ({_('old version')} {tarih}){uzanti}")


def _cope_at(kaynak: Path, asil: Path) -> None:
    """Moves kaynak to the trash, recorded as if it had been deleted from asil."""
    dosyalar, bilgiler = COP / "files", COP / "info"
    dosyalar.mkdir(parents=True, exist_ok=True, mode=0o700)
    bilgiler.mkdir(parents=True, exist_ok=True, mode=0o700)
    kok, uzanti = (asil.name, "") if kaynak.is_dir() else os.path.splitext(asil.name)
    for i in range(1, 10000):
        ad = asil.name if i == 1 else f"{kok}.{i}{uzanti}"
        bilgi = bilgiler / f"{ad}.trashinfo"
        try:
            # The spec reserves a name by creating its .trashinfo file first (atomically)
            fd = os.open(bilgi, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        except FileExistsError:
            continue
        hedef = dosyalar / ad
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                if os.path.lexists(hedef):
                    raise FileExistsError
                f.write("[Trash Info]\n"
                        f"Path={quote(str(asil), safe='/')}\n"
                        f"DeletionDate={time.strftime('%Y-%m-%dT%H:%M:%S')}\n")
            shutil.move(str(kaynak), str(hedef))   # a rename: both are under ~/.local/share
            return
        except FileExistsError:
            bilgi.unlink(missing_ok=True)
            continue
        except BaseException:
            bilgi.unlink(missing_ok=True)
            raise
    raise OSError(f"no free name in the trash for {asil.name}")


def _dosya_sayisi(yol: Path) -> int:
    if not yol.is_dir() or yol.is_symlink():
        return 1
    return sum(len(dosyalar) for _d, _a, dosyalar in os.walk(yol)) or 1


def bosalt(yerel: str, log=print) -> int:
    """Moves everything in the folder's staging area to the trash. Returns the file count.

    A folder that is gone on the computer is trashed as one item. If it still exists
    (only some files in it were removed), its files are trashed one by one.
    Whatever fails stays in the staging folder and is tried again after the next sync.
    """
    bekleme = bekleme_klasoru(yerel)
    if not bekleme or not bekleme.is_dir():
        return 0
    kok = ortak.yol(yerel)
    sayi = 0

    def isle(b: Path, y: Path):
        nonlocal sayi
        for oge in sorted(b.iterdir()):
            asil = y / oge.name
            try:
                if oge.is_dir() and not oge.is_symlink():
                    if asil.is_dir() and not asil.is_symlink():
                        isle(oge, asil)
                        try:
                            oge.rmdir()
                        except OSError:
                            pass   # something in it couldn't be trashed
                        continue
                    n = _dosya_sayisi(oge)
                else:
                    n = 1
                if os.path.lexists(asil):
                    asil = _eski_surum_adi(asil)   # replaced, not deleted
                _cope_at(oge, asil)
                sayi += n
            except OSError as e:
                log(f"  trash: {oge}: {e}")

    isle(bekleme, kok)
    try:
        bekleme.rmdir()
    except OSError:
        pass
    return sayi
