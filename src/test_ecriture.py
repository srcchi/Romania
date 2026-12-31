"""Vérifie que réécrire etudes_zone.csv ne perd ni validation ni lieu :  python src/test_ecriture.py"""
import csv, tempfile
from pathlib import Path

import tppsr as t

OK = "attesté au point, confirmé par Sami"


def ligne(lieu, valeur, source, statut=t.STATUT):
    return dict(lieu=lieu, trait="f004", valeur=valeur, source=source, statut=statut, note="")


def valeurs():
    with open(t.ZONE, encoding="utf-8-sig", newline="") as f: return [(r["lieu"], r["valeur"]) for r in csv.DictReader(f)]


with tempfile.TemporaryDirectory() as d:
    t.ZONE, t.AJOUTS = Path(d) / "zone.csv", Path(d) / "lieux.csv"
    corrigee, autre = ligne("A, atlas sonore", "0", "AtlR 1", OK), ligne("B, atlas sonore", "1", "AtlS 2")
    t.ecrire(t.ZONE, [corrigee, autre, ligne("Ancien nom", "1", "AtlR 3")], encoding="utf-8-sig", fin="\r\n")
    t.ecrire_ajouts({l: ("1", "2", "FR") for l in ("A, atlas sonore", "B, atlas sonore", "Ancien nom")})

    # le script repropose 1 là où Sami a mis 0, avec une source écrite autrement ; il ne dit rien de B ; un lieu change de nom
    t.ecrire_zone([corrigee, autre, ligne("A, atlas sonore", "1", "AtlR 1, 9"), ligne("Nouveau nom", "1", "AtlR 3")], {"Nouveau nom": ("3", "4", "FR")})
    assert valeurs() == [("A, atlas sonore", "0"), ("B, atlas sonore", "1"), ("Nouveau nom", "1")], valeurs()
    assert set(t.lire_ajouts()) == {"A, atlas sonore", "B, atlas sonore", "Nouveau nom"}, t.lire_ajouts()

    avant = t.ZONE.read_bytes(), t.AJOUTS.read_bytes()
    try: t.ecrire_zone([autre])
    except SystemExit: pass
    else: raise AssertionError("une ligne validée a été perdue sans refus")
    assert avant == (t.ZONE.read_bytes(), t.AJOUTS.read_bytes())
print("écriture vérifiée")
