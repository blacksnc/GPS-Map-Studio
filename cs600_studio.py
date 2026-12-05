"""
Dedicated entry point for Coospo CS600 offline map generation.
"""

import os
import sys
import tkinter as tk

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from core.devices.cs600 import CS600DeviceProfile
from i18n import select_language_launcher
from ui.app_window import GPSMapStudioApp


def main() -> None:
    cfg_file = os.path.join(BASE_DIR, "gps_map_studio_settings.json")
    selected_lang = select_language_launcher(cfg_file)
    if selected_lang:
        app_root = tk.Tk()
        GPSMapStudioApp(
            app_root,
            profile=CS600DeviceProfile(),
            lang=selected_lang,
            config_path=cfg_file,
            base_dir=BASE_DIR,
        )
        app_root.mainloop()


if __name__ == "__main__":
    main()