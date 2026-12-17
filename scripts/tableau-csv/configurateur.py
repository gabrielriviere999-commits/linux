#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import re
import ast

# Nom du premier script
SCRIPT_CIBLE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tableau-csv.py")

MODELES = [
    "Classique",
    "Classique (en-tête)",
    "Pointillé",
    "Arrondi",
    "Ondulé",
    "CSV"
]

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


def afficher_parametres():
    print()
    print("========== PARAMETRES ACTUELS ==========")
    print("1. Séparateur CSV       :", repr(lire_parametre("sep")))
    print("2. Largeur maximale     :", lire_parametre("MAX_TABLE_WIDTH"))
    modele = lire_parametre("MODELE_TABLEAU")
    if isinstance(modele, int) and 0 <= modele < len(MODELES):
        nom_modele = MODELES[modele]
    else:
        nom_modele = "Inconnu"
    print("3. Modèle               :", nom_modele, "(%s)" % modele)
    inversion = lire_parametre("INVERSER_LIGNES_COLONNES")
    print("4. Inversion            :", inversion)
    print("========================================")
    print()


def menu():
    while True:
        afficher_parametres()
        print("1. Modifier le séparateur CSV")
        print("2. Modifier la largeur maximale")
        print("3. Modifier le modèle")
        print("4. Activer / désactiver l'inversion")
        print("0. Quitter")
        choix = input("\nVotre choix : ").strip()
        if choix == "0":
            print("\nFermeture du configurateur.")
            break
        elif choix == "1":
            valeur = input("Nouveau séparateur : ")
            if valeur:
                if modifier_parametre("sep", valeur):
                    print("Séparateur modifié.")
            else:
                print("Le séparateur ne peut pas être vide.")
        elif choix == "2":
            try:
                valeur = int(input("Nouvelle largeur (0 = illimitée) : "))
                if valeur >= 0:
                    modifier_parametre("MAX_TABLE_WIDTH", valeur)
                    print("Largeur modifiée.")
                else:
                    print("La largeur doit être positive.")
            except ValueError:
                print("Valeur incorrecte.")
        elif choix == "3":
            print("\nModèles disponibles :")
            for i, nom in enumerate(MODELES):
                print(str(i) + ". " + nom)
            try:
                valeur = int(input("\nChoisir un modèle : "))
                if 0 <= valeur < len(MODELES):
                    modifier_parametre("MODELE_TABLEAU", valeur)
                    print("Modèle modifié.")
                else:
                    print("Modèle inexistant.")
            except ValueError:
                print("Valeur incorrecte.")
        elif choix == "4":
            valeur = lire_parametre("INVERSER_LIGNES_COLONNES")
            nouvelle_valeur = not bool(valeur)
            modifier_parametre(
                "INVERSER_LIGNES_COLONNES",
                nouvelle_valeur
            )
            print("Inversion :", nouvelle_valeur)
        else:
            print("Choix incorrect.")

if __name__ == "__main__":
    if not os.path.isfile(SCRIPT_CIBLE):
        print("Script introuvable :", SCRIPT_CIBLE)
        input("\nAppuyez sur Entrée pour quitter...")
    else:
        menu()
