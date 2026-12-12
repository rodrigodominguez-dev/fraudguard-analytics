"""Verifica a execução e reconstrói métricas a partir das contagens."""
import json
from pathlib import Path
import nbformat
import numpy as np
from PIL import Image

nb = nbformat.read("FraudGuard.ipynb", as_version=4)
nbformat.validate(nb)
cells = [c for c in nb.cells if c.cell_type == "code"]
assert [c.execution_count for c in cells] == list(range(1, len(cells)+1))
assert all(c.outputs for c in cells)
assert not any(o.output_type == "error" for c in cells for o in c.outputs)
assert sum("image/png" in o.get("data", {}) for c in cells for o in c.outputs) >= 4
root = Path("resultados")
for name in ["exploracao", "matrizes", "curvas", "shap"]:
    with Image.open(root / (name + ".png")) as im:
        im.verify()
r = json.loads((root / "metricas.json").read_text(encoding="utf-8"))
assert len(r["shap"]) == 3
best = max(r["validacao"], key=lambda x: (x["f1"], x["recall"]))
assert r["escolha"] == [best["modelo"], best["limiar"]]
for split, label in [("validacao", "Validação"), ("teste", "Teste")]:
    rows = r[split]
    assert len(rows) == 6
    for m in r["shap"]:
        a, b = [x for x in rows if x["modelo"] == m]
        assert a["limiar"] == .5 and b["limiar"] == .3
        assert a["TP"] <= b["TP"] and a["FP"] <= b["FP"]
        assert a["ap"] == b["ap"] and a["roc_auc"] == b["roc_auc"]
    for x in rows:
        t, f, n, v = (x[k] for k in ["TP","FP","FN","TN"])
        assert [t+f+n+v, t+n] == r["partes"][label]
        assert 0 <= x["ap"] <= 1 and 0 <= x["roc_auc"] <= 1
        assert np.allclose([x["precisao"], x["recall"], x["f1"]],
                           [t/(t+f), t/(t+n), 2*t/(2*t+f+n)])
print(len(cells), "células executadas, quatro gráficos e doze avaliações validadas.")
