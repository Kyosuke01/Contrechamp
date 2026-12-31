---
name: contrechamp
description: Lire et traiter les commentaires laissés sur un film dans Contrechamp, y répondre, poser une nouvelle version à relire, ou savoir quels films sont validés. À utiliser dès qu'on parle de retours sur une vidéo ou une cinématique.
---

# Contrechamp

Contrechamp est une page locale où une personne commente un film sur une timeline et dessine sur l'image. Tu lis ses commentaires, tu corriges le film, tu réponds, puis tu poses la nouvelle version. Quand le film lui convient, la personne le valide.

## Trouver les films

- Contrechamp installé depuis un paquet : `~/Contrechamp/films/`.
- Contrechamp lancé depuis son code : `films/`, à côté de `contrechamp.py`.

Si tu ne trouves ni l'un ni l'autre, demande où il est. Ce dossier vit sur l'ordinateur de la personne : depuis un autre ordinateur, demande-lui de copier ses retours avec le bouton **Copier** et de te les coller.

Chaque film a son dossier :

```
films/Mon film/
  film.mp4            le film (ou .mov, .m4v, .webm)
  commentaires.json   les commentaires
  images/1.jpg        l'image du commentaire 1, avec le dessin en rouge
  shots.txt           les plans, facultatif
```

## Savoir où en est chaque film

`valide`, en haut de `commentaires.json`, vaut `true` quand la personne a validé ce film. S'il est absent ou vaut `false`, le film n'est pas validé.

La commande `list` donne une ligne par film, le plus récent d'abord, avec son état après une tabulation :

```
Ouverture, version 2	validé
Le port	2 à traiter
Ouverture	traité
La tempête	sans commentaire
```

Elle se lance comme `add`, plus bas : `python3 contrechamp.py list`. Sous Windows, le programme installé n'affiche rien : lis les fichiers.

- **validé** : c'est cette version, et elle seule, que la personne veut utiliser. Ne la refais pas et ne la remplace pas.
- **traité** : tous les commentaires sont cochés, mais la personne n'a rien validé.
- **sans commentaire** : ne le prends pas pour un accord. Demande à la personne si elle valide le film.
- Une nouvelle version n'est jamais validée d'office, même si l'ancienne l'était. Un nouveau commentaire retire la validation.
- Un film peut être validé avec des commentaires encore ouverts (« validé, 2 à traiter ») : demande à la personne s'il faut les traiter dans une prochaine version.

## Lire les commentaires

`commentaires.json` contient `film`, son nom, `valide`, et `commentaires`, la liste, dans l'ordre du film. Voici un commentaire :

```json
{
  "id": 1,
  "seconde": 5.4,
  "plan": "2. Vers le phare",
  "zone": { "x": 57.8, "y": 32.1, "largeur": 22.7, "hauteur": 44.0 },
  "traits": [[57.8, 32.1, 80.5, 76.1]],
  "texte": "La voile ne bouge pas alors que le vent souffle.",
  "image": "images/1.jpg",
  "fait": false,
  "reponse": ""
}
```

- `seconde` : le moment exact. `plan` : le plan en cours, vide si le film n'a pas de plans.
- `zone` : le cadre autour du dessin, en % de l'image depuis le coin haut gauche, ou `null` sans dessin. `traits` : chaque trait, en `x, y, x, y…`, dans la même unité.
- Il reste à traiter ceux dont `fait` vaut `false`.

Si la personne te colle ses retours, traite ceux-là, sans aller chercher d'autres films. Le texte collé se termine par le dossier des images.

## Traiter les commentaires

1. Lis tous les commentaires avant de commencer : plusieurs ont souvent la même cause.
2. Ouvre l'image de chacun. Le dessin montre de quoi on parle, et en dit souvent plus que le texte.
3. Regarde aussi le film juste avant et juste après ce moment. Un mouvement, un rythme ou un son ne se jugent pas sur une image. Avec `ffmpeg`, tu peux sortir les images autour d'une seconde : `ffmpeg -ss 5 -i film.mp4 -t 1 image-%02d.png`. Si tu ne peux pas voir le film, dis-le.
4. Corrige, refais le film, puis compare la même seconde dans la nouvelle version. Si la durée a changé, retrouve le moment par son plan.
5. Si un commentaire est ambigu, pose ta question dans `reponse` et laisse `fait` à `false`.

## Répondre

Réponds dans le dossier où le commentaire a été laissé, même si la correction est dans une nouvelle version. Modifie seulement `reponse` et `fait` dans `commentaires.json`. La page ouverte affiche la réponse en quelques secondes.

- `reponse` : une phrase simple qui dit ce qui a changé et où le voir. Par exemple : « La voile se gonfle maintenant dès 4,8 s, dans la version 2. »
- `fait` : `true` seulement quand la correction est vérifiée dans le nouveau film, par toi ou par la personne. Quand tout est coché, le film porte une icône « traité » dans la liste.
- Relis le fichier juste avant d'écrire, car la personne a pu ajouter un commentaire entre-temps. Garde un JSON valide, en UTF-8.
- Ne touche jamais à `id`, `seconde`, `texte`, `zone`, `traits` ni aux images, et n'efface aucun commentaire.

Si la personne modifie ensuite son commentaire, `fait` repasse à `false` : il est de nouveau à traiter.

## Poser un film

| Installation | Commande |
| --- | --- |
| Code, depuis son dossier | `python3 contrechamp.py add film.mp4 shots.txt` |
| Paquet Linux | `contrechamp add film.mp4 shots.txt` |
| Paquet Mac | `/Applications/Contrechamp.app/Contents/MacOS/Contrechamp add film.mp4 shots.txt` |
| Paquet Windows, dans PowerShell | `Start-Process "$env:LOCALAPPDATA\Programs\Contrechamp\Contrechamp.exe" 'add "film.mp4" "shots.txt"' -Wait` |

La commande copie le film et affiche son nouveau dossier (sauf sous Windows, où elle n'affiche rien).

- Le nom du fichier devient le nom du film : choisis-le clair, avec la version, comme `Ouverture, version 2.mp4`. La liste montre une seule carte par film, sa dernière version devant : garde exactement le même nom avant « , version 2 », sinon la personne voit deux films. Un numéro range le film dans un dossier : `2.1 Le port.mp4` va dans « Chapitre 2 ».
- Pose chaque nouvelle version sous un nouveau nom. L'ancienne garde ses commentaires, la nouvelle commence sans aucun : rappelle à la personne les questions restées ouvertes.
- Le fichier des plans est facultatif, mais utile. Il peut porter n'importe quel nom, et il nomme les plans sur la timeline et dans les commentaires. Une ligne par plan, avec la seconde où il commence et son nom :

```
0 1. Le départ
4.5 2. Vers le phare
```

Dis ensuite à la personne quel film t'attend dans Contrechamp, et ce qu'elle doit y regarder en premier.

## À éviter

- Changer `serie` ou `dossier`, en haut de `commentaires.json` : c'est le rangement fait à la main par la personne.
- Écrire `valide` toi-même : c'est la décision de la personne, avec le bouton **Valider le film**.
- Cocher un commentaire sans avoir revu le film.
- Remplacer `film.mp4` dans un dossier existant : les commentaires ne correspondraient plus aux images.
- Supprimer un film ou un commentaire. C'est à la personne de le faire, depuis la page.
