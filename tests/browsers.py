"""Suit le parcours d'une personne dans de vrais navigateurs, sur un Contrechamp déjà ouvert : importer, lire, dessiner, commenter, copier, jeter.
    python tests/browsers.py chrome firefox     (demande Playwright)"""
import pathlib, re, sys, tempfile
from playwright.sync_api import expect, sync_playwright

ICI = pathlib.Path(__file__).parent


def importe(page, nom):
    with tempfile.TemporaryDirectory() as t:
        film = pathlib.Path(t, nom + ".mp4")
        film.write_bytes((ICI / "voilier.mp4").read_bytes())
        page.set_input_files("#fichier", film)
        expect(page.locator("#nom")).to_have_text(nom, timeout=30000)


def versions(page, nom):
    """Une seule carte par film, la dernière version devant ; ranger à la main ; tout se défait."""
    v2 = f"{nom}, version 2"
    # La liste peut contenir d'autres films
    cartes = page.locator("#films .film", has_text=re.compile(rf"{re.escape(nom)}|Version \d|Autre film|Le voilier"))
    mer = page.locator("#films summary", has_text="Mer")
    importe(page, v2)
    choix = page.locator("#version")
    expect(choix.locator("option")).to_have_text(["Version 2", "Version 1"])
    choix.select_option("Version 1")
    expect(page.locator("#nom")).to_have_text(nom)
    page.get_by_role("button", name="Films").click()
    expect(cartes).to_have_count(1)
    expect(cartes.locator("b")).to_have_text(v2)
    # Un commentaire ouvert dans l'ancienne version reste signalé sur la carte
    page.evaluate("async nom => { await envoie(chemin('/1', nom), { fait: false }); await accueil() }", nom)
    expect(cartes.locator(".pile")).to_have_text("2 versions, 1 à traiter")
    page.evaluate("async nom => { await envoie(chemin('/1', nom), { fait: true }); await accueil() }", nom)
    expect(cartes.locator(".pile")).to_have_text("2 versions")
    cartes.locator(".pile").click()
    expect(page.locator("#titre")).to_have_text(nom)
    expect(cartes.locator("b")).to_have_text(["Version 2", "Version 1"])
    page.screenshot(path=f"{nom}, versions.png")

    def range_(serie, dossier=None, garde=True):
        cartes.first.hover()
        cartes.first.get_by_title("Ranger").click()
        page.fill("#serie", serie)
        if dossier is not None:
            page.fill("#dossier", dossier)
        page.locator("#ranger button", has_text="Ranger").click() if garde else page.keyboard.press("Escape")
        expect(page.locator("#ranger")).to_be_hidden()
    range_("Autre film")  # sortir la version 2 : l'autre garde son nom
    expect(cartes).to_have_count(1)
    page.click("#tous")
    expect(cartes).to_have_count(2)
    range_("Rien", garde=False)  # Échap ne range rien, même après un rangement
    page.wait_for_timeout(300)
    assert not page.locator("#films b", has_text="Rien").count()
    page.evaluate("async noms => { for (const n of noms) await envoie(chemin('/range', n), { serie: '', dossier: '' }); await accueil() }", [nom, v2])
    expect(cartes).to_have_count(1)
    range_("Le voilier", "Mer")
    expect(mer).to_have_count(1)
    expect(cartes).to_have_count(1)
    expect(cartes.locator(".pile")).to_have_text("2 versions")
    mer.click()
    expect(cartes.first).to_be_hidden()
    page.reload()
    expect(mer).to_have_count(1)
    expect(cartes.first).to_be_hidden()  # un dossier plié le reste
    mer.click()
    range_("", "")
    expect(mer).to_have_count(0)
    cartes.first.hover()
    cartes.first.get_by_title("Mettre cette version à la Corbeille").click()
    expect(cartes.locator("b")).to_have_text(nom, timeout=30000)
    expect(cartes.locator(".pile")).to_have_count(0)


