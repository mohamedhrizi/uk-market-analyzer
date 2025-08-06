file_path = "data/urls_collected.csv"

# Lire tout le contenu du fichier
with open(file_path, "r", encoding="utf-8") as f:
    lines = f.readlines()

# Réécrire le fichier avec les lignes nettoyées
with open(file_path, "w", encoding="utf-8") as f:
    for line in lines:
        cleaned = line.rstrip().rstrip(",")  # Supprime l'espace, saut de ligne, puis virgule finale
        f.write(cleaned + "\n")
