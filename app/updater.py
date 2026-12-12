import json
import os
import subprocess
import sys
import tempfile
import urllib.request
import webbrowser
from datetime import datetime, timezone
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from PyQt6.QtWidgets import QMessageBox, QProgressDialog, QApplication
from i18n import tr

LOCAL_VERSION = "3.2"
GITHUB_LATEST_API = "https://api.github." + "com/repos/BlaSla/NowPiano/releases/latest"
GITHUB_RELEASES_URL = "https://github." + "com/BlaSla/NowPiano/releases"

def _parse_ver_tuple(tag: str):
    clean = str(tag).strip().lstrip("vV").split("-")[0]
    parts = []
    for p in clean.split("."):
        try:
            parts.append(int(p))
        except ValueError:
            parts.append(0)
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts)

def _parse_iso_utc(iso_str: str) -> datetime:
    cleaned = str(iso_str).strip().replace("Z", "+00:00")
    return datetime.fromisoformat(cleaned).astimezone(timezone.utc)

def _get_local_build_time() -> datetime:
    try:
        target = sys.executable if getattr(sys, "frozen", False) else __file__
        ts = os.path.getmtime(target)
        return datetime.fromtimestamp(ts, tz=timezone.utc)
    except Exception:
        return datetime(2026, 11, 25, 12, 0, tzinfo=timezone.utc)

