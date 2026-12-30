<p align="center">
  <img src="docs/logo.svg" width="72" alt="">
</p>

<h1 align="center">Contrechamp</h1>

<p align="center">Commente un film à l'image près, puis colle tes retours où tu veux.</p>

![Un film ouvert dans Contrechamp, avec un dessin sur l'image et quatre commentaires sur la timeline](docs/capture.jpg)

- **Commente** un moment précis, et dessine sur l'image pour montrer de quoi tu parles.
- **Copie** tous tes retours d'un clic, avec les minutages, pour les coller dans un message.
- **Coche** ce qui est fait au fil des corrections.

Pratique avec un **agent IA** : il crée une cinématique, tu lui montres quoi corriger, il te répond sous chaque commentaire.

Tout reste sur ton ordinateur : ni compte, ni envoi en ligne.

## Installer

Télécharge le fichier de ton système sur la page de la [dernière version](https://github.com/Kyosuke01/Contrechamp/releases/latest).

| Système | Fichier | Ensuite |
| --- | --- | --- |
| Windows 10 et 11 | `…-windows.exe` | Ouvre-le, puis lance Contrechamp depuis le Bureau |
| Mac Apple Silicon, macOS 15 ou plus | `…-mac-apple.zip` | Glisse Contrechamp dans Applications |
| Mac Intel, macOS 15 ou plus | `…-mac-intel.zip` | Glisse Contrechamp dans Applications |
| Ubuntu et Debian | `…-linux.deb` | `sudo apt install ./Contrechamp-*-linux.deb` |

L'outil s'ouvre dans ton navigateur.

**Au premier lancement, ton système te prévient** que l'éditeur n'est pas connu, car les paquets ne sont pas signés par Microsoft ou Apple.
Sur Windows, clique sur « Informations complémentaires », puis « Exécuter quand même ».
Sur Mac, va dans Réglages Système, « Confidentialité et sécurité », puis « Ouvrir quand même ».

Autre Linux, ou envie de partir du code ? Il suffit de Python 3.9 :

```sh
git clone https://github.com/Kyosuke01/Contrechamp.git
cd Contrechamp
python3 contrechamp.py
```

## Utiliser

1. Glisse une vidéo mp4, mov, m4v ou webm dans la page.
2. Mets en pause, dessine sur l'image si besoin, et écris ton commentaire.
3. Clique sur **Copier** et colle tes retours où tu veux.

Le bouton clavier, en bas à droite, montre tous les raccourcis.

## Avec un agent IA

Colle-lui tes retours, ou laisse-le lire et écrire directement les fichiers. Chaque film a son dossier dans `Contrechamp/films`, dans ton dossier personnel (ou dans `films`, à côté du code) :

```
films/Mon film/
  film.mp4
  commentaires.json
  images/1.jpg        l'image du commentaire 1, avec ton dessin
  shots.txt           facultatif
```

Dans `commentaires.json`, chaque commentaire donne la seconde, le texte et l'image :

```json
{
  "id": 1,
  "seconde": 5.4,
  "texte": "La voile ne bouge pas alors que le vent souffle.",
  "image": "images/1.jpg",
  "fait": false,
  "reponse": ""
}
```

L'agent corrige le film, puis remplit `reponse` et passe `fait` à `true`. Sa réponse apparaît dans la page en quelques secondes.

Il peut aussi poser un film lui-même, avec la liste de ses plans :

```sh
python3 contrechamp.py add film.mp4 shots.txt
```

`shots.txt` contient une ligne par plan, avec la seconde où il commence et son nom : `4.5 Vers le phare`. Avec le paquet Linux, la commande est `contrechamp add film.mp4 shots.txt`.

## Licence

Contrechamp est sous licence [GPL v3](LICENSE). Les icônes viennent de [Lucide](https://lucide.dev), sous [leur propre licence](LICENSE-lucide).
