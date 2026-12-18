#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import csv
import io
import subprocess
import sys
import shutil

# ==================================================
# PARAMÈTRES
# ==================================================

sep = ';'

MAX_TABLE_WIDTH = 120

# Modèle :
# 0 = Classique
# 1 = Classique (en-tête)
# 2 = Pointillé
# 3 = Arrondi
# 4 = Ondulé
# 5 = CSV (tableau ASCII vers CSV)

MODELE_TABLEAU = 1

# Inverser les lignes et les colonnes
INVERSER_LIGNES_COLONNES = False

# ==================================================
# MODÈLES
# ==================================================

STYLES = [
    {
        "TL": "+", "TM": "+", "TR": "+",
        "ML": "+", "MM": "+", "MR": "+",
        "BL": "+", "BM": "+", "BR": "+",
        "V": "|", "H": "-", "H2": None
    },
    {
        "TL": "+", "TM": "+", "TR": "+",
        "ML": "+", "MM": "+", "MR": "+",
        "BL": "+", "BM": "+", "BR": "+",
        "V": "|", "H": "-", "H2": "="
    },
    {
        "TL": ".", "TM": ".", "TR": ".",
        "ML": ":", "MM": ":", "MR": ":",
        "BL": ":", "BM": ":", "BR": ":",
        "V": ":", "H": ".", "H2": None
    },
    {
        "TL": ".", "TM": ".", "TR": ".",
        "ML": ":", "MM": "+", "MR": ":",
        "BL": "'", "BM": "'", "BR": "'",
        "V": "|", "H": "-", "H2": None
    },
    {
        "TL": "¤", "TM": "¤", "TR": "¤",
        "ML": "¤", "MM": "¤", "MR": "¤",
        "BL": "¤", "BM": "¤", "BR": "¤",
        "V": "¦", "H": "~", "H2": None
    }
]

# ==================================================
# LECTURE CSV
# ==================================================
def lire_lignes_csv(texte, separateur):
    lignes = []
    for ligne in texte.splitlines():
        if len(separateur) == 1:
            lecteur = csv.reader([ligne], delimiter=separateur)
            try:
                cellules = next(lecteur)
            except Exception:
                cellules = [ligne]
        else:
            cellules = ligne.split(separateur)
        lignes.append(cellules)
    return lignes

# ==================================================
# RÉPÉTITION ET ALIGNEMENT
# ==================================================
def repeat(s, n):
    return s * n

def pad_right(s, n):
    return s + (" " * max(0, n - len(s)))

# ==================================================
# RETOUR À LA LIGNE AUTOMATIQUE
# ==================================================
def wrap_text(texte, largeur):
    if texte is None or texte == "":
        return [""]
    largeur = max(1, largeur)
    mots = texte.split(" ")
    lignes = []
    courant = ""
    for mot in mots:
        # Mot trop long
        if len(mot) > largeur:
            if courant:
                lignes.append(courant)
                courant = ""
            debut = 0
            while debut < len(mot):
                fin = min(debut + largeur, len(mot))
                morceau = mot[debut:fin]
                debut += largeur
                if debut >= len(mot):
                    courant = morceau
                else:
                    lignes.append(morceau)
            continue
        # Mot normal
        if not courant:
            courant = mot
        elif len(courant) + 1 + len(mot) <= largeur:
            courant += " " + mot
        else:
            lignes.append(courant)
            courant = mot
    if courant:
        lignes.append(courant)
    return lignes

