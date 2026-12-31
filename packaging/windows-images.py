"""Tire de icone.icns les images de l'installateur Windows, dans build/. Demande Pillow."""
from pathlib import Path
from PIL import Image

Path("build").mkdir(exist_ok=True)
logo = Image.open("icone.icns").convert("RGBA")
logo.save("build/icone.ico", sizes=[(n, n) for n in (16, 24, 32, 48, 64, 128, 256)])
logo = logo.crop(logo.getbbox())
coin = Image.new("RGBA", (256, 256))  # une marge : l'installateur colle cette image au coin de sa fenêtre
coin.paste(logo.resize((200, 200), Image.LANCZOS), (28, 28))
coin.save("build/logo.png")
bande = Image.new("RGBA", (534, 1022), "#171717")  # colonne de gauche de la dernière page
grand = logo.resize((300, 300), Image.LANCZOS)
bande.alpha_composite(grand, ((534 - 300) // 2, (1022 - 300) // 2))
bande.convert("RGB").save("build/bande.png")