def _launch_clean_reinstall(installer_path: str):
    app_dir = os.path.dirname(os.path.abspath(sys.executable)) if getattr(sys, "frozen", False) else os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    ps1_path = os.path.join(tempfile.gettempdir(), "nowpiano_self_update.ps1")
    ps1_body = f'''$ErrorActionPreference = 'SilentlyContinue'
$installer = '{installer_path.replace("'", "''")}'
$curAppDir = '{app_dir.replace("'", "''")}'

# 1. Ждём и закрываем все запущенные окна предыдущей версии NowPiano
Start-Sleep -Seconds 1
foreach ($procName in @('NowPianoV3', 'NowPiano')) {{
    Get-Process -Name $procName -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue
}}
Start-Sleep -Seconds 2

# 2. Ищем деинсталлятор предыдущей версии в реестре и папке установки и тихо удаляем старую версию
$uninsList = @()
$regRoots = @(
    'HKLM:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*',
    'HKLM:\\SOFTWARE\\WOW6432Node\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*',
    'HKCU:\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\Uninstall\\*'
)
foreach ($root in $regRoots) {{
    Get-ItemProperty $root -ErrorAction SilentlyContinue | Where-Object {{
        $_.DisplayName -like '*NowPiano*' -or $_.PSChildName -like '*V3NOWPIANO2026*'
    }} | ForEach-Object {{
        if ($_.UninstallString) {{
            $u = $_.UninstallString.Trim('"').Split(' ')
            if (Test-Path $u) {{ $uninsList += $u }}
        }}
    }}
}}
$localUnins = Join-Path $curAppDir 'unins000.exe'
if (Test-Path $localUnins) {{ $uninsList += $localUnins }}

foreach ($uExe in ($uninsList | Select-Object -Unique)) {{
    Start-Process -FilePath $uExe -ArgumentList '/VERYSILENT /SUPPRESSMSGBOXES /NORESTART' -Wait
}}
Start-Sleep -Seconds 1

# 3. Устанавливаем скачанную новую версию и запускаем её
if (Test-Path $installer) {{
    Start-Process -FilePath $installer -ArgumentList '/SILENT /SUPPRESSMSGBOXES /NORESTART' -Wait
}}
'''
    with open(ps1_path, "w", encoding="utf-8-sig") as f:
        f.write(ps1_body)

    cf = 0x08000000 if os.name == "nt" else 0
    subprocess.Popen(
        ["powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1_path],
        creationflags=cf,
        close_fds=True,
    )

class UpdateCheckWorker(QThread):
    finished_check = pyqtSignal(bool, str, str, str, str)

    def run(self):
        try:
            headers = {"User-Agent": "NowPiano-Updater/3.2", "Accept": "application/vnd.github+json"}
            try:
                req = urllib.request.Request(GITHUB_LATEST_API, headers=headers)
                with urllib.request.urlopen(req, timeout=12) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
            except Exception:
                all_api = "https://api.github." + "com/repos/BlaSla/NowPiano/releases?per_page=1"
                req2 = urllib.request.Request(all_api, headers=headers)
                with urllib.request.urlopen(req2, timeout=12) as resp2:
                    arr = json.loads(resp2.read().decode("utf-8"))
                    data = arr[0] if isinstance(arr, list) and arr else {}

            tag = str(data.get("tag_name") or "").strip()
            pub_str = str(data.get("published_at") or data.get("created_at") or "").strip()
            page_url = str(data.get("html_url") or GITHUB_RELEASES_URL)
            notes = str(data.get("body") or "")

            inst_url = ""
            asset_upd = ""
            for asset in data.get("assets", []):
                name = str(asset.get("name") or "").lower()
                if name.endswith(".exe") and "setup" in name:
                    inst_url = str(asset.get("browser_download_url") or "")
                    asset_upd = str(asset.get("updated_at") or "")
                    break
            if asset_upd:
                pub_str = asset_upd

            remote_ver = _parse_ver_tuple(tag)
            local_ver = _parse_ver_tuple(LOCAL_VERSION)

            has_update = False
            if remote_ver > local_ver:
                has_update = True
            elif remote_ver == local_ver and pub_str:
                has_update = (_parse_iso_utc(pub_str) - _get_local_build_time()).total_seconds() > 600

            self.finished_check.emit(has_update, tag, pub_str, inst_url, notes or page_url)
        except Exception as exc:
            self.finished_check.emit(False, "", "", "", str(exc))

class DownloadInstallerWorker(QThread):
    progress = pyqtSignal(int)
    finished_dl = pyqtSignal(bool, str)

    def __init__(self, url: str, dest_path: str):
        super().__init__()
        self.url = url
        self.dest_path = dest_path
        self._cancelled = False

    def cancel(self):
        self._cancelled = True

    def run(self):
        try:
            req = urllib.request.Request(self.url, headers={"User-Agent": "NowPiano-Updater/3.2"})
            with urllib.request.urlopen(req, timeout=60) as resp:
                total = int(resp.headers.get("Content-Length") or 0)
                downloaded = 0
                with open(self.dest_path, "wb") as f:
                    while True:
                        if self._cancelled:
                            self.finished_dl.emit(False, "Cancelled")
                            return
                        chunk = resp.read(262144)
                        if not chunk:
                            break
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total > 0:
                            self.progress.emit(min(100, int(downloaded * 100 / total)))
            self.finished_dl.emit(True, self.dest_path)
        except Exception as exc:
            self.finished_dl.emit(False, str(exc))

def check_for_updates(parent=None, manual: bool = False):
    if not manual:
        return
    worker = UpdateCheckWorker(parent)

    def on_checked(has_update: bool, tag: str, pub_str: str, inst_url: str, notes: str):
        if has_update:
            msg = QMessageBox(parent)
            msg.setIcon(QMessageBox.Icon.Information)
            msg.setWindowTitle(tr("update_title"))
            msg.setText(f"{tr('update_available')}: {tag}")
            if notes and not notes.startswith("http"):
                msg.setDetailedText(notes[:1500])
            btn_now = msg.addButton(tr("update_now"), QMessageBox.ButtonRole.AcceptRole)
            msg.addButton(tr("update_later"), QMessageBox.ButtonRole.RejectRole)
            msg.exec()

            if msg.clickedButton() == btn_now:
                if inst_url:
                    dl_dir = os.path.join(os.path.expanduser("~"), "Downloads")
                    os.makedirs(dl_dir, exist_ok=True)
                    dest = os.path.join(dl_dir, os.path.basename(inst_url))
                    dlg = QProgressDialog(f"Downloading {os.path.basename(inst_url)}...", "Cancel", 0, 100, parent)
                    dlg.setWindowTitle(tr("update_title"))
                    dlg.setWindowModality(Qt.WindowModality.WindowModal)
                    dlg.setMinimumDuration(0)
                    dlg.show()

                    dl_w = DownloadInstallerWorker(inst_url, dest)
                    dlg.canceled.connect(dl_w.cancel)
                    dl_w.progress.connect(dlg.setValue)

                    def on_dl_done(ok: bool, info: str):
                        dlg.close()
                        if ok and os.path.exists(info):
                            _launch_clean_reinstall(info)
                            QApplication.quit()
                        elif info != "Cancelled":
                            webbrowser.open(inst_url)

                    dl_w.finished_dl.connect(on_dl_done)
                    dl_w.start()
                    parent._upd_dl_worker = dl_w
                else:
                    webbrowser.open(GITHUB_RELEASES_URL)
        else:
            if tag:
                local_str = _get_local_build_time().strftime("%Y-%m-%d %H:%M UTC")
                QMessageBox.information(parent, tr("update_title"), f"{tr('update_latest')} ({tag})\n[{local_str}]")
            else:
                QMessageBox.warning(parent, tr("update_title"), f"{tr('update_error')}\n{notes}")

    worker.finished_check.connect(on_checked)
    worker.start()
    parent._upd_worker = worker
