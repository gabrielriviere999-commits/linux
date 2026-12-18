#!/usr/bin/env python3
import subprocess
import shutil
import sys

# ==================================================
# PRESSE-PAPIERS (WINDOWS / MACOS / LINUX)
# ==================================================
import os
import sys
import time
import subprocess
import shutil

def get_clipboard():
    # Windows
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

            user32.OpenClipboard.argtypes = [wintypes.HWND]
            user32.OpenClipboard.restype = wintypes.BOOL
            user32.CloseClipboard.restype = wintypes.BOOL
            user32.GetClipboardData.argtypes = [wintypes.UINT]
            user32.GetClipboardData.restype = wintypes.HANDLE
            kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalUnlock.restype = wintypes.BOOL

            ouvert = False
            for i in range(10):
                if user32.OpenClipboard(None):
                    ouvert = True
                    break
                time.sleep(0.05)

            if not ouvert:
                return ""

            try:
                handle = user32.GetClipboardData(13)
                if not handle:
                    return ""
                adresse = kernel32.GlobalLock(handle)
                if not adresse:
                    return ""
                try:
                    return ctypes.wstring_at(adresse)
                finally:
                    kernel32.GlobalUnlock(handle)
            finally:
                user32.CloseClipboard()

        except Exception as e:
            print("Erreur lecture Windows :", str(e))
            return ""

    # macOS
    if sys.platform == "darwin":
        try:
            resultat = subprocess.run(
                ["pbpaste"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            if resultat.returncode == 0:
                return resultat.stdout.decode("utf-8", errors="replace")
        except Exception:
            pass
        return ""

    # Linux : Wayland
    if shutil.which("wl-paste"):
        try:
            resultat = subprocess.run(
                ["wl-paste"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            if resultat.returncode == 0:
                return resultat.stdout.decode("utf-8", errors="replace")
        except Exception:
            pass

    # Linux : X11 (repli)
    if shutil.which("xclip"):
        try:
            resultat = subprocess.run(
                ["xclip", "-selection", "clipboard", "-o"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            if resultat.returncode == 0:
                return resultat.stdout.decode("utf-8", errors="replace")
        except Exception:
            pass

    print("Aucun outil presse-papiers fonctionnel trouvé.")
    return ""

def set_clipboard(texte):
    # Windows
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.WinDLL("user32", use_last_error=True)
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

            user32.OpenClipboard.argtypes = [wintypes.HWND]
            user32.OpenClipboard.restype = wintypes.BOOL
            user32.EmptyClipboard.restype = wintypes.BOOL
            user32.CloseClipboard.restype = wintypes.BOOL
            user32.SetClipboardData.argtypes = [
                wintypes.UINT, wintypes.HANDLE
            ]
            user32.SetClipboardData.restype = wintypes.HANDLE

            kernel32.GlobalAlloc.argtypes = [
                wintypes.UINT, ctypes.c_size_t
            ]
            kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
            kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalUnlock.restype = wintypes.BOOL
            kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalFree.restype = wintypes.HGLOBAL

            donnees = (texte + "\0").encode("utf-16-le")

            ouvert = False
            for i in range(10):
                if user32.OpenClipboard(None):
                    ouvert = True
                    break
                time.sleep(0.05)

            if not ouvert:
                return False

            handle = None
            try:
                if not user32.EmptyClipboard():
                    return False

                handle = kernel32.GlobalAlloc(0x0002, len(donnees))
                if not handle:
                    return False

                adresse = kernel32.GlobalLock(handle)
                if not adresse:
                    return False

                ctypes.memmove(adresse, donnees, len(donnees))
                kernel32.GlobalUnlock(handle)

                if not user32.SetClipboardData(13, handle):
                    return False

                handle = None
                return True

            finally:
                if handle:
                    kernel32.GlobalFree(handle)
                user32.CloseClipboard()

        except Exception as e:
            print("Erreur écriture Windows :", str(e))
            return False

    # macOS
    if sys.platform == "darwin":
        try:
            processus = subprocess.Popen(
                ["pbcopy"],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            processus.communicate(texte.encode("utf-8"))
            return processus.returncode == 0
        except Exception:
            return False

    # Linux : Wayland
    if shutil.which("wl-copy"):
        try:
            resultat = subprocess.run(
                ["wl-copy"],
                input=texte.encode("utf-8"),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            if resultat.returncode == 0:
                return True
        except Exception:
            pass

    # Linux : X11 (repli)
    if shutil.which("xclip"):
        try:
            processus = subprocess.Popen(
                ["xclip", "-selection", "clipboard"],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL
            )
            processus.communicate(texte.encode("utf-8"))
            return True
        except Exception:
            pass

    print("Aucun outil presse-papiers fonctionnel trouvé.")
    return False

texte = get_clipboard()

if not texte.strip():
    print("⚠️ Presse-papier vide.")
    sys.exit(1)

if set_clipboard(texte.lower()):
    print("✅ Texte en minuscules.")
else:
    print("❌ Impossible de modifier le presse-papiers.")