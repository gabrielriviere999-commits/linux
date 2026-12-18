# Scripts
Infos sur les scripts qui utilisent le presse-papiers :
```
+===============+================+================+
| Système       | Lecture        | Écriture       |
+===============+================+================+
| Windows       | CF_UNICODETEXT | CF_UNICODETEXT |
+---------------+----------------+----------------+
| macOS         | pbpaste        | pbcopy         |
+---------------+----------------+----------------+
| Linux Wayland | wl-paste       | wl-copy        |
+---------------+----------------+----------------+
| Linux X11     | xclip          | xclip          |
+---------------+----------------+----------------+
```

## Changeurs de casse
Script qui met le texte en minuscule, MAJUSCULE ou iNVERSE la casse.

- Prend le texte du presse-papiers, le transforme et copie le résultat dans le presse-papiers.

[Télécharger minuscule.py](scripts/changeurs-casse/minuscule.py) |
[Télécharger majuscule.py](scripts/changeurs-casse/majuscule.py) |
[Télécharger inverser-casse.py](scripts/changeurs-casse/inverser-casse.py)


## Tableau CSV
Script qui permet de faire des tableaux comme ceux générés par MySQL par exemple.

Fonctionnalités :
- Prend le texte du presse-papiers, le transforme et copie le résultat dans le presse-papiers.
- Séparateur CSV
- Largeur maximale : les mots passent à la ligne dans les cellles pour rester dans la limite de largeur, mettre 0 pour désactiver.
- Modèle : différents styles de bordures et aussi l'option pour transformer le tableau en CSV.
- Inversion : échanger les lignes et colonnes du tableau (garde le format du texte copié)
Vous devez utiliser une police régulière dans l'application concernée comme monospace ou mono... ou regular... pour que le tableau soit affiché sans décalages lors de la lecture.

[Télécharger tableau-csv.py](scripts/tableau-csv/tableau-csv.py) |
[Télécharger configurateur.py](scripts/tableau-csv/configurateur.py)


## Diagramme en bâtons
Script qui permet de faire un diagramme en bâtons.

Données :
```
A;3
B;7
C;5
D;10
```
Diagramme en bâtons :
```
A ........                  3
B ..................        7
C ............              5
D ......................... 10
```

Vous devez utiliser une police régulière dans l'application concernée comme monospace ou mono... ou regular... pour que le diagramme soit affiché sans décalages lors de la lecture.

[Télécharger diagramme-batons.py](scripts/diagramme-batons/diagramme-batons.py) |
[Télécharger configurateur.py](scripts/diagramme-batons/configurateur.py)


## Opacité fenêtre
Permet de rendre une fenetre transparente ou opaque sous Linux (Fonctionne aussi bien sur XFCE, GNOME, KDE et la plupart des environnements X11).

- Ouvrir le terminal dans le dossier contenant les scripts
- chmod +x transparence20.sh
- chmod +x opaque.sh

[Télécharger opaque.sh](scripts/opacite-fenetre/opaque.sh) |
[Télécharger transparence20.sh](scripts/opacite-fenetre/transparence20.sh)


