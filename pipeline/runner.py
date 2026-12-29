"""L'ossature du pipeline de transformation : contrat, plan, calcul, publication."""
from datetime import date

from pipeline.contract import check
from pipeline.graph import check_graph, load_models, order
from pipeline.materialize import materialize
from pipeline.store import connect

MONTHS = """SELECT DISTINCT split_part(indicator, '_', 1), date_trunc('month', period)::DATE
            FROM amont.interface_observations"""


def all_months(con):
    """Tous les mois connus de l'amont, famille par famille."""
    months = {}
    for family, month in con.execute(MONTHS).fetchall():
        months.setdefault(family, set()).add(month)
    return months
def run(run_date=None, database=None):
    con = connect(database)
    check(con)                                                         # 1. le contrat, avant tout calcul
    models = load_models()
    check_graph(models)                                                # 2. le graphe
    known = set().union(*all_months(con).values())
    results = []
    for name in order(models):
        kind = models[name]["materialisation"]
        rows = materialize(con, models[name], models[name]["sql"], known, run_date or date.today(), full=True)   # 3.
        results.append((name, kind, known, rows))
    con.close()
    return results