# ==================================================
# CRÉATION DU TABLEAU ASCII
# ==================================================
def generer_tableau(rows, max_width, style):
    if not rows:
        return ""
    if style < 0 or style >= len(STYLES):
        style = 0
    caracteres = STYLES[style]
    TL = caracteres["TL"]
    TM = caracteres["TM"]
    TR = caracteres["TR"]
    ML = caracteres["ML"]
    MM = caracteres["MM"]
    MR = caracteres["MR"]
    BL = caracteres["BL"]
    BM = caracteres["BM"]
    BR = caracteres["BR"]
    V = caracteres["V"]
    H = caracteres["H"]
    H2 = caracteres["H2"]
    # Nombre de colonnes
    col_count = max(len(row) for row in rows)
    if col_count == 0:
        return ""
    # Largeurs naturelles
    widths = []
    for c in range(col_count):
        largeur = 0
        for row in rows:
            cellule = ""
            if c < len(row) and row[c] is not None:
                cellule = str(row[c])
            largeur = max(largeur, len(cellule))
        widths.append(largeur)
    # Largeur totale
    total_width = 1 + sum(w + 2 for w in widths)
    # Réduction proportionnelle
    if max_width > 0 and total_width > max_width:
        espace = max_width - (2 * col_count + 1)
        if espace < col_count:
            espace = col_count
        somme = sum(widths)
        for i in range(len(widths)):
            if somme == 0:
                widths[i] = 1
            else:
                widths[i] = (widths[i] * espace) // somme
                if widths[i] < 1:
                    widths[i] = 1
    resultat = []
    # Bordure supérieure
    ligne = TL
    for c in range(col_count):
        caractere = H2 if H2 is not None else H
        ligne += repeat(caractere, widths[c] + 2)
        ligne += TM if c < col_count - 1 else TR
    resultat.append(ligne)
    # Lignes du tableau
    for r in range(len(rows)):
        wrapped = []
        hauteur_max = 1
        for c in range(col_count):
            cellule = ""
            if c < len(rows[r]) and rows[r][c] is not None:
                cellule = str(rows[r][c])
            morceaux = wrap_text(cellule, widths[c])
            wrapped.append(morceaux)
            hauteur_max = max(hauteur_max, len(morceaux))
        # Contenu des cellules
        for h in range(hauteur_max):
            ligne = V
            for c in range(col_count):
                texte = ""
                if h < len(wrapped[c]):
                    texte = wrapped[c][h]
                ligne += " "
                ligne += pad_right(texte, widths[c])
                ligne += " "
                ligne += V
            resultat.append(ligne)
        # Bordure intermédiaire
        if r < len(rows) - 1:
            ligne = ML
            for c in range(col_count):
                caractere = H2 if r == 0 and H2 is not None else H
                ligne += repeat(caractere, widths[c] + 2)
                ligne += MM if c < col_count - 1 else MR
            resultat.append(ligne)
    # Bordure inférieure
    ligne = BL
    for c in range(col_count):
        caractere = H2 if len(rows) == 1 and H2 is not None else H
        ligne += repeat(caractere, widths[c] + 2)
        ligne += BM if c < col_count - 1 else BR
    resultat.append(ligne)
    return "\n".join(resultat) + "\n"

# ==================================================
# PARSER TABLEAU ASCII
# ==================================================
def parser_tableau_ascii(texte):
    lignes = texte.splitlines()
    rows = []
    current_row = None
    for ligne in lignes:
        if not ligne:
            continue
        premier = ligne[0]
        # Ignorer les lignes commençant par une lettre
        # ou un chiffre
        if premier.isascii() and premier.isalnum():
            continue
        # Ligne de bordure
        if not any(c.isascii() and c.isalnum() for c in ligne):
            if current_row is not None:
                rows.append(current_row)
                current_row = None
            continue
        # Ligne contenant les cellules
        parties = ligne.split(premier)
        cellules = [
            partie.strip()
            for partie in parties[1:-1]
        ]
        if current_row is None:
            current_row = cellules
        else:
            # Concaténer les lignes coupées
            for c in range(len(cellules)):
                if cellules[c] and c < len(current_row):
                    current_row[c] += " " + cellules[c]
    if current_row is not None:
        rows.append(current_row)
    return rows

def detecter_style_tableau_ascii(texte):
    lignes = [ligne.strip() for ligne in texte.splitlines() if ligne.strip()]
    if not lignes:
        return None
    premiere = lignes[0]
    # Modèle ondulé
    if premiere.startswith("¤"):
        return 4
    # Modèle classique
    if premiere.startswith("+"):
        if "=" in premiere:
            return 1
        return 0
    # Modèles pointillé et arrondi
    if premiere.startswith("."):
        for ligne in lignes:
            if "'" in ligne:
                return 3
        for ligne in lignes:
            if "+" in ligne:
                return 3
        return 2
    return None

# ==================================================
# CONVERSION DES CELLULES EN CSV
# ==================================================
def convertir_en_csv(rows, separateur):
    resultat = []
    for row in rows:
        longueur = len(row)
        # Supprimer les colonnes vides à droite
        while longueur > 0 and row[longueur - 1].strip() == "":
            longueur -= 1
        nouvelle_ligne = row[:longueur]
        # Supprimer les lignes entièrement vides
        garder = any(
            cellule.strip() != ""
            for cellule in nouvelle_ligne
        )
        if garder:
            resultat.append(nouvelle_ligne)
    lignes_csv = []
    for row in resultat:
        lignes_csv.append(separateur.join(row))
    return "\n".join(lignes_csv)

