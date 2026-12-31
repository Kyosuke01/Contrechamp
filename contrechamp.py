"""Contrechamp : commenter un film sur une timeline. Tout reste sur l'ordinateur.
    contrechamp.py                        ouvre l'outil
    contrechamp.py add film [shots.txt]   pose un film sans ouvrir de fenêtre ; shots.txt : une ligne « seconde nom du plan » par plan
    contrechamp.py list                   dit où en est chaque film : validé, à traiter ou traité
    contrechamp.py check                  essai rapide, sans toucher aux films
    contrechamp.py version                donne le numéro de version
Les films vont dans films/ à côté du programme, ou dans ~/Contrechamp/films quand Contrechamp est installé depuis un paquet.
Chaque film a son dossier : films/<nom>/ avec film.*, commentaires.json, shots.txt et images/."""
import base64, errno, filecmp, http.client, json, os, pathlib, re, shutil, struct, subprocess, sys, tempfile, threading, time, urllib.parse, webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "1.1.1"
ICI = pathlib.Path(__file__).resolve().parent
PAQUET = hasattr(sys, "frozen")  # programme Windows ou Mac fabriqué par PyInstaller
FILMS = (pathlib.Path.home() / "Contrechamp" if PAQUET or ICI == pathlib.Path("/usr/share/contrechamp") else ICI) / "films"
PORT = int(os.environ.get("CONTRECHAMP_PORT", 8791))
URL = f"http://localhost:{PORT}"
REPOS = 600  # secondes sans visite avant de s'arrêter tout seul
VIDEOS = (".mp4", ".mov", ".m4v", ".webm")
verrou = threading.Lock()
vu = time.monotonic()


def film_de(dossier):
    return next((f for f in dossier.iterdir() if f.stem == "film"), None)


def range_film(source, nom):
    """Range un film dans son dossier. Le même film retrouve ses commentaires ; un autre film du même nom prend un nouveau dossier."""
    nom = pathlib.PurePath(nom)
    if nom.suffix.lower() not in VIDEOS:
        raise ValueError("Ce fichier n'est pas un film mp4, mov, m4v ou webm.")
    base = re.sub(r'[\\/:*?"<>|\x00-\x1f]', "-", nom.stem).strip(" .") or "film"
    with verrou:
        n, dossier = 1, FILMS / base
        while dossier.exists():
            f = film_de(dossier)
            if f and filecmp.cmp(source, f, shallow=False):
                return dossier
            n += 1
            dossier = FILMS / f"{base} ({n})"
        (dossier / "images").mkdir(parents=True)
        shutil.copyfile(source, dossier / ("film" + nom.suffix.lower()))
        ecris(dossier, {"film": base if n == 1 else f"{base} ({n})", "commentaires": []})
    return dossier


def duree_image(f):
    """Durée d'une image, lue dans l'en-tête d'un mp4 ou d'un mov. Ailleurs, 1/24 s."""
    try:
        with f.open("rb") as h:
            while True:  # le bloc « moov » est au début ou à la fin du fichier
                taille, nom = struct.unpack(">I4s", h.read(8))
                if nom == b"moov":
                    break
                h.seek(struct.unpack(">Q", h.read(8))[0] - 16 if taille == 1 else taille - 8, 1)
            piste = next(p for p in h.read(taille - 8).split(b"trak")[1:] if b"vide" in p[:p.find(b"stbl")])
        i, j = piste.index(b"mdhd") + 4, piste.index(b"stts") + 8
        echelle, = struct.unpack_from(">I", piste, i + (20 if piste[i] else 12))
        n, = struct.unpack_from(">I", piste, j)
        lots = [struct.unpack_from(">II", piste, j + 4 + 8 * k) for k in range(n)]
        return sum(a * b for a, b in lots) / sum(a for a, _ in lots) / echelle
    except (struct.error, StopIteration, ValueError, ZeroDivisionError):
        return 1 / 24


def lis(dossier):
    return json.loads((dossier / "commentaires.json").read_text("utf-8"))


