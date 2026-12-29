"""Updates: installing the parts in SISTEMA and looking for new versions.

License: GPL-3.0-or-later (see LICENSE).
"""
import datetime
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import urllib.request
import zipfile
from contextlib import suppress
from pathlib import Path
from urllib.parse import urlparse

from idiomas import translate

from .config import FROZEN, LIB, RELEASE_API, RELEASE_PAGE, REQUIREMENTS, UPDATE_LOG, YTDLP_PACKAGE
from .ffmpeg import NO_WINDOW, find_tool
from .ytdlp import can_impersonate

MAX_ANSWER = 1_000_000
MAX_WHEEL = 200_000_000
MAX_WHEEL_FILES = 10_000


def get_ytdlp_version():
    """Returns the installed yt-dlp version from SISTEMA metadata, or None."""
    try:
        from importlib.metadata import version
        return version("yt-dlp")
    except Exception:
        pass
    try:
        import yt_dlp
        return getattr(getattr(yt_dlp, "version", None), "__version__", None)
    except Exception:
        return None


def describe_tools():
    """Returns lines with the detected version or path of each external tool."""
    import yt_dlp
    lines = [f"{translate('c_tool')} {yt_dlp.version.__version__}"]
    lines += [f"{tool}: {find_tool(tool) or translate('c_not_found')}" for tool in ("ffmpeg", "ffprobe", "node")]
    lines.append(f"{translate('c_incognito')} {translate('c_yes') if can_impersonate() else translate('c_no_update')}")
    return lines


# ── Installing ────────────────────────────────────────────────────────────
def _print_line(text):
    print(text, end="", flush=True)


def _read_url(source, timeout, limit, error):
    """Downloads an address, refusing answers that are too big."""
    with urllib.request.urlopen(source, timeout=timeout) as response:
        data = response.read(limit + 1)
    if len(data) > limit:
        raise RuntimeError(error)
    return data


def _find_wheel(package):
    """Returns (file name, address, checksum) of the latest wheel on PyPI."""
    data = json.loads(_read_url(f"https://pypi.org/pypi/{package}/json", 20, MAX_ANSWER, "PyPI response too large"))
    wheel = next((item for item in data.get("urls", []) if str(item.get("filename", "")).endswith(".whl")), None)
    if wheel is None:
        raise RuntimeError("No wheel found on PyPI")
    url = str(wheel.get("url") or "")
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in ("files.pythonhosted.org", "pypi.org"):
        raise RuntimeError("Unexpected wheel URL")
    checksum = str((wheel.get("digests") or {}).get("sha256") or "").lower()
    if not re.fullmatch(r"[0-9a-f]{64}", checksum):
        raise RuntimeError("Missing wheel checksum")
    return wheel["filename"], url, checksum


def _check_archive(archive):
    """Refuses a wheel that could write outside SISTEMA or fill the disk."""
    infos = archive.infolist()
    if len(infos) > MAX_WHEEL_FILES:
        raise RuntimeError("Too many files in wheel")
    if sum(info.file_size for info in infos) > MAX_WHEEL:
        raise RuntimeError("Wheel expands too much")
    root = LIB.resolve()
    for info in infos:
        if info.flag_bits & 0x1:
            raise RuntimeError("Encrypted wheel")
        target = (LIB / info.filename).resolve()
        if target != root and root not in target.parents:
            raise RuntimeError("Unsafe path in wheel")
        if (info.external_attr >> 16) & 0o170000 == 0o120000:
            raise RuntimeError("Symlink in wheel")


def _delete(target):
    if target.is_dir():
        shutil.rmtree(target)
    elif target.exists():
        target.unlink()


def _extract_wheel(payload):
    """Replaces the folders of the package in SISTEMA with those of the wheel."""
    LIB.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(payload)) as archive:
        _check_archive(archive)
        for name in {name.split("/")[0] for name in archive.namelist() if "/" in name and not name.startswith(".")}:
            _delete(LIB / name)
        archive.extractall(LIB)


