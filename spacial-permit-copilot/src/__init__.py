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
NER_MODEL_DIR = ROOT / "ner_model"
NER_TRAIN_JSON_PATH = DATA / "eval" / "ner_train_preview.json"
NER_F1_MD_PATH = DATA / "eval" / "ner_f1_results.md"
NER_F1_JSON_PATH = DATA / "eval" / "ner_f1_results.json"
NER_PANEL_MD_PATH = DATA / "eval" / "ner_eval_panel.md"
NER_PANEL_JSON_PATH = DATA / "eval" / "ner_eval_panel.json"
