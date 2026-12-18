#!/usr/bin/env python3
import argparse
from pathlib import Path
import pandas as pd
import yaml

from config_loader import PROGRESS


def infer_columns(columns):
    normalized = {c.strip().lower(): c for c in columns}
    company_col = None
    role_col = None

    for low, original in normalized.items():
        if company_col is None and 'company' in low:
            company_col = original
        if role_col is None and any(token in low for token in ['position', 'title', 'role', 'job']):
            role_col = original

    if company_col is None or role_col is None:
        raise ValueError(
            f"Could not infer company/position columns. Found columns: {list(columns)}"
        )
    return company_col, role_col


def build_counter(csv_path: Path):
    df = pd.read_csv(csv_path)
    company_col, role_col = infer_columns(df.columns)

    df[company_col] = df[company_col].astype(str).str.strip()
    df[role_col] = df[role_col].astype(str).str.strip()
    df = df[(df[company_col] != '') & (df[role_col] != '')]

    counter = {}
    for company, group in df.groupby(company_col):
        positions = sorted(set(group[role_col].tolist()))
        counter[company] = {
            'distinct_positions_applied': len(positions),
            'positions': positions,
        }
    return counter


def main():
    parser = argparse.ArgumentParser(
        description='Create or refresh jobs_counter.yaml from applied_jobs.csv'
    )
    parser.add_argument('csv_path', nargs='?', default=str(PROGRESS / 'applied_jobs.csv'))
    parser.add_argument(
        '--output',
        default=str(PROGRESS / 'jobs_counter.yaml'),
        help='Output YAML path'
    )
    args = parser.parse_args()

    csv_path = Path(args.csv_path).expanduser().resolve()
    output_path = Path(args.output).expanduser().resolve()

    if not csv_path.exists():
        raise FileNotFoundError(f'CSV not found: {csv_path}')

    counter = build_counter(csv_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, 'w', encoding='utf-8') as f:
        yaml.safe_dump(counter, f, sort_keys=True, allow_unicode=True)

    print(f'Wrote {len(counter)} companies to {output_path}')


if __name__ == '__main__':
    main()