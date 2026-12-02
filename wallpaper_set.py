import os
import platform
import subprocess

def set_wallpaper(path):
    system = platform.system()

    if system == "Windows":
        import ctypes
        ctypes.windll.user32.SystemParametersInfoW(20, 0, path, 3)
    elif system == "Darwin":
        script = f'tell application "System Events" to tell every desktop to set picture to "{path}"'
        subprocess.run(["osascript", "-e", script])
    else:
        desktop = os.getenv("XDG_CURRENT_DESKTOP", "").lower()
        if "kde" in desktop:
            subprocess.run(["plasma-apply-wallpaperimage", path])
        elif "gnome" in desktop:
            uri = f"file://{path}"
            subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-uri", uri])
            subprocess.run(["gsettings", "set", "org.gnome.desktop.background", "picture-uri-dark", uri])
        else:
            print(f"don't know how to set the wallpaper on '{desktop}', image is at {path}")