## Change rotation
Pour changer la rotation d'écran tout en gardant les bonnes positions pour l'écran tactile sur XFCE : (GNOME ou KDE n'ont pas besoin de ces scripts, aller dans les paramètres suffit.)

Avant de l'éxécuter, il faut trouver le nom du SCREEN et TOUCH.
- Trouver le nom de l'écran (SCREEN) :
- xrandr --query
- Vous verrez une ligne comme eDP-1 connected ...
- Quelques exemples : eDP-1, eDP-0, eDP, LVDS-1, LVDS

- Trouver le nom du/des périphérique(s) tactile(s) (TOUCH) :
- xinput list
- Vous devez repérer votre écran tactile, parfois dans Virtual core pointer
- Exemple : ELAN9009:00 04F3:2EC1

- Pour exécuter les scripts :
- Ouvrir le terminal dans le dossier contenant les scripts
- chmod +x rotate-*.sh
- Vous pouvez ajouter les fichiers à votre barre d'outils ou raccourcis clavier.
- Lors de la déconnexion/arrêt/redémarrage, tout redevient à la normale.

[Télécharger rotate-inverted.sh](scripts/change-rotation/rotate-inverted.sh) |
[Télécharger rotate-left.sh](scripts/change-rotation/rotate-left.sh) |
[Télécharger rotate-normal.sh](scripts/change-rotation/rotate-normal.sh) |
[Télécharger rotate-right.sh](scripts/change-rotation/rotate-right.sh)


## Coller tapper clipboard (Linux)
Pour coller du texte dans une VM par exemple, il faut le coller en utilisant une méthode de frappe simulée.
- Installer xdotool
- Installer xclip ou xsel
- Créer un fichier coller-tapper-clipboard.sh

- Ouvrir un terminal :
- chmod +x coller-tapper-clipboard.sh

- On peut ajouter ce fichier à la barre des tâches et/ou un raccourci clavier.
- Il faut copier le texte voulu dans le presse papier, puis exécuter le fichier et enfin cliquer dans la VM et le texte est tappé automatiquement.
- Si vous attendez 5 secondes après avoir exécuté le script mais sans avoir cliqué dans la fenêtre, vous quittez le script.

Note : vers certaines VM comme Windows ou des linux sans interface graphique, (n'utilisant pas X11),des caractères comme < et > peuvent poser problèmes, il faut les remplacer par d'autres caractères (ex : GGG et DDD) avant de copier, puis après avoir collé il faut les remplacer par les caractères voulus (< et >).

xfce4-popup-clipman est la commande pour ouvrir le menu du presse papiers (clipman), vous pouvez l'associer à un raccourci clavier comme Win + V.

[Télécharger coller-tapper-clipboard.sh](scripts/coller-tapper-clipboard.sh)


## OCR Batch
Convertisseur PDF en PDF à texte (OCR) en utilisant le moteur Tesseract via OCRmyPDF, sans interface graphique.

- sudo apt update
- sudo apt install ocrmypdf tesseract-ocr tesseract-ocr-fra
- ocrmypdf : outil principal pour appliquer l'OCR
- tesseract-ocr : moteur de reconnaissance optique
- tesseract-ocr-fra : langue française pour Tesseract

Fonctionnement
1. Le script vérifie et crée les dossiers nécessaires.
2. Il parcourt tous les fichiers .pdf dans pdf_input.
3. Pour chaque fichier, il applique l'OCR avec les options suivantes :
- --force-ocr : force l'OCR même si le PDF contient déjà du texte
- --rotate-pages : corrige l'orientation des pages
- --deskew : redresse les pages inclinées
- -l fra : utilise la langue française
4. Les fichiers convertis sont enregistrés dans pdf_output

Utilisation
1. Place tes fichiers PDF dans pdf_input
2. Rends-le script exécutable :
chmod +x ocr-batch.sh
3. Lance-le :
./ocr-batch.sh

Résultat
- Tu obtiendras dans pdf_output des fichiers PDF avec une couche texte OCR, consultables et
sélectionnables, tu peux ajouter ton script ocr-batch.sh au menu des applications de MX Linux en créant un fichier .desktop

Ajouter un script Bash au menu des applications MX Linux
1. Crée un fichier .desktop
Ouvre un terminal et tape :
- nano ~/.local/share/applications/ocr-batch.desktop
- Colle ce contenu :
```
[Desktop Entry]
Type=Application
Name=OCR Batch PDF
Comment=Convertit tous les PDF du dossier en PDF texte OCR
Exec=/home/nom_utilisateur/ocr-batch.sh
Icon=accessories-text-editor
Terminal=true
Categories=Utility;
```
Remplace /home/nom_utilisateur/ocr-batch.sh par ton chemin

2. Rends le script exécutable
chmod +x /home/nom_utilisateur/ocr-batch.sh

3. Vérifie dans le menu
- Ouvre le menu MX Linux
- Cherche OCR Batch PDF
- Clique dessus → ton script devrait s'exécuter dans un terminal

Astuce : Tu peux remplacer Icon=accessories-text-editor par une autre icône disponible dans ton système, comme :
- Icon=utilities-terminal
- Icon=document-send
- Ou le chemin vers une icône personnalisée : Icon=/home/nom_utilisateur/ocr/icon.png

[Télécharger ocr-batch.sh](scripts/ocr-batch.sh)


## OCR Capture
OCR d'écran avec Flameshot et Tesseract sur MX Linux
- sudo apt update
- sudo apt install flameshot tesseract-ocr tesseract-ocr-fra xclip
- flameshot : outil de capture d'écran interactif
- tesseract-ocr : moteur de reconnaissance de texte
- tesseract-ocr-fra : pack de langue française
- xclip : pour copier le texte dans le presse-papiers

Création du script OCR
- Ouvre un terminal
- Télécharger le script dans Script → ocr-capture.sh
- Rends le script exécutable : chmod +x ~/ocr-capture.sh

Utilisation du script
Lance :
~/ocr-capture.sh
- Une interface de sélection s'ouvre (Flameshot)
- Tu sélectionnes une zone de l'écran
- Le texte est extrait et copié automatiquement dans ton presse-papiers
- Tu peux ensuite le coller avec Ctrl + V

Ajouter un raccourci clavier
- Ouvre Paramètres > Clavier > Raccourcis personnalisés
- Clique sur Ajouter
- Remplis :
- Nom : OCR Capture
- Commande : /home/nom_utilisateur/ocr-capture.sh
- Raccourci : par exemple Win + O

Résultat : Tu disposes maintenant d'un outil OCR rapide, fluide et précis
- OCR en français ou autre langue (modifie -l fra si besoin)
- Fonctionne hors ligne
- Très léger et personnalisable

[Télécharger ocr-capture.sh](scripts/ocr-capture.sh)
