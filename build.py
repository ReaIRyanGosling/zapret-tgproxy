#!/usr/bin/env python3
"""Builds the combined distributive: zapret-discord-youtube + TgProxy.

Assembles out\\zapret-tgproxy\\ from:
  1. official zapret-discord-youtube release zip (downloaded and cached)
  2. patched service.bat (menu gets "Install/Remove TgProxy" options)
  3. tgproxy.exe + tgproxyctl.exe from the TgProxy build (tg_proxy/dist)

Usage:
  python build.py            # assemble out\\zapret-tgproxy\\ + zip
  python build.py --no-zip   # only assemble the folder
"""
from __future__ import annotations

import io
import shutil
import sys
import zipfile
from pathlib import Path

# --------------------------------------------------------------------------
# Config
# --------------------------------------------------------------------------
ZAPRET_VERSION = "1.10.4"
ZAPRET_ZIP_URL = (
    "https://github.com/Flowseal/zapret-discord-youtube/releases/"
    f"download/{ZAPRET_VERSION}/zapret-discord-youtube-{ZAPRET_VERSION}.zip"
)
ZAPRET_INNER_DIR = f"zapret-discord-youtube-{ZAPRET_VERSION}"

# Local TgProxy build directory containing tgproxy.exe / tgproxyctl.exe
# (clone https://github.com/ReaIRyanGosling/tgproxy and run build.bat)
TGPROXY_DIST = Path(r"C:\project\tg_proxy\dist")
TGPROXY_VERSION = "0.1.0"

PROJECT_DIR = Path(__file__).resolve().parent
CACHE_DIR = PROJECT_DIR / "cache"
OUT_DIR = PROJECT_DIR / "out"
DISTRIB_DIR = OUT_DIR / "zapret-tgproxy"

# --------------------------------------------------------------------------
# service.bat patch
# --------------------------------------------------------------------------
OLD_MENU_SERVICE = """echo   :: SERVICE
echo      1. Install Service
echo      2. Remove Services
echo      3. Check Status
"""

NEW_MENU_SERVICE = """echo   :: SERVICE
echo      1. Install Service
echo      2. Remove Services
echo      3. Install TgProxy
echo      4. Remove TgProxy
echo      5. Check Status
"""

OLD_MENU_SETTINGS = """echo   :: SETTINGS
echo      4. Game Filter         [!GameFilterStatus!]
echo      5. IPSet Filter        [!IPsetStatus!]
echo      6. Auto-Update Check   [!CheckUpdatesStatus!]
echo      7. Replace active fakes
"""

NEW_MENU_SETTINGS = """echo   :: SETTINGS
echo      6. Game Filter         [!GameFilterStatus!]
echo      7. IPSet Filter        [!IPsetStatus!]
echo      8. Auto-Update Check   [!CheckUpdatesStatus!]
echo      9. Replace active fakes
"""

OLD_MENU_UPDATES = """echo   :: UPDATES
echo      8. Update IPSet List
echo      9. Update Hosts File
echo      10. Check for Updates
"""

NEW_MENU_UPDATES = """echo   :: UPDATES
echo      10. Update IPSet List
echo      11. Update Hosts File
echo      12. Check for Updates
"""

OLD_MENU_TOOLS = """echo   :: TOOLS
echo      11. Run Diagnostics
echo      12. Run Tests
"""

NEW_MENU_TOOLS = """echo   :: TOOLS
echo      13. Run Diagnostics
echo      14. Run Tests
"""

OLD_PROMPT = "set /p menu_choice=   Select option (0-12): "
NEW_PROMPT = "set /p menu_choice=   Select option (0-14): "

OLD_DISPATCH = """if "%menu_choice%"=="1" goto service_install
if "%menu_choice%"=="2" goto service_remove
if "%menu_choice%"=="3" goto service_status
if "%menu_choice%"=="4" goto game_switch
if "%menu_choice%"=="5" goto ipset_switch
if "%menu_choice%"=="6" goto check_updates_switch
if "%menu_choice%"=="7" goto replace_active_fakes
if "%menu_choice%"=="8" goto ipset_update
if "%menu_choice%"=="9" goto hosts_update
if "%menu_choice%"=="10" goto service_check_updates
if "%menu_choice%"=="11" goto service_diagnostics
if "%menu_choice%"=="12" goto run_tests
"""

NEW_DISPATCH = """if "%menu_choice%"=="1" goto service_install
if "%menu_choice%"=="2" goto service_remove
if "%menu_choice%"=="3" goto tgproxy_install
if "%menu_choice%"=="4" goto tgproxy_remove
if "%menu_choice%"=="5" goto service_status
if "%menu_choice%"=="6" goto game_switch
if "%menu_choice%"=="7" goto ipset_switch
if "%menu_choice%"=="8" goto check_updates_switch
if "%menu_choice%"=="9" goto replace_active_fakes
if "%menu_choice%"=="10" goto ipset_update
if "%menu_choice%"=="11" goto hosts_update
if "%menu_choice%"=="12" goto service_check_updates
if "%menu_choice%"=="13" goto service_diagnostics
if "%menu_choice%"=="14" goto run_tests
"""

# Insert TgProxy sections before the REMOVE section
OLD_REMOVE_ANCHOR = """:: REMOVE ==============================
:service_remove"""

