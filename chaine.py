"""Les trois pipelines, de la source aux indicateurs : python chaine.py --from 2026-12-17 --to 2026-12-18"""
import argparse
import subprocess
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--from", dest="start", required=True)
parser.add_argument("--to", dest="end", required=True)
args = parser.parse_args()

PROJECT_DIR = Path(__file__).resolve().parent
ATELIER1_DIR = (PROJECT_DIR / "../../../Atelier1/atelier1_fourni/atelier1").resolve()
ATELIER2_DIR = (PROJECT_DIR / "../../../Atelier2/atelier2_fourni/atelier2").resolve()

STEPS = [
    ("1. Ingestion (atelier 1)", ["ingest.py", "--from", args.start, "--to", args.end], ATELIER1_DIR),
    ("2. Préparation et qualité (atelier 2)", ["prepare.py"], ATELIER2_DIR),
    ("3. Transformation (atelier 3)", ["transform.py", "--date", args.end], PROJECT_DIR),
    ("4. Incrémental et recalcul complet : même résultat ?", ["verifier.py"], PROJECT_DIR),
]
for title, command, folder in STEPS:
    print(f"\n{title}", flush=True)
    subprocess.run([sys.executable, *command], cwd=folder, check=True)