#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import os
import re
import ast

# ==================================================
# SCRIPT CIBLE
# ==================================================
SCRIPT_CIBLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "diagramme-batons.py")

# ==================================================
# PARAMÈTRES DISPONIBLES
# ==================================================
PARAMETRES = [
    "MAX_WIDTH",
    "BAR_CHAR",
    "BG_CHAR",
    "SEP",
    "NORMALIZE",
    "MODE"
]

# ==================================================
# LECTURE DES PARAMÈTRES
# ==================================================
def lire_parametre(nom):
    with open(SCRIPT_CIBLE, "r", encoding="utf-8") as fichier:
        contenu = fichier.read()
    motif = r"(?m)^" + re.escape(nom) + r"\s*=\s*(.+)$"
    resultat = re.search(motif, contenu)
    if not resultat:
        return None
    try:
        return ast.literal_eval(resultat.group(1).strip())
    except Exception:
        return resultat.group(1).strip()

# ==================================================
# MODIFICATION DES PARAMÈTRES
# ==================================================
def modifier_parametre(nom, valeur):
    with open(SCRIPT_CIBLE, "r", encoding="utf-8") as fichier:
        contenu = fichier.read()
    motif = r"(?m)^" + re.escape(nom) + r"\s*=.*$"
    nouvelle_ligne = nom + " = " + repr(valeur)
    nouveau_contenu, nombre = re.subn(
        motif,
        lambda m: nouvelle_ligne,
        contenu,
        count=1
    )
    if nombre == 0:
        print("Paramètre introuvable :", nom)
        return False
    with open(SCRIPT_CIBLE, "w", encoding="utf-8") as fichier:
        fichier.write(nouveau_contenu)
    return True

# ==================================================
# AFFICHAGE DES PARAMÈTRES
# ==================================================
def afficher_parametres():
    print()
    print("========== PARAMETRES ACTUELS ==========")
    print(
        "1. Largeur maximale     :",
        lire_parametre("MAX_WIDTH")
    )
    print(
        "2. Caractère des barres :",
        repr(lire_parametre("BAR_CHAR"))
    )
    print(
        "3. Caractère de fond    :",
        repr(lire_parametre("BG_CHAR"))
    )
    print(
        "4. Séparateur           :",
        repr(lire_parametre("SEP"))
    )
    print(
        "5. Normalisation        :",
        lire_parametre("NORMALIZE")
    )
    mode = lire_parametre("MODE")
    if mode == 0:
        nom_mode = "Données vers diagramme"
    elif mode == 1:
        nom_mode = "Diagramme vers données"
    else:
        nom_mode = "Inconnu"
    print("6. Mode                 :", nom_mode, "(%s)" % mode)
    print("========================================")
    print()

# ==================================================
# MENU
# ==================================================
def menu():
    while True:
        afficher_parametres()
        print("1. Modifier la largeur maximale")
        print("2. Modifier le caractère des barres")
        print("3. Modifier le caractère de fond")
        print("4. Modifier le séparateur")
        print("5. Activer / désactiver la normalisation")
        print("6. Changer le mode de conversion")
        print("0. Quitter")
        choix = input("\nVotre choix : ").strip()
        # Quitter
        if choix == "0":
            print("\nFermeture du configurateur.")
            break
        # Largeur maximale
        elif choix == "1":
            try:
                valeur = int(
                    input("Nouvelle largeur (minimum 1) : ")
                )
                if valeur >= 1:
                    if modifier_parametre("MAX_WIDTH", valeur):
                        print("Largeur modifiée.")
                else:
                    print("La largeur doit être supérieure à zéro.")
            except ValueError:
                print("Valeur incorrecte.")
        # Caractère des barres
        elif choix == "2":
            valeur = input("Nouveau caractère de remplissage : ")
            if valeur:
                if modifier_parametre("BAR_CHAR", valeur[0]):
                    print("Caractère des barres modifié.")
            else:
                print("Le caractère ne peut pas être vide.")
        # Caractère de fond
        elif choix == "3":
            valeur = input(
                "Nouveau caractère de fond (Entrée = espace) : "
            )
            if not valeur:
                valeur = " "
            if modifier_parametre("BG_CHAR", valeur[0]):
                print("Caractère de fond modifié.")
        # Séparateur
        elif choix == "4":
            valeur = input("Nouveau séparateur : ")
            if valeur:
                if modifier_parametre("SEP", valeur):
                    print("Séparateur modifié.")
            else:
                print("Le séparateur ne peut pas être vide.")
        # Normalisation
        elif choix == "5":
            valeur = lire_parametre("NORMALIZE")
            nouvelle_valeur = not bool(valeur)
            if modifier_parametre("NORMALIZE", nouvelle_valeur):
                print("Normalisation :", nouvelle_valeur)
        # Mode de conversion
        elif choix == "6":
            valeur = lire_parametre("MODE")
            nouvelle_valeur = 1 if valeur == 0 else 0
            if modifier_parametre("MODE", nouvelle_valeur):
                if nouvelle_valeur == 0:
                    print("Mode : Données vers diagramme.")
                else:
                    print("Mode : Diagramme vers données.")
            else:
                print("Impossible de modifier le mode.")
        else:
            print("Choix incorrect.")

# ==================================================
# PROGRAMME PRINCIPAL
# ==================================================
if __name__ == "__main__":
    if not os.path.isfile(SCRIPT_CIBLE):
        print("Script introuvable :", SCRIPT_CIBLE)
        input("\nAppuyez sur Entrée pour quitter...")
    else:
        menu()