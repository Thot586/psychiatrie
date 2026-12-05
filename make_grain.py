"""Produit la tuile de grain (images/textures/grain.png) posée sur le fond de toutes les pages.

Points gris neutres d'opacité très faible et aléatoire (0 à 9 %, environ 3 % en moyenne) : la même tuile
fonce à peine le papier des pages claires et éclaircit à peine l'ardoise des pages sombres. Elle sert aussi
de tramage : les grands dégradés sombres ne montrent plus de paliers. Une image fixe coûte bien moins cher
à peindre qu'un filtre SVG de turbulence, sur tous les navigateurs. La graine est fixe : le fichier ne
change que si ce script change.

Usage (Pillow requis) : python3 make_grain.py
"""
import os
import random

from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
TARGET = os.path.join(ROOT, "images", "textures", "grain.png")
SIZE = 96
LEVELS = (0, 0, 0, 0, 10, 16, 24)  # alpha sur 255 : surtout transparent, quelques points

rng = random.Random(1729)
tile = Image.new("LA", (SIZE, SIZE))
tile.putdata([(128, rng.choice(LEVELS)) for _ in range(SIZE * SIZE)])
os.makedirs(os.path.dirname(TARGET), exist_ok=True)
tile.save(TARGET, optimize=True)
print(f"{TARGET}: {os.path.getsize(TARGET)} o")
