import contextlib
import io
import json
import os
import tempfile
import time
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
NB_PATH = PROJECT_ROOT / "notebooks" / "RescuePulse_AI_Kaggle_Notebook.ipynb"
OUT_LOG = PROJECT_ROOT / "notebooks" / "notebook_smoke_test.json"


def main():
    nb = json.loads(NB_PATH.read_text(encoding="utf-8"))
    ns = {"__name__": "__main__"}
    results = []
    orig_cwd = os.getcwd()
    t_total = time.perf_counter()

    with tempfile.TemporaryDirectory() as tmp_dir:
        os.chdir(tmp_dir)
        try:
            for idx, cell in enumerate(nb["cells"]):
                if cell.get("cell_type") != "code":
                    continue
                code = "".join(cell.get("source", []))
                buf = io.StringIO()
                t0 = time.perf_counter()
                with contextlib.redirect_stdout(buf):
                    exec(compile(code, f"<notebook_cell_{idx}>", "exec"), ns, ns)
                dt = round(time.perf_counter() - t0, 3)
                out_text = buf.getvalue().strip()
                results.append({
                    "cell_index": idx,
                    "duration_sec": dt,
                    "stdout": out_text,
                    "status": "passed",
                })
                # Store real executed stream output inside notebook cell for reviewers
                cell["execution_count"] = len(results)
                cell["outputs"] = (
                    [{"name": "stdout", "output_type": "stream", "text": [out_text + "\n"]}]
                    if out_text
                    else []
                )
        finally:
            os.chdir(orig_cwd)

    NB_PATH.write_text(json.dumps(nb, indent=2), encoding="utf-8")
    summary = {
        "notebook": str(NB_PATH),
        "total_code_cells_executed": len(results),
        "total_duration_sec": round(time.perf_counter() - t_total, 2),
        "environment": "Local Windows Python 3.12.10 against C:\\Users\\mrush\\Downloads\\petfinder-adoption-prediction",
        "kaggle_cloud_execution_status": "Not executed inside live Kaggle cloud container; KAGGLE_DIR fallback verified locally.",
        "cells": results,
    }
    OUT_LOG.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Executed {len(results)} code cells cleanly in {summary['total_duration_sec']}s")
    for r in results:
        print(f"--- Cell {r['cell_index']} ({r['duration_sec']}s) ---\n{r['stdout']}")


if __name__ == "__main__":
    main()
