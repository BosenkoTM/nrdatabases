"""Выполнение решений преподавателя на эталонном стенде: python3 tools/run_teacher.py lab01 [lab02 ...]"""
import sys, glob, os, re, time
import nbformat
from nbclient import NotebookClient
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for key in sys.argv[1:]:
    path = glob.glob(os.path.join(REPO, "teacher", key + "*_solution.ipynb"))[0]
    nb = nbformat.read(path, as_version=4)
    t = time.time()
    NotebookClient(nb, timeout=900, kernel_name="python3", allow_errors=True,
                   resources={"metadata": {"path": os.path.join(REPO, "teacher")}}).execute()
    for c in nb.cells:                      # строки хода копирования neo4j-admin в сохранённых выводах не нужны
        if c.cell_type == "code":
            for o in c.get("outputs", []):
                if o.output_type == "stream":
                    o.text = re.sub(r"\n?Files: \d+/\d+, data: +\d+\.\d+%", "", o.text)
            c.outputs = [o for o in c.get("outputs", []) if o.output_type != "stream" or o.text]
    nbformat.write(nb, path)
    errs = []
    for i, c in enumerate(nb.cells):
        if c.cell_type != "code": continue
        for o in c.get("outputs", []):
            txt = o.get("text", "") if o.output_type == "stream" else ""
            if o.output_type == "error" or (o.get("name") == "stderr" and any(k in txt.lower() for k in ("error", "exception", "failed", "not found", "denied", "no such", "cannot", "unknown"))):
                errs.append((i, (o.get("ename","") + " " + o.get("evalue","") + txt)[:300].replace("\n", " | ")))
    print(f"== {os.path.basename(path)}: {time.time()-t:.0f} s, cells with errors: {len(errs)}")
    for e in errs: print("  cell", e[0], ":", e[1])
