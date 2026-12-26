"""Build the starter library: python tools/authoring/build.py [filter]"""
import importlib
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

wanted = sys.argv[1] if len(sys.argv) > 1 else ""
count = 0
for f in sorted(HERE.glob("p_*.py")):
    if wanted and wanted not in f.stem:
        continue
    mod = importlib.import_module(f.stem)
    for pack in mod.build():
        out = pack.write()
        qs = sum(len(s["questions"]) for s in pack.d["sections"])
        print(f"wrote {out.relative_to(HERE.parents[1])} ({qs} questions)")
        count += 1
print(f"{count} packs written")
