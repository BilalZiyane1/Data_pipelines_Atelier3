"""Lance le pipeline de transformation : python transform.py"""
import argparse
from datetime import date

from pipeline.runner import run

def periods(kind, months):
    if kind in ("vue", "instantane", "table"):
        return ""
    names = [f"{m:%Y-%m}" for m in sorted(months)]
    return ", ".join(names) if len(names) <= 6 else f"{len(names)} mois, de {names[0]} à {names[-1]}"


def show(name, kind, months, rows):
    if kind == "vue":
        print(f"{name:<26} {kind:<11} toujours à jour")
    elif rows is None:
        print(f"{name:<26} {kind:<11} rien à faire")
    else:
        print(f"{name:<26} {kind:<11} {rows:>5} lignes   {periods(kind, months)}".rstrip())
        
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--date", type=date.fromisoformat, help="la date du passage, aujourd'hui par défaut")
    args = parser.parse_args()
    for r in run(args.date):
        show(*r)