NEW_REMOVE_ANCHOR = """:: TGPROXY =============================
:tgproxy_install
cls
chcp 65001 > nul

set "TGPROXY_DIR=%~dp0tgproxy"
set "TGPROXY_CTL=%TGPROXY_DIR%\\tgproxyctl.exe"

if not exist "%TGPROXY_CTL%" (
    echo [X] tgproxy\\tgproxyctl.exe not found.
    echo The tgproxy folder is missing or incomplete.
    pause
    goto menu
)

:: Portable mode: keep all TgProxy data inside the package folder
if not exist "%TGPROXY_DIR%\\TgProxy_data" mkdir "%TGPROXY_DIR%\\TgProxy_data"

echo Installing TgProxy (Telegram MTProto WS bridge proxy)...
echo.
"%TGPROXY_CTL%" install
echo.
echo If a Telegram window opened, press "Connect" in the proxy dialog.
echo   TgProxy config: %TGPROXY_DIR%\\TgProxy_data\\config.json
echo   TgProxy logs:   %TGPROXY_DIR%\\TgProxy_data\\logs
pause
goto menu


:tgproxy_remove
cls
chcp 65001 > nul

set "TGPROXY_CTL=%~dp0tgproxy\\tgproxyctl.exe"

if not exist "%TGPROXY_CTL%" (
    echo [X] tgproxy\\tgproxyctl.exe not found.
    pause
    goto menu
)

echo Removing TgProxy...
echo.
"%TGPROXY_CTL%" uninstall
pause
goto menu


:: REMOVE ==============================
:service_remove"""

# TgProxy status line in :service_status (chcp 437, English-only text)
OLD_STATUS_ANCHOR = """    call :PrintRed "Bypass (winws.exe) is NOT running."
)

pause
goto menu"""

NEW_STATUS_ANCHOR = """    call :PrintRed "Bypass (winws.exe) is NOT running."
)

echo:

tasklist /FI "IMAGENAME eq tgproxy.exe" | find /I "tgproxy.exe" > nul
if !errorlevel!==0 (
    call :PrintGreen "TgProxy (tgproxy.exe) is RUNNING."
) else (
    call :PrintYellow "TgProxy (tgproxy.exe) is NOT running. Install it via option 3."
)

pause
goto menu"""


def patch_service_bat(path: Path) -> None:
    text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
    replacements = [
        ("menu service", OLD_MENU_SERVICE, NEW_MENU_SERVICE),
        ("menu settings", OLD_MENU_SETTINGS, NEW_MENU_SETTINGS),
        ("menu updates", OLD_MENU_UPDATES, NEW_MENU_UPDATES),
        ("menu tools", OLD_MENU_TOOLS, NEW_MENU_TOOLS),
        ("prompt", OLD_PROMPT, NEW_PROMPT),
        ("dispatch", OLD_DISPATCH, NEW_DISPATCH),
        ("tgproxy sections", OLD_REMOVE_ANCHOR, NEW_REMOVE_ANCHOR),
        ("status block", OLD_STATUS_ANCHOR, NEW_STATUS_ANCHOR),
    ]
    for name, old, new in replacements:
        if old not in text:
            raise SystemExit(f"ERROR: patch block '{name}' not found in "
                             f"service.bat - upstream changed, update build.py")
        text = text.replace(old, new, 1)
    path.write_text(text.replace("\n", "\r\n"), encoding="utf-8", newline="")
    print(f"patched: {path}")


# --------------------------------------------------------------------------
# Build
# --------------------------------------------------------------------------
def download_zapret_zip() -> Path:
    import urllib.request

    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    zip_path = CACHE_DIR / f"zapret-discord-youtube-{ZAPRET_VERSION}.zip"
    if zip_path.exists():
        print(f"cached: {zip_path}")
        return zip_path
    print(f"downloading {ZAPRET_ZIP_URL} ...")
    req = urllib.request.Request(ZAPRET_ZIP_URL,
                                 headers={"User-Agent": "zapret-tgproxy-build"})
    with urllib.request.urlopen(req, timeout=120) as resp, \
            open(zip_path, "wb") as out:
        shutil.copyfileobj(resp, out)
    return zip_path


def main() -> None:
    keep_zip = "--no-zip" not in sys.argv

    zip_path = download_zapret_zip()

    if DISTRIB_DIR.exists():
        shutil.rmtree(DISTRIB_DIR)
    DISTRIB_DIR.mkdir(parents=True)

    with zipfile.ZipFile(zip_path) as zf:
        inner_prefix = f"{ZAPRET_INNER_DIR}/"
        for member in zf.namelist():
            if member.startswith(inner_prefix):
                zf.extract(member, CACHE_DIR)
    extracted = CACHE_DIR / ZAPRET_INNER_DIR
    shutil.copytree(extracted, DISTRIB_DIR, dirs_exist_ok=True)
    shutil.rmtree(CACHE_DIR / ZAPRET_INNER_DIR)

    # TgProxy
    tg_dir = DISTRIB_DIR / "tgproxy"
    tg_dir.mkdir(exist_ok=True)
    for exe in ("tgproxy.exe", "tgproxyctl.exe"):
        src = TGPROXY_DIST / exe
        if not src.exists():
            raise SystemExit(f"ERROR: {src} not found - build tg_proxy first")
        shutil.copy2(src, tg_dir / exe)
    (tg_dir / "TgProxy_data").mkdir(exist_ok=True)  # portable mode ON
    print(f"tgproxy: {tg_dir}")

    # Patch service.bat
    patch_service_bat(DISTRIB_DIR / "service.bat")

    print(f"assembled: {DISTRIB_DIR}")

    if keep_zip:
        out_zip = OUT_DIR / f"zapret-tgproxy-{ZAPRET_VERSION}+tg{TGPROXY_VERSION}.zip"
        if out_zip.exists():
            out_zip.unlink()
        with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
            for p in sorted(DISTRIB_DIR.rglob("*")):
                zf.write(p, p.relative_to(DISTRIB_DIR.parent))
        print(f"zip: {out_zip}")


if __name__ == "__main__":
    main()
