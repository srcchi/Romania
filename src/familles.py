"""Cartes fusionnées : les traits qui décrivent le même fait latin sont montrés ensemble, une couleur par aboutissement.

Affichage seulement : ni pondération, ni modification des 145 traits. Une famille est une liste ordonnée d'aboutissements ;
le premier dont les conditions sont remplies l'emporte, sauf si « cumul » : tous ceux qui conviennent.
Condition : "1", "0", ou "-" (0 ou non codé). Un trait à 1/0 donne les deux aboutissements au point.
Couleurs : bleu = état latin conservé ; même teinte claire = étape suivante de la même série ; gris = détail non codé.
Lancé seul (python src/familles.py), vérifie les règles.
"""
from itertools import product

TEINTES = {"B": "#2a78d6", "b": "#86b6ef", "O": "#eb6834", "o": "#f7a93b", "G": "#1baf7a", "g": "#8adcb8", "V": "#4a3aa7", "v": "#c77fe0", "N": "#8a8a8a"}     # minuscule : étape suivante, marquée aussi d'un point central
# id : (titre, exemple, cumul, [(aboutissement, teinte, conditions)], [(trait de l'isoglosse, légende)])
FAITS = {
    "ca": ("CA latin", "VACCA, CATTU, CAMPU", False, [
        ("[k]", "B", dict(f003="0", c10="-")), ("[kj]", "b", dict(f003="0", c10="1")), ("[θ]", "V", dict(f003="1", f136="1")),
        ("[s]", "g", dict(f003="1", c02a="1", c02b="1")), ("[ts]", "G", dict(f003="1", c02a="1", c02b="0")),
        ("[ʃ]", "o", dict(f003="1", c02a="0", c02b="1")), ("[tʃ]", "O", dict(f003="1", c02a="0", c02b="0")), ("palatalisé, détail non codé", "N", dict(f003="1"))],
        [("f003", "[k] / palatalisé"), ("c02a", "série [tʃ] / série [ts]"), ("c02b", "affriquée / fricative")]),
    "cei": ("C latin devant E, I", "CENTU, CINERE", False, [
        ("[k] conservé", "B", dict(f144="0")), ("[θ]", "V", dict(f135="1")), ("[ʃ]", "O", dict(f032="1")), ("[ts], [tʃ] ou [s]", "G", dict(f135="0", f032="-")), ("palatalisé, détail non codé", "N", dict(f144="1"))],
        [("f144", "[k] / palatalisé"), ("f135", "[θ]"), ("f032", "[ʃ]")]),
    "pl": ("Groupes PL, CL, FL à l'initiale", "PLUS, PLENU, PLOVERE", False, [
        ("[ʃ]", "o", dict(f041="1")), ("[tʃ]", "O", dict(f040="1")), ("[kj]", "g", dict(f039="1")), ("[j]", "v", dict(f037="1")), ("[ʎ]", "V", dict(f036="1")),
        ("[pj]", "G", dict(f038="1")), ("[pʎ]", "b", dict(f035="1", f038="0")), ("palatalisé, détail non codé", "N", dict(f035="1")), ("[pl]", "B", dict(f035="0"))],
        [("f035", "[pl] / palatalisé"), ("f038", "[pj]"), ("f036", "[ʎ]"), ("f040", "[tʃ]")]),
    "f": ("F latin à l'initiale", "FARINA, FEMINA", False, [
        ("zéro", "V", dict(f011="1")), ("[h]", "O", dict(f010="1", f011="0")), ("[h] ou zéro, non précisé", "N", dict(f010="1")), ("[f]", "B", dict(f010="0"))],
        [("f010", "[f] / [h]"), ("f011", "[h] / zéro")]),
    "p": ("Occlusives sourdes entre voyelles", "SAPERE, LUPU, RIPA", False, [
        ("sourde conservée", "B", dict(f051="0")), ("P > [v]", "G", dict(f052="1")), ("sonore, P > [b]", "O", dict(f051="1", f052="0")), ("sonorisée, P non codé", "N", dict(f051="1"))],
        [("f051", "sourde / sonore"), ("f052", "[b] / [v]")]),
    "ct": ("CT latin", "LACTE, FACTU, NOCTE", True, [
        ("[tʃ]", "O", dict(f060="1")), ("[tt]", "G", dict(f061="1")), ("[jt], ou [t] et zéro qui en viennent", "V", dict(f059="1", f060="0")), ("[jt] ou au-delà, non précisé", "N", dict(f059="1")), ("[t] simple, sans [j]", "g", dict(f059="0", f060="0", f061="-")), ("pas [tʃ], [tt] ou [jt] non précisé", "N", dict(f060="0"))],
        [("f059", "[jt]"), ("f060", "[tʃ]"), ("f061", "[tt]")]),
    "ll": ("LL latin entre voyelles", "ILLA, GALLINA", False, [
        ("[dd]", "v", dict(f049="1")), ("[ɖɖ]", "V", dict(f048="1")), ("[ʎ] ou [j]", "O", dict(f014="1")), ("[l] ou [ll]", "B", dict(f014="0", f048="-")), ("[l] ou [ll]", "B", dict(f048="0"))],
        [("f048", "[ɖɖ]"), ("f014", "[ʎ]")]),
    "nd": ("Occlusives après nasale", "QUANDO, VENTU", True, [
        ("ND, NT conservés", "B", dict(f116="0", f115="-")), ("ND > [nn]", "O", dict(f116="1")), ("NT > [nd]", "V", dict(f115="1"))],
        [("f116", "ND > [nn]"), ("f115", "NT > [nd]")]),
    "s": ("S en fin de syllabe", "FESTA, SCHOLA", False, [
        ("chute", "V", dict(f008="1")), ("[ʃ]", "O", dict(f008="0", f118="1")), ("[s]", "B", dict(f008="0", f118="0")), ("conservé, [s] ou [ʃ] non précisé", "b", dict(f008="0"))],
        [("f008", "conservé / tombé"), ("f118", "[s] / [ʃ]")]),
    "nasale": ("N final et voyelle nasale", "PANE, VINU, CANE", False, [
        ("chute, voyelle orale [pa]", "V", dict(f058="1")), ("voyelle nasale [pɛ̃]", "O", dict(f058="0", f056="1")), ("consonne nasale [pan]", "B", dict(f058="0", f056="0")), ("nasale présente, détail non codé", "N", dict(f058="0"))],
        [("f058", "chute de N"), ("f056", "voyelles nasales")]),
    "atone": ("A final atone", "TERRA, VACCA", False, [
        ("zéro", "v", dict(c01b="1")), ("[ə]", "V", dict(c01a="1")), ("[o], [ɔ] ou [u]", "G", dict(v03="1")), ("[e] ou [ɛ]", "O", dict(k05="1")), ("[a]", "B", dict(c01a="0", v03="0", k05="0")), ("voyelle pleine, timbre non codé", "b", dict(c01a="0"))],
        [("c01a", "voyelle pleine / [ə]"), ("v03", "[a] / [o]"), ("c01b", "[ə] / zéro")]),
    "u": ("U long latin", "LUNA, MURU", False, [
        ("[i]", "G", dict(i01="1")), ("[y]", "O", dict(f033="1")), ("[u]", "B", dict(f033="0"))],
        [("f033", "[u] / [y]"), ("i01", "[y] / [i]")]),
    "diph": ("Ĕ et Ŏ toniques", "TERRA, PORTA, TEMPUS", False, [
        ("diphtongue spontanée", "O", dict(f012="1")), ("diphtongue métaphonique", "G", dict(f013="1")), ("pas de diphtongue", "B", dict(f012="0"))],
        [("f012", "spontanée"), ("f013", "métaphonique")]),
    "ellu": ("Finale -ELLU", "MANTELLU, VITELLU", False, [
        ("-eth", "V", dict(f022="1")), ("-aj", "v", dict(c08="1")), ("-e", "O", dict(f025="1")), ("-ea, -ia", "o", dict(f024="1")), ("-(i)o", "g", dict(f026="1")), ("-ɛw", "G", dict(f023="1")), ("-el, -ello", "B", dict(f023="0", f025="0", f026="0"))],
        [("f023", "-ɛw"), ("f025", "-e"), ("f022", "-eth"), ("f026", "-(i)o")]),
    "infinitif": ("Infinitif en -ARE", "CANTARE", False, [
        ("-are", "B", dict(f089="0")), ("-é", "V", dict(f108="1")), ("-a", "O", dict(f042="1")), ("-ar", "b", dict(f042="0"))],
        [("f042", "chute de -r"), ("f108", "-é"), ("f089", "chute de -e")]),
    "article": ("Article défini", "ILLU, IPSU", True, [
        ("ILLE, avec latérale (lo, il, el)", "B", dict(f016="1", f111="-")), ("ILLE, sans latérale (o, u)", "O", dict(f111="1")), ("IPSE (su, es, so)", "V", dict(f017="1"))],
        [("f017", "ILLE / IPSE"), ("f111", "chute de la latérale")]),
    "possessif": ("Possessif, SUUM", "« son »", True, [
        ("son", "O", dict(f097="1")), ("seu, se", "G", dict(f098="1")), ("so(u)", "V", dict(f099="1")), ("autre forme", "N", dict(f097="0", f098="0", f099="0"))],
        [("f097", "son"), ("f098", "seu"), ("f099", "so(u)")]),
    "visu": ("Participe « vu »", "*VISTU, *VEDUTU", True, [
        ("*vistu", "O", dict(f082="1")), ("*vedutu", "V", dict(f083="1"))], [("f082", "*vistu"), ("f083", "*vedutu")]),
    "imparfait": ("Imparfait en -ABA-", "CANTABAT", False, [
        ("-E(B)A- généralisé", "V", dict(f076="1")), ("consonne tombée", "O", dict(f074="1")), ("consonne conservée", "B", dict(f074="0"))],
        [("f074", "chute de la consonne"), ("f076", "-E(B)A- généralisé")]),
    "preterit": ("Prétérit, 3e personne du singulier", "CANTAVIT", True, [
        ("-a", "O", dict(f079="1")), ("-i(t)", "G", dict(f080="1")), ("-è(c)", "V", dict(f081="1")), ("autre forme", "N", dict(f079="0", f080="0", f081="0"))],
        [("f079", "-a"), ("f080", "-i(t)"), ("f081", "-è(c)")]),
    "pluriel": ("Pluriel des noms", "MUROS, MURI", False, [("-s, ou ce qui en reste", "V", dict(f096="0")), ("voyelle, -i ou -e", "O", dict(f096="1"))], [("f096", "-s / voyelle")]),
    "geminees": ("Consonnes doubles", "CUPPA, VACCA", False, [("longue conservée", "B", dict(f145="0")), ("simplifiée", "O", dict(f145="1"))], [("f145", "longue / simple")]),
    "prothese": ("S initial devant consonne", "SCHOLA, SPATULA", False, [("sans voyelle ajoutée", "B", dict(f007="0")), ("voyelle ajoutée", "O", dict(f007="1"))], [("f007", "sans / avec voyelle")]),
    "finales": ("Voyelles finales autres que A", "MURU, NOCTE", False, [("conservées", "B", dict(f088="0")), ("tombées", "O", dict(f088="1"))], [("f088", "conservées / tombées")]),
    "sujet": ("Pronom sujet", "CANTO", False, [("facultatif", "B", dict(f078="0")), ("exprimé", "O", dict(f078="1"))], [("f078", "facultatif / exprimé")]),
    "v": ("V latin", "VACCA, VENTU", False, [("distinct de [b]", "B", dict(f053="0")), ("confondu avec [b]", "O", dict(f053="1"))], [("f053", "[v] / [b]")]),
    "nl": ("N et L entre voyelles", "LUNA, PALA", True, [("N conservé", "B", dict(f057="0")), ("N tombé", "O", dict(f057="1")), ("L tombé", "V", dict(f044="1"))], [("f057", "N conservé / tombé"), ("f044", "L conservé / tombé")]),
    "l": ("L à l'initiale", "LINGUA, LUNA", False, [("[l]", "B", dict(f015="0")), ("[ʎ]", "O", dict(f015="1"))], [("f015", "[l] / [ʎ]")]),
    "qu": ("QUA latin", "QUATTUOR, QUANDO", False, [("[kw]", "B", dict(f031="0")), ("[k]", "O", dict(f031="1"))], [("f031", "[kw] / [k]")]),
}
# ordre d'affichage : repères du cours d'Hervé Lieutard, « Initiation à la linguistique romane » (docs/priorites.md). Ni pondération, ni groupes de parlers
ORDRE = {
    "Romania occidentale ou orientale": ("pluriel", "p", "geminees", "ct", "prothese"),
    "Du gallo-roman à l'Italie du Nord": ("u", "ca", "finales", "s", "nasale", "sujet", "atone"),
    "Péninsule ibérique, Pyrénées, Gascogne": ("f", "v", "ll", "nl", "l", "pl", "diph", "nd", "qu"),
    "Autres faits": ("cei", "article", "ellu", "infinitif", "possessif", "visu", "imparfait", "preterit"),
}
FAMILLES = {f: (r, *FAITS[f]) for r, ids in ORDRE.items() for f in ids}


