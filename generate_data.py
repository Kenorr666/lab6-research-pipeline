import numpy as np
import pandas as pd
from pathlib import Path
rng = np.random.default_rng(42)
n = 120
rain = rng.uniform(5, 80, n)
conductivity = rng.uniform(0.1, 2.0, n)
head = rng.uniform(0.2, 2.5, n)
control = rng.uniform(0, 1, n)
# Synthetic error proxy, not a calibrated physical model or measured RMSE.
error = 0.07 + 0.003*rain + 0.10*head - 0.06*conductivity - 0.08*control + rng.normal(0, 0.035, n)
error = np.maximum(error, 0)
df = pd.DataFrame({'rain_mm': rain, 'conductivity_m_day': conductivity,
                   'head_diff_m': head, 'control_fraction': control,
                   'rmse_proxy_m': error, 'target': (error >= 0.25).astype(int)})
Path('data').mkdir(exist_ok=True)
df.to_csv('data/experiment_data.csv', index=False, float_format='%.8f')
print(f'Rows: {len(df)}; classes: {df.target.value_counts().sort_index().to_dict()}')