def _install_wheel(package, log):
    """Updates a pure-Python wheel into SISTEMA in the packaged exe (no pip needed)."""
    lines = []

    def emit(text):
        lines.append(text)
        log(text)

    try:
        filename, url, checksum = _find_wheel(package)
        emit(f"Downloading {filename}...\n")
        payload = _read_url(url, 120, MAX_WHEEL, "Wheel too large")
        if hashlib.sha256(payload).hexdigest() != checksum:
            raise RuntimeError("Checksum mismatch")
        _extract_wheel(payload)
        emit("Done.\n")
        code = 0
    except Exception as exc:
        emit(f"Error: {exc}\n")
        code = 1
    with suppress(Exception):
        UPDATE_LOG.parent.mkdir(parents=True, exist_ok=True)
        with UPDATE_LOG.open("w", encoding="utf-8") as file:
            file.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} · wheel {package}\n")
            file.writelines(lines)
            file.write(f"\n--- exit code {code} ---\n")
    return code


def _pip_install(packages, log):
    """Installs or updates the packages in SISTEMA. Returns pip's exit code.
    Everything shown on screen is also saved to APP\\videofetch_actualizar.log."""
    command = [sys.executable, "-m", "pip", "install", "--upgrade", "--target", str(LIB), *packages]
    with UPDATE_LOG.open("w", encoding="utf-8") as logfile:
        logfile.write(f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S} · {' '.join(command)}\n")
        process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                   encoding="utf-8", errors="replace", creationflags=NO_WINDOW)
        for line in process.stdout:
            log(line)
            logfile.write(line)
            logfile.flush()
        code = process.wait()
        logfile.write(f"\n--- exit code {code} ---\n")
    return code


def read_required_packages(path=None):
    """Packages for SISTEMA: the exact versions in requirements.txt, except yt-dlp.
    yt-dlp is always the latest one, because an old version stops working when sites change."""
    lines = Path(path or REQUIREMENTS).read_text(encoding="utf-8").splitlines()
    packages = [line.split("#")[0].strip() for line in lines]
    return YTDLP_PACKAGE + tuple(item for item in packages if item and not item.startswith("yt-dlp"))


def update_ytdlp(log=_print_line):
    """Updates only yt-dlp in SISTEMA (quick update from the window)."""
    return _install_wheel("yt-dlp", log) if FROZEN else _pip_install(YTDLP_PACKAGE, log)


def update(log=_print_line):
    """Installs / updates yt-dlp, the AI subtitle parts and drag and drop in SISTEMA."""
    return update_ytdlp(log) if FROZEN else _pip_install(read_required_packages(), log)


# ── New versions of VideoFetch ────────────────────────────────────────────
def parse_version(value):
    """Turns "v1.2.3" into (1, 2, 3). Returns () if there is no version number."""
    match = re.match(r"^v?(\d+(?:\.\d+)*)", str(value or "").strip(), re.IGNORECASE)
    if not match:
        return ()
    return tuple(int(part) for part in match.group(1).split("."))


def is_newer(latest, current):
    """True if latest is a newer version than current."""
    latest_version, current_version = parse_version(latest), parse_version(current)
    if not latest_version or not current_version:
        return False
    size = max(len(latest_version), len(current_version))
    latest_version += (0,) * (size - len(latest_version))
    current_version += (0,) * (size - len(current_version))
    return latest_version > current_version


def fetch_latest_release(timeout=10):
    """Returns (tag, page URL) of the latest GitHub release, or None if it cannot be read."""
    request = urllib.request.Request(RELEASE_API, headers={
        "Accept": "application/vnd.github+json",
        "User-Agent": "VideoFetch",
    })
    try:
        data = json.loads(_read_url(request, timeout, MAX_ANSWER, "GitHub response too large"))
        tag = str(data.get("tag_name") or "").strip()
        if not re.fullmatch(r"[A-Za-z0-9._-]{1,64}", tag):
            return None
        url = str(data.get("html_url") or RELEASE_PAGE)
        parsed = urlparse(url)
        return tag, url if parsed.scheme == "https" and parsed.hostname == "github.com" else RELEASE_PAGE
    except Exception:
        return None
