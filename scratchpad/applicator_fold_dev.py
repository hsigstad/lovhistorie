import sys, io, contextlib
from pathlib import Path
from source.scrape import apply_fold as A
out = Path(sys.argv[1]); D = Path("scratchpad/apply_dev")
for dk in sorted(p.name for p in D.iterdir() if p.is_dir()):
    for it in sorted((D/dk).glob("it*")):
        if (it/"results.json").exists():
            A.fold(it/"meta.json", it/"results.json", out)
