<p align="center">
  <img src="docs/logo.svg" width="72" alt="">
</p>

<h1 align="center">Contrechamp</h1>

<p align="center">Commente un film à l'image près, puis colle tes retours où tu veux.</p>

![Un film ouvert dans Contrechamp, avec un dessin sur l'image et quatre commentaires sur la timeline](docs/capture.jpg)

- **Commente** un moment précis, et dessine sur l'image pour montrer de quoi tu parles.
- **Copie** tous tes retours d'un clic, avec les minutages, pour les coller dans un message.
- **Coche** ce qui est fait au fil des corrections.
- **Retrouve** chaque film dans son dossier, sa dernière version devant et les anciennes derrière.
- **Valide** le film quand il est bon, même sans commentaire : sa miniature passe en vert.

Pratique avec un **agent IA** : il crée une cinématique, tu lui montres quoi corriger, il te répond sous chaque commentaire.

Tout reste sur ton ordinateur : ni compte, ni envoi en ligne.

## Installer

Télécharge le fichier de ton système sur la page de la [dernière version](https://github.com/Kyosuke01/Contrechamp/releases/latest).

| Système | Fichier | Ensuite |
| --- | --- | --- |
| Windows 11 | `…-windows.exe` | Ouvre-le, puis lance Contrechamp depuis le Bureau |
| Mac Apple Silicon, macOS 15 ou plus | `…-mac-apple.zip` | Glisse Contrechamp dans Applications |
| Mac Intel, macOS 15 ou plus | `…-mac-intel.zip` | Glisse Contrechamp dans Applications |
| Ubuntu et Debian | `…-linux.deb` | `sudo apt install ./Contrechamp-*-linux.deb` |

L'outil s'ouvre dans ton navigateur.

**Au premier lancement, ton système te prévient** que l'éditeur n'est pas connu, car les paquets ne sont pas signés par Microsoft ou Apple.
Sur Windows, le message dit « Windows a protégé votre ordinateur » : clique sur « Informations complémentaires », puis « Exécuter quand même ».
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
4. Quand le film est bon, clique sur **Valider le film**, ou sur **Valider** dans la liste. Un nouveau commentaire retire la validation.

`Le port, version 2.mp4` rejoint tout seul `Le port.mp4`, et `2.1 Le port.mp4` va dans le dossier « Chapitre 2 ». Pour ranger autrement, passe sur un film et clique sur l'icône de dossier.

Le bouton clavier, en bas à droite, montre tous les raccourcis.

## Avec un agent IA

Un [skill](skills/contrechamp/SKILL.md) apprend à ton IA à se servir de Contrechamp : trouver tes retours, regarder tes dessins, te répondre sous chaque commentaire, poser la nouvelle version et savoir quels films tu as validés.

- **Claude Code** : tape `/plugin marketplace add Kyosuke01/Contrechamp`, puis `/plugin install contrechamp@contrechamp`.
- **Claude** : ajoute `Contrechamp-skill.zip`, de la [dernière version](https://github.com/Kyosuke01/Contrechamp/releases/latest), dans tes skills.
- **Une autre IA** : donne-lui le fichier [SKILL.md](skills/contrechamp/SKILL.md).

Ensuite, dis-lui simplement « regarde mes retours dans Contrechamp ». Tu peux aussi les copier et les coller dans la conversation.

## Licence

Contrechamp est sous licence [GPL v3](LICENSE). Les icônes viennent de [Lucide](https://lucide.dev), sous [leur propre licence](LICENSE-lucide).
