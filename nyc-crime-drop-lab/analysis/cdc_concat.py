"""Concatenate the per-year tallies from cdc_extract.py into data/cdc/all_years.csv."""
import pandas as pd, glob, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
A = pd.concat([pd.read_csv(f, dtype=str) for f in sorted(glob.glob('data/cdc/agg_*.csv'))])
A.to_csv('data/cdc/all_years.csv', index=False); print(len(A), 'rows')
