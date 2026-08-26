from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
CLAUSES_PATH = DATA / "mini_code" / "clauses.json"
FACTS_PATH = DATA / "floor_plans" / "unit_a_facts.json"
GOLDEN_PATH = DATA / "eval" / "golden.json"
RECALL_MD_PATH = DATA / "eval" / "recall_results.md"
RECALL_JSON_PATH = DATA / "eval" / "recall_results.json"
EMBED_PCA_PATH = DATA / "eval" / "embed_pca.png"
REVIEW_MD_PATH = DATA / "eval" / "review_results.md"
REVIEW_JSON_PATH = DATA / "eval" / "review_results.json"