def ecris(dossier, d):
    t = dossier / "commentaires.json.tmp"
    t.write_text(json.dumps(d, ensure_ascii=False, indent=2) + "\n", "utf-8")
    os.replace(t, dossier / "commentaires.json")


def plans(dossier):
    f = next((f for f in (dossier / "shots.txt", dossier / "plans.txt") if f.exists()), None)  # plans.txt : ancien nom
    lignes = [l.split(None, 1) for l in f.read_text("utf-8").splitlines() if l.strip()] if f else []
    return [{"debut": float(l[0].replace(",", ".")), "nom": l[1] if len(l) > 1 else ""} for l in lignes]


def note(dossier, c):
    """Ajoute un commentaire, ou change celui qui porte cet id. Relit le fichier à chaque fois : une réponse a pu y être écrite."""
    texte = str(c["texte"]).strip()
    if not texte:
        raise ValueError("Le commentaire est vide.")
    image = base64.b64decode(c["image"].split(",", 1)[1])
    with verrou:
        d = lis(dossier)
        tous = d["commentaires"]
        x = next((x for x in tous if x["id"] == c.get("id")), None)
        if x is None:
            x = {"id": max((x["id"] for x in tous), default=0) + 1}
            tous.append(x)
        x.update(seconde=round(float(c["seconde"]), 2), plan=str(c["plan"]), zone=c["zone"] and {k: round(float(c["zone"][k]), 1) for k in ("x", "y", "largeur", "hauteur")},
                 traits=[[round(float(n), 1) for n in t] for t in c.get("traits", [])], texte=texte, image=f"images/{x['id']}.jpg", fait=False, reponse=x.get("reponse", ""))
        (dossier / x["image"]).write_bytes(image)
        tous.sort(key=lambda x: x["seconde"])
        d["valide"] = False  # une nouvelle remarque remet le film en jeu
        ecris(dossier, d)


def coche(dossier, i, fait):
    with verrou:
        d = lis(dossier)
        for x in d["commentaires"]:
            if x["id"] == i:
                x["fait"] = bool(fait)
        ecris(dossier, d)


def valide(dossier, oui):
    with verrou:
        ecris(dossier, {**lis(dossier), "valide": bool(oui)})


def classe(dossier, serie, rangement):
    """Range un film à la main : le film dont il est une version, et son dossier dans la liste. Vide : d'après son nom. Aucun fichier ne bouge."""
    choix = {"serie": str(serie).strip()[:120], "dossier": str(rangement).strip()[:120]}
    with verrou:
        ecris(dossier, {**{k: v for k, v in lis(dossier).items() if k not in choix}, **{k: v for k, v in choix.items() if v}})


def liste():
    """Les films, le plus récent d'abord, avec leur état."""
    with verrou:  # Windows refuse de remplacer un fichier qu'on est en train de lire
        ds = sorted((d for d in FILMS.iterdir() if (d / "commentaires.json").exists()), key=lambda d: -(film_de(d) or d).stat().st_mtime)  # date d'arrivée : commenter ou ranger ne change pas l'ordre
        return [{"nom": d.name, "total": len(c), "faits": sum(bool(x.get("fait")) for x in c), "valide": bool(f.get("valide")), "serie": f.get("serie", ""), "dossier": f.get("dossier", "")} for d in ds for f in [lis(d)] for c in [f["commentaires"]]]


def etat(f):
    reste = f["total"] - f["faits"]
    return ", ".join(["validé"] * f["valide"] + [f"{reste} à traiter"] * bool(reste)) or ("traité" if f["total"] else "sans commentaire")


def efface(dossier, i):
    with verrou:
        d = lis(dossier)
        d["commentaires"] = [x for x in d["commentaires"] if x["id"] != i]
        ecris(dossier, d)
        (dossier / "images" / f"{int(i)}.jpg").unlink(missing_ok=True)


