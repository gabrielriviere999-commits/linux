#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import sys
import time
import shutil
import subprocess

# ==================================================
# PARAMÈTRES
# ==================================================
MAX_WIDTH = 25
BAR_CHAR = "."
BG_CHAR = " "
SEP = " "

# Normaliser les valeurs sur la largeur maximale
NORMALIZE = True

# Mode :
# 0 = Données vers diagramme
# 1 = Diagramme vers données
MODE = 0

# ==================================================
# FORMATAGE DES VALEURS
# ==================================================
def formater_valeur(valeur):
    if valeur == int(valeur):
        return str(int(valeur))
    return str(valeur)

# ==================================================
# CRÉATION DU DIAGRAMME
# ==================================================
def creer_diagramme(texte, max_width, bar_char, bg_char, sep, normalize):
    if texte is None:
        return ""
    lignes = texte.splitlines()
    labels = []
    valeurs = []
    max_val = 0.0
    for ligne in lignes:
        ligne = ligne.strip()
        if not ligne:
            continue
        index = ligne.find(";")
        if index >= 0:
            label = ligne[:index].strip()
            valeur_texte = ligne[index + 1:].strip()
        else:
            label = ligne.strip()
            valeur_texte = "0"
        try:
            valeur = float(valeur_texte.replace(",", "."))
        except Exception:
            valeur = 0.0
        labels.append(label)
        valeurs.append(valeur)
        if valeur > max_val:
            max_val = valeur
    if not labels:
        return ""
    largeur_label = max(len(label) for label in labels)
    resultat = []
    for i in range(len(labels)):
        valeur = valeurs[i]
        if normalize:
            largeur = (
                int(round((valeur / max_val) * max_width))
                if max_val > 0 else 0
            )
        else:
            largeur = int(round(valeur))
        largeur = max(0, min(largeur, max_width))
        ligne = labels[i].ljust(largeur_label)
        if largeur_label > 0:
            ligne += sep
        ligne += bar_char * largeur
        ligne += bg_char * (max_width - largeur)
        ligne += " " + formater_valeur(valeur)
        resultat.append(ligne)
    return "\n".join(resultat)

# ==================================================
# CONVERSION DU DIAGRAMME EN DONNÉES
# ==================================================
def convertir_en_donnees(texte, sep):
    resultat = []
    valeur_fin = re.compile(r"(-?\d+(?:\.\d+)?)\s*$")
    for ligne_brute in texte.splitlines():
        ligne = ligne_brute.strip()
        if not ligne:
            continue
        matcher = valeur_fin.search(ligne)
        if not matcher:
            continue
        valeur = matcher.group(1)
        avant_valeur = ligne[:matcher.start()].strip()
        label = ""
        if sep:
            index = avant_valeur.find(sep)
        else:
            index = -1
        if index >= 0:
            label = avant_valeur[:index].strip()
        else:
            # Méthode de secours
            fin_label = len(avant_valeur)
            for i, caractere in enumerate(avant_valeur):
                if caractere in "#-+=*":
                    fin_label = i
                    break
            label = avant_valeur[:fin_label].strip()
        if label.endswith(":") or label.endswith("|"):
            label = label[:-1].strip()
        resultat.append(label + ";" + valeur)
    return "\n".join(resultat)

# ==================================================
# PRESSE-PAPIERS : WINDOWS / MACOS / LINUX
# ==================================================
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
            user32.GetClipboardData.argtypes = [wintypes.UINT]
            user32.GetClipboardData.restype = wintypes.HANDLE
            kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalUnlock.restype = wintypes.BOOL
            for i in range(10):
                if user32.OpenClipboard(None):
                    break
                time.sleep(0.05)
            else:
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

    # Linux : X11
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
            user32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
            user32.SetClipboardData.restype = wintypes.HANDLE
            kernel32.GlobalAlloc.argtypes = [wintypes.UINT, ctypes.c_size_t]
            kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
            kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalUnlock.restype = wintypes.BOOL
            kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalFree.restype = wintypes.HGLOBAL
            donnees = (texte + "\0").encode("utf-16-le")
            for i in range(10):
                if user32.OpenClipboard(None):
                    break
                time.sleep(0.05)
            else:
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

    # Linux : X11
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
            return False
    return False

# ==================================================
# CONVERSION PRINCIPALE
# ==================================================
def convertir(texte):
    if MODE == 1:
        return convertir_en_donnees(texte, SEP)
    return creer_diagramme(
        texte,
        MAX_WIDTH,
        BAR_CHAR,
        BG_CHAR,
        SEP,
        NORMALIZE
    )

# ==================================================
# PROGRAMME PRINCIPAL
# ==================================================
if __name__ == "__main__":
    texte = get_clipboard()
    if not texte.strip():
        print("Presse-papiers vide.")
        sys.exit(1)
    resultat = convertir(texte)
    if not resultat.strip():
        print("Aucune donnée exploitable.")
        sys.exit(1)
    if set_clipboard(resultat):
        print("Conversion terminée.")
        print(resultat)
    else:
        print("Impossible de copier le résultat.")
        print(resultat)