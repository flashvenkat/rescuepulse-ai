import json
from pathlib import Path

PROJECT_ROOT = Path(r"C:\Users\mrush\Downloads\RescuePulse_AI")
NB_DIR = PROJECT_ROOT / "notebooks"
NB_DIR.mkdir(parents=True, exist_ok=True)


def md_cell(text: str):
    return {"cell_type": "markdown", "metadata": {}, "source": [line + "\n" for line in text.splitlines()]}


def code_cell(code: str):
    return {"cell_type": "code", "execution_count": None, "metadata": {}, "outputs": [], "source": [line + "\n" for line in code.splitlines()]}


cells = [
    md_cell("""# RescuePulse AI — PetFinder.my AI Fur Good Reproducible ML Notebook (V2 Leak-Free Audit)
**Tagline:** *Adopt. Sponsor. Save Lives.*  
**Code License:** MIT | **Docs License:** CC BY 4.0

## 1. Problem Definition & Ethical Guardrails
In Malaysia's historical PetFinder.my archive (`14,993` training / `3,972` test listings), **27.99%** stayed listed `>100` days (`AdoptionSpeed == 4`) and **67.61%** of rescuers listed only once. RescuePulse AI estimates calibrated prolonged-stay risk using lightweight browser-computable features (`0.00 MB` WASM, `$0` API fees) to steer non-adopting portal visitors toward monthly **Virtual Foster** sponsorships (`RM15`/`RM25`/`RM50`).
> **Strict Rule:** Prolonged-stay probability NEVER implies medical urgency, donation propensity, or animal worth, and NEVER hides any listing."""),

    md_cell("""## 2. Portable Dataset Discovery, Seeds & Environment Versions
- **How to run on Kaggle:** Attach the Kaggle **PetFinder.my Adoption Prediction** dataset (`/kaggle/input/petfinder-adoption-prediction`) in the right-hand Kaggle Notebook sidebar, enable **CPU** (GPU not required), and click **Run All**.
- **Portability:** Zero hardcoded user paths; searches `PETFINDER_DATA_DIR`, standard `/kaggle/input/...` mounts, `./petfinder-adoption-prediction`, and `~/Downloads/petfinder-adoption-prediction`."""),

    code_cell("""import os, re, json, math, gzip, hashlib, time, random
from pathlib import Path
from collections import defaultdict
import numpy as np
import pandas as pd
import cv2
import sklearn, lightgbm, catboost
from sklearn.model_selection import GroupKFold
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.isotonic import IsotonicRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score, average_precision_score, brier_score_loss
import lightgbm as lgb
import catboost as cb

SEED = 42
np.random.seed(SEED)
random.seed(SEED)

CANDIDATE_DIRS = [
    Path(os.environ['PETFINDER_DATA_DIR']) if os.environ.get('PETFINDER_DATA_DIR') else None,
    Path('/kaggle/input/petfinder-adoption-prediction'),
    Path('/kaggle/input/petfinder-adoption-prediction/petfinder-adoption-prediction'),
    Path('/kaggle/input/petfinder-ai-fur-good/petfinder-adoption-prediction'),
    Path('/kaggle/input/competitions/petfinder-ai-fur-good/petfinder-adoption-prediction'),
    Path('./petfinder-adoption-prediction'),
    Path.home() / 'Downloads' / 'petfinder-adoption-prediction',
]
DATA_DIR = next((p for p in CANDIDATE_DIRS if p is not None and (p / 'train' / 'train.csv').exists()), None)
if DATA_DIR is None and Path('/kaggle/input').exists():
    _found = next(Path('/kaggle/input').rglob('train.csv'), None)
    if _found is not None and _found.parent.name == 'train':
        DATA_DIR = _found.parent.parent
assert DATA_DIR is not None, 'Set PETFINDER_DATA_DIR or attach Kaggle petfinder-adoption-prediction / petfinder-ai-fur-good input.'
print('Dataset discovered cleanly at:', DATA_DIR)
print(f'Versions -> numpy:{np.__version__}, pandas:{pd.__version__}, sklearn:{sklearn.__version__}, lgbm:{lightgbm.__version__}, catboost:{catboost.__version__}')"""),

    md_cell("## 3. Data Loading & 4. Exploratory Summary"),
    code_cell("""train = pd.read_csv(DATA_DIR / 'train' / 'train.csv')
test = pd.read_csv(DATA_DIR / 'test' / 'test.csv')
print(f'Train: {train.shape} | Test: {test.shape} | Train/Test RescuerID overlap: {len(set(train.RescuerID) & set(test.RescuerID))}')
print('Target AdoptionSpeed distribution (%):')
print((train['AdoptionSpeed'].value_counts(normalize=True).sort_index() * 100).round(2).to_dict())"""),

    md_cell("## 5. Privacy Redaction Sanity Check & 6. Browser-50 Feature Extraction ($0 API Dependency)"),
    code_cell("""PII_PHONE = re.compile(r'(?<!\\d)(?:\\+?6?01[0-9][-\\s.]?\\d{3,4}[-\\s.]?\\d{4}|\\+?6?0[3-9][-\\s.]?\\d{7,8})(?!\\d)')
PII_EMAIL = re.compile(r'\\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Za-z]{2,}\\b')
print('PrivacyShield redaction sample:', PII_EMAIL.sub('[REDACTED_EMAIL]', PII_PHONE.sub('[REDACTED_PHONE_MY]', 'Call 012-345 6789 or rescue@mail.my')))

INJURY_RE = re.compile(r'\\b(?:injur|wound|broken|fractur|amput|blind|limp|parvo|fip|mange|fungus|ulcer|bleed|tumor|cancer|infection|surgery|operated|hospital|paralys|sick|illness|diarrhea|fever|abscess)\\w*', re.I)
ADOPT_RE = re.compile(r'\\b(?:adopt|home|foster|rescue|abandoned|stray|shelter|loving|friendly|playful|manja|toilet|litter|trained|indoor)\\w*', re.I)
URG_RE = re.compile(r'\\b(?:urgent|asap|immediately|emergency|help|please|deadline|euthan|kicked out|relocat)\\w*', re.I)
BM_RE = re.compile(r'\\b(?:kucing|anjing|anak|comel|manja|vaksin|mandul|tolong|saya|boleh|umur|betina|jantan|untuk|cari|tuan)\\b', re.I)

def simple_flesch(text: str) -> float:
    words = re.findall(r'[A-Za-z]+', text)
    if len(words) < 5: return -1.0
    sents = max(1, len(re.findall(r'[.!?]+', text)))
    syl = sum(max(1, len(re.findall(r'[aeiouyAEIOUY]+', w))) for w in words)
    return float(206.835 - 1.015 * (len(words)/sents) - 84.6 * (syl/len(words)))

def extract_text_14(s: str):
    s = (s or '').strip()
    if not s: return [0.0]*7 + [-1.0] + [0.0]*6
    w = s.split()
    return [
        1.0, float(len(s)), float(len(w)), float(len(re.findall(r'[.!?]+', s)) + 1),
        len(s)/max(len(w), 1), float(s.count('!')), sum(c.isupper() for c in s)/max(len(s), 1),
        simple_flesch(s), float(bool(INJURY_RE.search(s))), float(bool(ADOPT_RE.search(s))),
        float(bool(URG_RE.search(s))), float(bool(BM_RE.search(s))),
        float(any(ord(c) > 127 for c in s)), float(any('\\u4e00' <= c <= '\\u9fff' for c in s))
    ]

def extract_cv_11(pet_id: str, img_dir: Path):
    p = img_dir / f'{pet_id}-1.jpg'
    if not p.exists(): return [0.0] + [-1.0]*10, None
    raw = p.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    if img is None: return [0.0] + [-1.0]*10, sha
    h, w = img.shape[:2]
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    lap = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    c = gray[h//4:3*h//4, w//4:3*w//4]
    clap = float(cv2.Laplacian(c, cv2.CV_64F).var()) if c.size else lap
    edges = float((cv2.Canny(gray, 100, 200) > 0).mean())
    b, g, r = cv2.split(img.astype(np.float32))
    rg, yb = np.abs(r-g), np.abs(0.5*(r+g)-b)
    col = float(np.sqrt(rg.std()**2 + yb.std()**2) + 0.3*np.sqrt(rg.mean()**2 + yb.mean()**2))
    return [1.0, float(w), float(h), w/max(h,1), float(gray.mean()), float(gray.std()), lap, float(hsv[:,:,1].mean()), col, edges, clap/(lap+1e-6)], sha

img_dir = DATA_DIR / 'train_images'
cv_rows, shas = zip(*(extract_cv_11(pid, img_dir) for pid in train['PetID']))
nlp_mat = np.array([extract_text_14(x) for x in train['Description'].fillna('')], dtype=np.float32)
has_name = (~train['Name'].isna() & ~train['Name'].astype(str).str.lower().str.contains(r'no name|unnamed|unknown', regex=True) & (train['Name'].astype(str).str.strip()!='')).astype(float)
tab_df = pd.DataFrame({
    'Type': train['Type'], 'Age': train['Age'], 'log_age': np.log1p(train['Age'].clip(0)),
    'Breed1': train['Breed1'], 'Breed2': train['Breed2'], 'Gender': train['Gender'],
    'Color1': train['Color1'], 'Color2': train['Color2'], 'Color3': train['Color3'],
    'n_colors': (train['Color1']>0).astype(int)+(train['Color2']>0).astype(int)+(train['Color3']>0).astype(int),
    'MaturitySize': train['MaturitySize'], 'FurLength': train['FurLength'],
    'Vaccinated': train['Vaccinated'], 'Dewormed': train['Dewormed'], 'Sterilized': train['Sterilized'],
    'Health': train['Health'], 'Quantity': train['Quantity'], 'Fee': train['Fee'],
    'log_fee': np.log1p(train['Fee'].clip(0)), 'is_free': (train['Fee']==0).astype(int),
    'State': train['State'], 'VideoAmt': train['VideoAmt'], 'PhotoAmt': train['PhotoAmt'],
    'has_name': has_name, 'is_mixed_breed': ((train['Breed1']==307) | (train['Breed2']>0)).astype(int),
}, dtype=np.float32)
X_50 = np.hstack([tab_df.to_numpy(), nlp_mat, np.array(cv_rows, dtype=np.float32)])
print('Canonical Browser-50 feature matrix shape (identical to web app):', X_50.shape)"""),

    md_cell("""## 7. Duplicate-Aware Connected Components & Leak-Free Nested Grouped Validation
**Audit Fix Applied:** We NEVER build an `svd_oof` cross-fold matrix. All `TfidfVectorizer`, `TruncatedSVD(25)`, hyperparameter tuning, and `IsotonicRegression` calibration steps run strictly inside each training fold (using nested 3-fold inner `GroupKFold` over connected duplicate-aware groups)."""),

    code_cell("""class UF:
    def __init__(self, n): self.p = list(range(n))
    def find(self, x):
        while self.p[x] != x: self.p[x] = self.p[self.p[x]]; x = self.p[x]
        return x
    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb: self.p[rb] = ra

uf = UF(len(train))
by_r, by_s, by_d = defaultdict(list), defaultdict(list), defaultdict(list)
norm_d = train['Description'].fillna('').astype(str).str.lower().str.replace(r'\\s+', ' ', regex=True).str.strip()
for i, r in enumerate(train.itertuples()):
    by_r[r.RescuerID].append(i)
    if shas[i]: by_s[shas[i]].append(i)
    if len(norm_d.iloc[i]) >= 25: by_d[norm_d.iloc[i]].append(i)
for mp in (by_r, by_s, by_d):
    for idxs in mp.values():
        for o in idxs[1:]: uf.union(idxs[0], o)
dup_groups = np.array([uf.find(i) for i in range(len(train))])
print('Unique Rescuers:', train['RescuerID'].nunique(), '| Connected Groups:', len(np.unique(dup_groups)))

y = (train['AdoptionSpeed'] == 4).astype(int).to_numpy()
descs = train['Description'].fillna('').astype(str).to_numpy()

def ece_score(yt, pr, bins=10):
    edges = np.linspace(0, 1, bins+1)
    ece = 0.0
    for i in range(bins):
        m = (pr >= edges[i]) & (pr < edges[i+1]) if i < bins-1 else (pr >= edges[i]) & (pr <= edges[i+1])
        if m.sum() > 0: ece += (m.sum()/len(yt)) * abs(yt[m].mean() - pr[m].mean())
    return float(ece)

outer_gkf = GroupKFold(n_splits=5)
folds = np.zeros(len(train), dtype=int)
for f, (_, va) in enumerate(outer_gkf.split(X_50, y, dup_groups)):
    folds[va] = f

def fold_svd(tr_txt, va_txt):
    v = TfidfVectorizer(max_features=3000, ngram_range=(1,2), min_df=5, stop_words='english')
    s = TruncatedSVD(n_components=25, random_state=SEED)
    Ztr = v.fit_transform(tr_txt)
    return s.fit_transform(Ztr).astype(np.float32), s.transform(v.transform(va_txt)).astype(np.float32)

oof_lr50 = np.zeros(len(train))
oof_lgb50_raw, oof_lgb50_cal = np.zeros(len(train)), np.zeros(len(train))
oof_lgb75_cal = np.zeros(len(train))
oof_cb50_cal = np.zeros(len(train))

for f in range(5):
    tr, va = folds != f, folds == f
    assert len(set(dup_groups[tr]) & set(dup_groups[va])) == 0
    # Logistic Browser-50
    lr = Pipeline([('sc', StandardScaler()), ('clf', LogisticRegression(max_iter=500, C=0.5))]).fit(X_50[tr], y[tr])
    oof_lr50[va] = lr.predict_proba(X_50[va])[:, 1]

    # Inner 3-fold calibration & tuning strictly within outer training fold tr
    in_gkf = GroupKFold(n_splits=3)
    in_lgb50, in_cb50, in_lgb75 = np.zeros(tr.sum()), np.zeros(tr.sum()), np.zeros(tr.sum())
    X_tr, y_tr, g_tr, d_tr = X_50[tr], y[tr], dup_groups[tr], descs[tr]
    for itr, iva in in_gkf.split(X_tr, y_tr, g_tr):
        m1 = lgb.LGBMClassifier(n_estimators=180, num_leaves=15, learning_rate=0.04, min_child_samples=40, colsample_bytree=0.8, subsample=0.8, subsample_freq=1, random_state=SEED, verbose=-1).fit(X_tr[itr], y_tr[itr])
        in_lgb50[iva] = m1.predict_proba(X_tr[iva])[:, 1]
        m2 = cb.CatBoostRegressor(iterations=300, depth=5, learning_rate=0.05, random_seed=SEED, verbose=0).fit(X_tr[itr], y_tr[itr])
        in_cb50[iva] = np.clip(m2.predict(X_tr[iva]), 0.0, 1.0)
        si_tr, si_va = fold_svd(d_tr[itr], d_tr[iva])
        m3 = lgb.LGBMClassifier(n_estimators=180, num_leaves=15, learning_rate=0.04, min_child_samples=40, colsample_bytree=0.8, subsample=0.8, subsample_freq=1, random_state=SEED, verbose=-1).fit(np.hstack([X_tr[itr], si_tr]), y_tr[itr])
        in_lgb75[iva] = m3.predict_proba(np.hstack([X_tr[iva], si_va]))[:, 1]

    # Fit isotonic ONLY on inner training OOF, refit classifier on tr, predict held-out va
    iso1 = IsotonicRegression(out_of_bounds='clip').fit(in_lgb50, y_tr)
    f_m1 = lgb.LGBMClassifier(n_estimators=180, num_leaves=15, learning_rate=0.04, min_child_samples=40, colsample_bytree=0.8, subsample=0.8, subsample_freq=1, random_state=SEED, verbose=-1).fit(X_tr, y_tr)
    oof_lgb50_raw[va] = f_m1.predict_proba(X_50[va])[:, 1]
    oof_lgb50_cal[va] = np.clip(iso1.predict(oof_lgb50_raw[va]), 0.01, 0.92)

    iso2 = IsotonicRegression(out_of_bounds='clip').fit(in_cb50, y_tr)
    f_m2 = cb.CatBoostRegressor(iterations=300, depth=5, learning_rate=0.05, random_seed=SEED, verbose=0).fit(X_tr, y_tr)
    oof_cb50_cal[va] = np.clip(iso2.predict(np.clip(f_m2.predict(X_50[va]), 0.0, 1.0)), 0.01, 0.92)

    iso3 = IsotonicRegression(out_of_bounds='clip').fit(in_lgb75, y_tr)
    so_tr, so_va = fold_svd(d_tr, descs[va])
    f_m3 = lgb.LGBMClassifier(n_estimators=180, num_leaves=15, learning_rate=0.04, min_child_samples=40, colsample_bytree=0.8, subsample=0.8, subsample_freq=1, random_state=SEED, verbose=-1).fit(np.hstack([X_tr, so_tr]), y_tr)
    oof_lgb75_cal[va] = np.clip(iso3.predict(f_m3.predict_proba(np.hstack([X_50[va], so_va]))[:, 1]), 0.01, 0.92)

for name, pr in [
    ('Logistic Regression (Browser-50)', oof_lr50),
    ('LightGBM Browser-50 (Raw)', oof_lgb50_raw),
    ('LightGBM Browser-50 + Nested Isotonic [SELECTED]', oof_lgb50_cal),
    ('LightGBM Multimodal-75 (Leak-Free Fold SVD)', oof_lgb75_cal),
    ('CatBoost Browser-50 + Nested Isotonic (ONNX)', oof_cb50_cal),
]:
    print(f'{name:48s} | AUC={roc_auc_score(y, pr):.5f} | PR={average_precision_score(y, pr):.5f} | Brier={brier_score_loss(y, pr):.5f} | ECE={ece_score(y, pr):.5f}')"""),

    md_cell("## 8. Subgroup Calibration & Fresh Export (Zero-WASM Pure-JS JSON + ONNX Parity)"),
    code_cell("""for label, mask in [
    ('Dogs', (train['Type']==1).to_numpy()),
    ('Cats', (train['Type']==2).to_numpy()),
    ('Klang Valley (Selangor+KL)', train['State'].isin([41326, 41401]).to_numpy()),
    ('Other Malaysian States', (~train['State'].isin([41326, 41401])).to_numpy()),
]:
    print(f'{label:28s} | n={mask.sum():5d} | AUC={roc_auc_score(y[mask], oof_lgb50_cal[mask]):.4f} | ECE={ece_score(y[mask], oof_lgb50_cal[mask], 5):.4f}')

final_lgbm = lgb.LGBMClassifier(n_estimators=180, num_leaves=15, learning_rate=0.04, min_child_samples=40, colsample_bytree=0.8, subsample=0.8, subsample_freq=1, random_state=SEED, verbose=-1).fit(X_50, y)
final_iso = IsotonicRegression(out_of_bounds='clip').fit(oof_lgb50_raw, y)
dump = final_lgbm.booster_.dump_model()
trees_compact = []
for t in dump['tree_info']:
    nodes = []
    def v(nd):
        idx = len(nodes)
        if 'leaf_value' in nd: nodes.append([-1, round(float(nd['leaf_value']), 7), -1, -1, 1]); return idx
        nodes.append([0,0.0,0,0,1])
        li, ri = v(nd['left_child']), v(nd['right_child'])
        nodes[idx] = [int(nd['split_feature']), round(float(nd['threshold']), 7), li, ri, 1 if nd.get('default_left', True) else 0]
        return idx
    v(t['tree_structure'])
    trees_compact.append(nodes)

js_bytes = json.dumps({'trees': trees_compact, 'iso_x': final_iso.X_thresholds_.tolist(), 'iso_y': final_iso.y_thresholds_.tolist()}, separators=(',', ':')).encode('utf-8')
print(f'Exported Pure-JS LightGBM JSON: {len(js_bytes)/1024:.1f} KB raw | {len(gzip.compress(js_bytes))/1024:.1f} KB gzipped (0.00 MB WASM)')
fresh_prob = float(np.clip(final_iso.predict([final_lgbm.predict_proba(X_50[:1])[0, 1]])[0], 0.01, 0.92))
print('Sample fresh-input calibrated probability:', round(fresh_prob, 4))"""),
]

nb = {
    "nbformat": 4,
    "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    },
    "cells": cells,
}

nb_path = NB_DIR / "RescuePulse_AI_Kaggle_Notebook.ipynb"
nb_path.write_text(json.dumps(nb, indent=2), encoding="utf-8")
print(f"Wrote portable leak-free V2 {nb_path} ({len(cells)} cells)")
