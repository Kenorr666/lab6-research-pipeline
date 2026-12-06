import argparse, json, time, hashlib
from pathlib import Path
from contextlib import nullcontext
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import f1_score
from sklearn.model_selection import train_test_split

parser = argparse.ArgumentParser()
parser.add_argument('--no-mlflow', action='store_true')
args = parser.parse_args()
if not args.no_mlflow:
    import mlflow
    import mlflow.sklearn
    mlflow.set_tracking_uri('file:' + str(Path('mlruns').resolve()))
    mlflow.set_experiment('coupled-water-flow-risk')
file = Path('data/experiment_data.csv')
df = pd.read_csv(file)
X = df[['rain_mm', 'conductivity_m_day', 'head_diff_m', 'control_fraction']]
y = df['target']
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)
sha = hashlib.sha256(file.read_bytes()).hexdigest()
rows = []
for name, trees, depth in [('rf-baseline',100,10), ('rf-deep',200,20), ('rf-shallow',50,5)]:
    with (nullcontext() if args.no_mlflow else mlflow.start_run(run_name=name)):
        params = dict(n_estimators=trees, max_depth=depth, random_state=42, n_jobs=1)
        model = RandomForestClassifier(**params)
        start = time.perf_counter()
        model.fit(X_train, y_train)
        elapsed = time.perf_counter() - start
        score = f1_score(y_test, model.predict(X_test), average='weighted')
        row = dict(run=name, n_estimators=trees, max_depth=depth, f1_score=float(score), train_seconds=elapsed)
        rows.append(row)
        if not args.no_mlflow:
            mlflow.log_params({**params, 'test_size':0.2, 'split_seed':42, 'threshold_m':0.25, 'data_sha256':sha})
            mlflow.log_metrics({'f1_score':score, 'train_seconds':elapsed})
            mlflow.sklearn.log_model(model, 'model')
        print(f'{name}: F1={score:.4f}; training={elapsed:.4f} s')
Path('results').mkdir(exist_ok=True)
pd.DataFrame(rows).to_csv('results/metrics.csv', index=False)
Path('results/run_info.json').write_text(json.dumps({'data_sha256':sha, 'n_rows':len(df), 'train_rows':len(X_train), 'test_rows':len(X_test), 'mlflow_enabled':not args.no_mlflow}, indent=2))
