<p align="center">
  <img src="docs/logo.svg" width="72" alt="">
</p>

<h1 align="center">Contrechamp</h1>

<p align="center">Commente un film à l'image près, puis colle tes retours où tu veux.</p>

![Un film ouvert dans Contrechamp, avec un dessin sur l'image et quatre commentaires sur la timeline](docs/capture.jpg)

- **Commente** un moment précis, et dessine sur l'image pour montrer de quoi tu parles.
- **Copie** tous tes retours d'un clic, avec les minutages, pour les coller dans un message.
- **Coche** ce qui est fait au fil des corrections.

Tout reste sur ton ordinateur : ni compte, ni envoi en ligne.

## Installer

Il faut macOS 15 ou plus récent. Dans le Terminal :

```sh
git clone https://github.com/Kyosuke01/Contrechamp.git
cd Contrechamp
./application.sh
```

Double-clique ensuite sur `Contrechamp.app`, dans le dossier `Contrechamp`. L'outil s'ouvre dans ton navigateur.

Si macOS propose d'installer les outils de développement, accepte : ils contiennent `git` et Python. Il n'y a rien d'autre à installer.

## Utiliser

1. Glisse une vidéo mp4, mov, m4v ou webm dans la page.
2. Mets en pause, dessine sur l'image si besoin, et écris ton commentaire.
3. Clique sur **Copier** et colle tes retours où tu veux.

Le bouton clavier, en bas à droite, montre tous les raccourcis.

## Tes fichiers

Chaque film a son dossier dans `films/`, avec la vidéo, les commentaires et les images annotées. Git ignore ce dossier : tes films ne partent jamais avec le code.

Tu peux aussi ajouter un film depuis le Terminal, avec la liste de ses plans :

```sh
/usr/bin/python3 outil.py ajoute film.mp4 plans.txt
```

`plans.txt` contient une ligne par plan, avec la seconde où il commence et son nom : `4.5 Vers le phare`.

## Licence

Contrechamp est sous licence [GPL v3](LICENSE). Les icônes viennent de [Lucide](https://lucide.dev), sous [leur propre licence](LICENSE-lucide).