# ==================================================
# TRANSPOSITION DU TABLEAU
# ==================================================
def transposer_tableau(rows):
    if not rows:
        return []
    # Nombre maximal de colonnes
    colonnes = max(len(row) for row in rows)
    resultat = []
    for c in range(colonnes):
        nouvelle_ligne = []
        for r in range(len(rows)):
            if c < len(rows[r]):
                nouvelle_ligne.append(rows[r][c])
            else:
                nouvelle_ligne.append("")
        resultat.append(nouvelle_ligne)
    return resultat


# ==================================================
# CONVERSION PRINCIPALE
# ==================================================
def convertir(texte, separateur, largeur, style):
    # Mode inversion : détecter automatiquement le format d'origine
    if INVERSER_LIGNES_COLONNES:
        style_detecte = detecter_style_tableau_ascii(texte)
        # Le contenu d'origine est un tableau ASCII
        if style_detecte is not None:
            rows = parser_tableau_ascii(texte)
            if not rows:
                return "Aucune donnée à inverser."
            rows = transposer_tableau(rows)
            # Reconstruire avec le modèle d'origine
            return generer_tableau(rows, largeur, style_detecte)
        # Le contenu d'origine est du CSV
        else:
            rows = lire_lignes_csv(texte, separateur)
            if not rows:
                return "Aucune donnée à inverser."
            rows = transposer_tableau(rows)
            return convertir_en_csv(rows, separateur)
    # Mode normal : comportement d'origine
    if style == 5:
        rows = parser_tableau_ascii(texte)
        if not rows:
            return "Aucune donnée à convertir en CSV."
        return convertir_en_csv(rows, separateur)
    rows = lire_lignes_csv(texte, separateur)
    return generer_tableau(rows, largeur, style)


# ==================================================
# PRESSE-PAPIERS (WINDOWS / MACOS / LINUX)
# ==================================================
import os
import time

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
            # Attendre si le presse-papiers est occupé
            ouvert = False
            for i in range(10):
                if user32.OpenClipboard(None):
                    ouvert = True
                    break
                time.sleep(0.05)
            if not ouvert:
                return ""
            try:
                # Texte Unicode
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
            return resultat.stdout.decode("utf-8", errors="replace")
        except Exception:
            return ""

    # Linux : Wayland
    if shutil.which("wl-paste"):
        try:
            resultat = subprocess.run(
                ["wl-paste"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            return resultat.stdout.decode("utf-8", errors="replace")
        except Exception:
            return ""

    # Linux : X11
    if shutil.which("xclip"):
        try:
            resultat = subprocess.run(
                ["xclip", "-selection", "clipboard", "-o"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE
            )
            return resultat.stdout.decode("utf-8", errors="replace")
        except Exception:
            return ""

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
                wintypes.UINT,
                wintypes.HANDLE
            ]
            user32.SetClipboardData.restype = wintypes.HANDLE
            kernel32.GlobalAlloc.argtypes = [
                wintypes.UINT,
                ctypes.c_size_t
            ]
            kernel32.GlobalAlloc.restype = wintypes.HGLOBAL
            kernel32.GlobalLock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalLock.restype = ctypes.c_void_p
            kernel32.GlobalUnlock.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalUnlock.restype = wintypes.BOOL
            kernel32.GlobalFree.argtypes = [wintypes.HGLOBAL]
            kernel32.GlobalFree.restype = wintypes.HGLOBAL
            donnees = (texte + "\0").encode("utf-16-le")
            # Ouvrir le presse-papiers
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
                # Allouer la mémoire Windows
                handle = kernel32.GlobalAlloc(0x0002, len(donnees))
                if not handle:
                    return False
                adresse = kernel32.GlobalLock(handle)
                if not adresse:
                    return False
                ctypes.memmove(adresse, donnees, len(donnees))
                kernel32.GlobalUnlock(handle)
                # Transférer la mémoire au presse-papiers
                if not user32.SetClipboardData(13, handle):
                    return False
                # Windows possède maintenant la mémoire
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
            return resultat.returncode == 0
        except Exception:
            return False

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
            return processus.returncode == 0
        except Exception:
            return False

    return False

# ==================================================
# PROGRAMME PRINCIPAL
# ==================================================
if __name__ == "__main__":
    texte = get_clipboard()
    if not texte.strip():
        print("Presse-papiers vide.")
        sys.exit(1)
    if not sep:
        print("Le séparateur est vide.")
        sys.exit(1)
    resultat = convertir(
        texte,
        sep,
        MAX_TABLE_WIDTH,
        MODELE_TABLEAU
    )
    if set_clipboard(resultat):
        print("Conversion terminée.")
        print(resultat)
    else:
        print("Impossible de copier le résultat.")
        print(resultat)