def parcours(page, nom, chromium):
    page.goto("http://localhost:8791/")
    with tempfile.TemporaryDirectory() as t:
        film = pathlib.Path(t, nom + ".mp4")
        film.write_bytes((ICI / "voilier.mp4").read_bytes())
        page.set_input_files("#fichier", film)
        expect(page.locator("#nom")).to_have_text(nom, timeout=30000)
    page.wait_for_function("v.readyState >= 2 && v.duration > 4 && v.videoWidth === 640", timeout=30000)
    page.get_by_role("button", name="Films").click()  # repartir pendant que la bande d'images se dessine encore
    expect(page.locator("#films .film", has_text=nom).locator(".vue svg")).to_have_count(0)
    page.locator("#films .film", has_text=nom).click()
    expect(page.locator("#son")).to_be_visible(timeout=30000)  # les ondes du son
    page.wait_for_function("v.readyState >= 2")

    page.keyboard.press("Space")
    page.wait_for_function("v.currentTime > .5", timeout=30000)
    page.keyboard.press("Space")
    page.wait_for_function("v.paused")

    b = page.locator("#dessin").bounding_box()
    page.mouse.move(b["x"] + b["width"] * .3, b["y"] + b["height"] * .3)
    page.mouse.down()
    page.mouse.move(b["x"] + b["width"] * .6, b["y"] + b["height"] * .5, steps=8)
    page.mouse.up()
    page.fill("#texte", "La voile ne bouge pas")
    page.click("#ajouter")
    expect(page.locator("#liste li")).to_have_count(1)

    page.reload()
    expect(page.locator("#liste li p")).to_have_text("La voile ne bouge pas")
    dossier = pathlib.Path(page.evaluate("data.dossier"))
    assert (dossier / "images" / "1.jpg").stat().st_size > 5000, "l'image annotée est vide"
    assert page.evaluate("data.commentaires[0].traits.length") == 1
    page.wait_for_function("v.readyState >= 2")
    page.screenshot(path=f"{nom}.png")

    page.click("#copier")
    expect(page.locator("#copier")).to_have_text("Copié")
    if chromium:
        colle = page.evaluate("navigator.clipboard.readText()").replace("\r\n", "\n")
        assert "La voile ne bouge pas" in colle and colle.endswith(str(dossier / "images")), colle

    page.fill("#texte", "")
    page.focus("#texte")
    page.keyboard.press("ControlOrMeta+v")  # ce que la personne collera vraiment
    assert "La voile ne bouge pas" in page.input_value("#texte"), page.input_value("#texte")
    page.fill("#texte", "")

    # Quand le navigateur refuse la copie, l'autre méthode prend le relais
    page.evaluate("() => { navigator.clipboard.writeText = () => Promise.reject() }")
    page.wait_for_timeout(1600)
    page.click("#copier")
    expect(page.locator("#copier")).to_have_text("Copié")

    # Un double-clic sur un commentaire n'atteint pas la poubelle qui apparaît dessous
    li = page.locator("#liste li")
    li.click()
    p, b = page.locator(".actes button").last.bounding_box(), li.bounding_box()
    page.evaluate("choisi = null; dessine()")
    page.evaluate("document.querySelector('#liste li').style.paddingBottom = '44px'")  # le commentaire occupe la place de la poubelle
    page.mouse.dblclick(p["x"] + p["width"] / 2, p["y"] + p["height"] / 2)
    expect(page.locator("#liste li.choisi")).to_have_count(1)
    expect(page.locator("#message")).to_be_hidden()

    page.locator(".actes button").first.click(delay=50)
    expect(page.locator("#liste li.fait")).to_have_count(1)

    # Valider se fait au clavier ou à la souris, s'annule, et tombe avec une nouvelle remarque
    page.locator("#liste li .actes button").first.click()
    expect(page.locator("#liste li.fait")).to_have_count(0)
    page.keyboard.press("o")
    expect(page.locator("#message")).to_contain_text("Il reste un commentaire à traiter")
    expect(page.locator("#valider")).to_have_text("Valider le film")
    page.get_by_role("button", name="Valider quand même").click()
    expect(page.locator("#valider")).to_have_text("Film validé")
    page.fill("#texte", "Encore une remarque")
    page.click("#ajouter")
    expect(page.locator("#liste li")).to_have_count(2)
    expect(page.locator("#valider")).to_have_text("Valider le film")
    for _ in range(2):
        page.locator("#liste li:not(.fait)").first.click()
        page.locator("#liste li.choisi .actes button").first.click()
        page.wait_for_function("data.commentaires.find(c => c.id === choisi).fait")
    page.click("#valider")
    expect(page.locator("#valider")).to_have_text("Film validé")
    page.screenshot(path=f"{nom}, validé.png")
    page.get_by_role("button", name="Films").click()
    carte = page.locator("#films .film", has_text=nom)
    valider = carte.locator(".valider")
    expect(valider).to_have_text("Validé")
    expect(carte.locator("time")).not_to_be_empty(timeout=30000)
    page.screenshot(path=f"{nom}, liste.png")
    page.locator("#message button").click()  # « Annuler », depuis la liste
    expect(valider).to_have_text("Valider")
    # Depuis la liste, valider n'ouvre pas le film, ne recharge pas sa vignette, et prévient aussi des commentaires ouverts
    page.evaluate("() => { document.querySelector('#films .vue video').temoin = 1 }")
    valider.click()
    expect(valider).to_have_text("Validé")
    assert page.evaluate("!location.hash && document.querySelector('#films .vue video').temoin === 1")
    valider.click()
    expect(valider).to_have_text("Valider")
    page.evaluate("async nom => { await envoie(chemin('/1', nom), { fait: false }); await accueil() }", nom)
    valider.click()
    expect(page.locator("#message")).to_contain_text("Il reste un commentaire à traiter")
    page.get_by_role("button", name="Valider quand même").click()
    expect(valider).to_have_text("Validé")
    valider.click()
    page.evaluate("async nom => { await envoie(chemin('/1', nom), { fait: true }); await accueil() }", nom)
    expect(valider).to_have_text("Valider")
    expect(carte.locator("time")).not_to_be_empty(timeout=30000)
    expect(carte.locator(".vue svg")).to_be_visible()  # tout est coché : le film porte l'icône
    page.screenshot(path=f"{nom}, traité.png")
    page.on("dialog", lambda d: d.accept())
    versions(page, nom)
    carte.hover()
    carte.get_by_title("Mettre à la Corbeille").click()
    expect(carte).to_have_count(0, timeout=30000)
    assert not dossier.exists(), "le film n'est pas parti à la Corbeille"


with sync_playwright() as p:
    for n in sys.argv[1:]:
        chromium = n in ("chrome", "msedge", "chromium")
        nav = p.chromium.launch(channel=n) if chromium else getattr(p, n).launch()
        contexte = nav.new_context(viewport={"width": 1280, "height": 760}, permissions=["clipboard-read", "clipboard-write"] if chromium else [])
        page = contexte.new_page()
        erreurs = []
        page.on("pageerror", lambda e: erreurs.append(str(e)))
        try:
            parcours(page, f"L'été à deux, {n}", chromium)
        except BaseException:
            page.screenshot(path=f"echec {n}.png")
            print(n, "message affiché :", page.locator("#message").inner_text(), erreurs)
            raise
        assert not erreurs, erreurs
        nav.close()
        print(n, ": tout va bien")