def traits(famille):
    return list(dict.fromkeys([t for _, _, c in FAMILLES[famille][4] for t in c] + [t for t, _ in FAMILLES[famille][5]]))


def classer(famille, valeurs):
    """Aboutissements au point, dans l'ordre de la légende. valeurs = {trait: "0", "1" ou "1/0"}"""
    _, _, _, cumul, regles, _ = FAMILLES[famille]
    noms, trouves = [t for t in traits(famille) if t in valeurs], set()
    for tirage in product(*(valeurs[t].split("/") for t in noms)):
        v = dict(zip(noms, tirage))
        ok = [a for a, _, c in regles if all(v.get(t, "0") == "0" if x == "-" else v.get(t) == x for t, x in c.items())]
        trouves |= set(ok if cumul else ok[:1])
    gris = {a for a, t, _ in regles if t == "N"}
    return [a for a in legende(famille) if a in (trouves - gris or trouves)]      # un résultat précis dispense du « non codé »


def legende(famille):
    """{aboutissement: (couleur, étape suivante)}, état latin en tête, « non codé » à la fin"""
    return {a: (TEINTES[t], t.islower()) for a, t, _ in sorted(FAMILLES[famille][4], key=lambda r: (r[1] == "N") - (r[1] == "B"))}


if __name__ == "__main__":
    assert FAMILLES.keys() == FAITS.keys(), FAMILLES.keys() ^ FAITS.keys()
    for q, attendu in ((("ca", {"f003": "1", "c02a": "0", "c02b": "1"}), ["[ʃ]"]), (("ca", {"f003": "1/0", "c02a": "1", "c02b": "0"}), ["[k]", "[ts]"]), (("ca", {"f003": "1"}), ["palatalisé, détail non codé"]),
                       (("article", {"f016": "1", "f017": "1"}), ["ILLE, avec latérale (lo, il, el)", "IPSE (su, es, so)"]), (("atone", {"c01a": "0"}), ["voyelle pleine, timbre non codé"]), (("ct", {"f059": "0", "f060": "0"}), ["[t] simple, sans [j]"]), (("ct", {"f061": "1", "f060": "0"}), ["[tt]"]), (("ct", {"f059": "1", "f060": "0", "f061": "1"}), ["[tt]", "[jt], ou [t] et zéro qui en viennent"]), (("ca", {}), [])):
        assert classer(*q) == attendu, (q, classer(*q))
    print("règles vérifiées,", len(FAMILLES), "familles,", len({t for f in FAMILLES for t in traits(f)}), "traits")