def corbeille(chemin):
    """Met un fichier ou un dossier à la Corbeille du système. Rien n'est jamais supprimé pour de bon."""
    if sys.platform == "win32":  # le chemin passe par l'environnement : aucun nom de film ne peut être lu comme du code
        commande = ["powershell", "-NoProfile", "-NonInteractive", "-Command", "$ErrorActionPreference = 'Stop'; Add-Type -AssemblyName Microsoft.VisualBasic; "
                    "[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory($env:A_JETER, 'OnlyErrorDialogs', 'SendToRecycleBin')"]
    else:
        commande = ["/usr/bin/trash", str(chemin)] if sys.platform == "darwin" else ["gio", "trash", str(chemin)]
    for _ in range(4):  # le système garde parfois un film occupé un court instant
        try:
            return subprocess.run(commande, check=True, env={**os.environ, "A_JETER": str(chemin)}, creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        except (OSError, subprocess.CalledProcessError):
            time.sleep(.5)
    raise ValueError("La Corbeille n'a pas répondu : le film est resté à sa place.")


class Serveur(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # sous Windows, cette option laisse deux outils prendre la même adresse


class Page(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a): pass

    def rend(self, corps, genre="application/json", code=200):
        if not isinstance(corps, bytes):
            corps = json.dumps(corps, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header("Content-Type", genre + ("; charset=utf-8" if genre != "image/jpeg" else ""))
        self.send_header("Content-Length", str(len(corps)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(corps)

    def traite(self, action):
        global vu
        vu = time.monotonic()
        # Un site web ouvert à côté ne doit ni lire ni écrire ici.
        if self.headers.get("Host") != f"localhost:{PORT}" or self.headers.get("Origin", URL) != URL:
            self.close_connection = True
            return self.rend({"erreur": "Refusé."}, code=403)
        try:
            action([urllib.parse.unquote(p) for p in urllib.parse.urlsplit(self.path).path.split("/")[1:]])
        except (BrokenPipeError, ConnectionResetError):
            self.close_connection = True
        except Exception as e:
            self.close_connection = True
            self.rend({"erreur": str(e) if isinstance(e, ValueError) and not isinstance(e, json.JSONDecodeError) else f"Fichier illisible : {e}"}, code=400)

    def dossier(self, nom):
        if nom not in os.listdir(FILMS):
            raise ValueError("Ce film n'est plus là.")
        return FILMS / nom

    def do_GET(self): self.traite(self.lit)
    def do_POST(self): self.traite(self.recoit)
    def do_DELETE(self): self.traite(self.retire)

    def lit(self, p):
        if p == [""]:
            return self.rend((ICI / "page.html").read_bytes(), "text/html")
        if p == ["films"]:
            return self.rend(liste())
        if p[0] == "films" and len(p) == 2:
            d = self.dossier(p[1])
            with verrou:
                contenu = lis(d)
            return self.rend({**contenu, "plans": plans(d), "dossier": str(d), "image": duree_image(film_de(d))})
        if p[0] == "films" and p[2:] == ["film"]:
            return self.video(film_de(self.dossier(p[1])))
        self.rend({"erreur": "Introuvable."}, code=404)

    def video(self, f):
        taille = f.stat().st_size
        m = re.match(r"bytes=(\d*)-(\d*)$", self.headers.get("Range", ""))
        a, b = 0, taille - 1
        if m and m[1]:
            a, b = int(m[1]), min(int(m[2] or b), b)
        elif m and m[2]:
            a = max(0, taille - int(m[2]))
        if a > b:
            self.send_response(416)
            self.send_header("Content-Range", f"bytes */{taille}")
            self.send_header("Content-Length", "0")
            return self.end_headers()
        self.send_response(206 if m else 200)
        self.send_header("Content-Type", "video/webm" if f.suffix == ".webm" else "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(b - a + 1))
        if m:
            self.send_header("Content-Range", f"bytes {a}-{b}/{taille}")
        self.end_headers()
        while a <= b:
            with f.open("rb") as h:  # refermé avant chaque envoi : Windows ne jette pas un film resté ouvert
                h.seek(a)
                bout = h.read(min(b - a + 1, 1 << 20))
            if not bout:
                break
            self.wfile.write(bout)
            a += len(bout)

    def recoit(self, p):
        reste = int(self.headers["Content-Length"])
        if p[0] == "depose":
            t = tempfile.NamedTemporaryFile(dir=FILMS, prefix=".arrive-", delete=False)  # Windows ne relit pas un fichier encore ouvert
            try:
                with t:
                    while reste:
                        bout = self.rfile.read(min(reste, 1 << 20))
                        if not bout:
                            raise ValueError("Le film n'est pas arrivé en entier.")
                        t.write(bout)
                        reste -= len(bout)
                return self.rend({"nom": range_film(t.name, p[1]).name})
            finally:
                os.unlink(t.name)
        corps = json.loads(self.rfile.read(reste))
        if p[2:] == ["valide"]:
            valide(self.dossier(p[1]), corps["valide"])
        elif p[2:] == ["range"]:
            classe(self.dossier(p[1]), corps["serie"], corps["dossier"])
        elif len(p) == 3:
            coche(self.dossier(p[1]), int(p[2]), corps["fait"])
        else:
            note(self.dossier(p[1]), corps)
        self.rend({})

    def retire(self, p):
        d = self.dossier(p[1])
        if len(p) == 3:
            efface(d, int(p[2]))
        else:
            corbeille(d)
        self.rend({})


def arret():
    while time.monotonic() - vu < REPOS:
        time.sleep(5)
    os._exit(0)


def verifie():
    """Essai rapide sur un dossier jetable : contrechamp.py check"""
    global FILMS, PORT, URL
    with tempfile.TemporaryDirectory() as t:
        FILMS = pathlib.Path(t) / "films"
        FILMS.mkdir()
        a, b = pathlib.Path(t, "a.mp4"), pathlib.Path(t, "b.mp4")
        a.write_bytes(b"un"); b.write_bytes(b"deux")
        d = range_film(a, "Été n° 1.mp4")
        assert range_film(a, "Été n° 1.mp4") == d and range_film(b, "Été n° 1.mp4") != d
        assert duree_image(a) == 1 / 24
        mdhd, stts = b"mdhd" + struct.pack(">IIII", 0, 0, 0, 600), b"stts" + struct.pack(">IIII", 0, 1, 50, 10)
        moov = b"trakmdhd" + b"soun" + b"stbl" + b"trak" + mdhd + b"hdlrvide" + b"stbl" + stts
        pathlib.Path(t, "c.mp4").write_bytes(struct.pack(">I4sI", 12, b"ftyp", 0) + struct.pack(">I4s", 8 + len(moov), b"moov") + moov)
        assert duree_image(pathlib.Path(t, "c.mp4")) == 1 / 60
        c = {"seconde": 3.456, "plan": "", "zone": None, "texte": "un", "image": "data:image/jpeg;base64,AAAA"}
        note(d, c); note(d, {**c, "seconde": 1, "texte": "deux"})
        x = lis(d); assert [(k["id"], k["seconde"]) for k in x["commentaires"]] == [(2, 1), (1, 3.46)]
        x["commentaires"][1].update(fait=True, reponse="ok"); ecris(d, x)
        note(d, c); assert lis(d)["commentaires"][1]["reponse"] == "ok"  # une réponse survit à un ajout
        note(d, {**c, "id": 1, "texte": "encore"}); k = next(k for k in lis(d)["commentaires"] if k["id"] == 1)
        assert k["texte"] == "encore" and not k["fait"]  # un commentaire modifié est à refaire
        coche(d, 1, True); assert [k["fait"] for k in lis(d)["commentaires"]] == [False, True, False]
        efface(d, 1); assert [k["id"] for k in lis(d)["commentaires"]] == [2, 3] and not (d / "images/1.jpg").exists()
        coche(d, 2, True)
        valide(d, True); f = next(f for f in liste() if f["nom"] == d.name); assert f["valide"] and etat(f) == "validé, 1 à traiter"
        classe(d, " Le port ", "Mer"); f = next(f for f in liste() if f["nom"] == d.name)
        assert (f["serie"], f["dossier"], f["valide"], f["total"]) == ("Le port", "Mer", True, 2)  # ranger ne touche ni aux commentaires ni à la validation
        classe(d, "", " "); assert not {"serie", "dossier"} & set(lis(d))
        os.utime(film_de(d), (1, 1))  # deux copies peuvent tomber au même instant de l'horloge
        ordre = [f["nom"] for f in liste()]; note(d, c); assert [f["nom"] for f in liste()] == ordre == ["Été n° 1 (2)", "Été n° 1"] and not lis(d)["valide"]  # une nouvelle remarque retire la validation
        assert [etat({"total": t, "faits": n, "valide": v}) for t, n, v in ((0, 0, True), (2, 2, False), (0, 0, False))] == ["validé", "traité", "sans commentaire"]
        (d / "shots.txt").write_text("0 Début\n2,5 La suite\n", "utf-8"); assert plans(d)[1] == {"debut": 2.5, "nom": "La suite"}
        serveur = Serveur(("127.0.0.1", 0), Page)
        PORT = serveur.server_address[1]
        URL = f"http://localhost:{PORT}"
        threading.Thread(target=serveur.serve_forever, daemon=True).start()
        try:
            Serveur(("127.0.0.1", PORT), Page)
            raise AssertionError("deux outils sur la même adresse")
        except OSError as e:
            assert e.errno == errno.EADDRINUSE

        def demande(methode, chemin, corps=None, **entetes):
            h = http.client.HTTPConnection("127.0.0.1", PORT)
            h.request(methode, urllib.parse.quote(chemin), corps, {"Host": f"localhost:{PORT}", **entetes})
            r = h.getresponse(); lu = r.read(); h.close()
            return r.status, r.getheader("Content-Type"), lu
        film = bytes(range(256)) * 9000  # plus d'un bloc de lecture
        assert json.loads(demande("POST", "/depose/L'été, 2.webm", film)[2]) == {"nom": "L'été, 2"}
        assert demande("GET", "/films/L'été, 2/film") == (200, "video/webm", film)
        assert demande("GET", "/films/L'été, 2/film", Range="bytes=255-256") == (206, "video/webm", b"\xff\x00")
        assert demande("POST", "/films/L'été, 2/range", '{"serie": "Mer", "dossier": ""}')[0] == 200 and lis(FILMS / "L'été, 2")["serie"] == "Mer"
        assert demande("POST", "/films/L'été, 2/valide", '{"valide": true}')[0] == 200 and lis(FILMS / "L'été, 2")["valide"]
        assert demande("GET", "/films", Origin="http://ailleurs.test")[0] == 403
        assert not list(FILMS.glob(".arrive-*"))
        serveur.shutdown(); serveur.server_close()
    print("Tout va bien.")


def main(args):
    if args == ["check"]:
        return verifie()
    if args == ["version"]:
        return print(VERSION)
    if PAQUET and sys.platform == "darwin" and not args:  # sans ce relais, un second double-clic ne rouvrirait pas la page
        return subprocess.Popen([sys.executable, "open"], start_new_session=True)
    FILMS.mkdir(parents=True, exist_ok=True)
    if args[:1] == ["add"] and len(args) in (2, 3):
        d = range_film(args[1], pathlib.Path(args[1]).name)
        if args[2:]:
            shutil.copyfile(args[2], d / "shots.txt")
            plans(d)  # échoue tout de suite si une ligne n'est pas « seconde nom »
        return print(d)
    if args == ["list"]:
        return print(*(f"{f['nom']}\t{etat(f)}" for f in liste()), sep="\n")
    if args not in ([], ["open"]):
        sys.exit(__doc__)
    try:
        serveur = Serveur(("127.0.0.1", PORT), Page)
    except OSError as e:
        if e.errno != errno.EADDRINUSE:
            raise
        return webbrowser.open(URL)  # l'outil tourne déjà
    threading.Thread(target=arret, daemon=True).start()
    if not os.environ.get("CONTRECHAMP_NO_BROWSER"):
        webbrowser.open(URL)
    serveur.serve_forever()


if __name__ == "__main__":
    main(sys.argv[1:])
