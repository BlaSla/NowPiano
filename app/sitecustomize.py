import os, sys
from pathlib import Path

_app_dir = Path(__file__).resolve().parent
_base_dir = _app_dir.parent
for _p in (str(_base_dir), str(_app_dir)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

try:
    import ui_themes
    ui_themes.hook_qmainwindow()
except Exception:
    pass

try:
    import v3_clear_btn
    v3_clear_btn.hook_clear_button()
except Exception:
    pass
