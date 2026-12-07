"""Write the labeled SYNTHETIC demo dataset to data/synthetic/."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from s2turb.synthetic import make_synthetic_matchups

out = Path(__file__).resolve().parents[1] / "data" / "synthetic" / "SYNTHETIC_matchups_DEMO_ONLY.csv"
make_synthetic_matchups().to_csv(out, index=False)
print(f"Wrote {out}  (SYNTHETIC, for pipeline testing only)")
