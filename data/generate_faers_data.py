"""
generate_faers_data.py
======================
Generates synthetic FDA FAERS-style adverse event data and saves
it to a SQLite database at data/faers.db.

Run this FIRST before anything else:
    python data/generate_faers_data.py

Structure mirrors real FDA FAERS (FDA Adverse Event Reporting System):
    https://www.fda.gov/drugs/surveillance/questions-and-answers-fdas-adverse-event-reporting-system-faers
"""

import sqlite3
import random
import os
import numpy as np
import pandas as pd

random.seed(42)
np.random.seed(42)

# ── Reference data ────────────────────────────────────────────

DRUG_CLASSES = [
    'Oncology',
    'Cardiovascular',
    'Neurology',
    'Immunology'
]

# Drug name, drug class, base serious AE rate
DRUGS = [
    ('DrugA-Onc',   'Oncology',       0.55),
    ('DrugB-Onc',   'Oncology',       0.48),
    ('DrugC-Onc',   'Oncology',       0.50),
    ('DrugD-Card',  'Cardiovascular', 0.30),
    ('DrugE-Card',  'Cardiovascular', 0.28),
    ('DrugF-Neur',  'Neurology',      0.22),
    ('DrugG-Neur',  'Neurology',      0.25),
    ('DrugH-Imm',   'Immunology',     0.35),
    ('DrugI-Imm',   'Immunology',     0.32),
    ('DrugJ-Onc',   'Oncology',       0.52),
]

# Adverse events — Pneumonitis elevated in oncology drugs
ADVERSE_EVENTS = [
    ('Pneumonitis',         'Respiratory'),
    ('Nausea',              'Gastrointestinal'),
    ('Fatigue',             'General'),
    ('Neutropenia',         'Haematologic'),
    ('Rash',                'Dermatologic'),
    ('Diarrhoea',           'Gastrointestinal'),
    ('Hepatotoxicity',      'Hepatic'),
    ('Cardiotoxicity',      'Cardiovascular'),
    ('Peripheral Neuropathy','Neurological'),
    ('Hypersensitivity',    'Immunologic'),
]

# Pneumonitis is disproportionately reported with oncology drugs
PNEUMONITIS_DRUG_WEIGHTS = {
    'DrugA-Onc':  0.18,
    'DrugB-Onc':  0.15,
    'DrugC-Onc':  0.14,
    'DrugJ-Onc':  0.12,
    'DrugD-Card': 0.03,
    'DrugE-Card': 0.03,
    'DrugF-Neur': 0.02,
    'DrugG-Neur': 0.02,
    'DrugH-Imm':  0.05,
    'DrugI-Imm':  0.04,
}

AGE_GROUPS  = ['18-44', '45-64', '65-74', '75+']
SEX         = ['Male', 'Female', 'Unknown']
YEARS       = [2021, 2022, 2023]
OUTCOMES    = ['Serious', 'Non-Serious']
REPORT_TYPES = ['Spontaneous', 'Literature', 'Study']
COUNTRIES   = ['US', 'EU', 'Other']

# ── Generate reports ──────────────────────────────────────────
reports = []
for i in range(2000):
    drug_name, drug_class, base_serious = random.choice(DRUGS)

    # Adverse event — weighted toward Pneumonitis for oncology
    if drug_class == 'Oncology' and random.random() < PNEUMONITIS_DRUG_WEIGHTS[drug_name] * 3:
        ae_name, ae_soc = 'Pneumonitis', 'Respiratory'
    else:
        ae_name, ae_soc = random.choice(ADVERSE_EVENTS)

    # Outcome — oncology drugs have higher serious rate
    serious_prob = base_serious if drug_class == 'Oncology' else base_serious * 0.7
    outcome = 'Serious' if random.random() < serious_prob else 'Non-Serious'

    age_group   = random.choice(AGE_GROUPS)
    sex         = random.choices(SEX, weights=[0.48, 0.48, 0.04])[0]
    year        = random.choice(YEARS)
    report_type = random.choices(REPORT_TYPES, weights=[0.70, 0.20, 0.10])[0]
    country     = random.choices(COUNTRIES, weights=[0.55, 0.30, 0.15])[0]

    reports.append((
        f'R{i+1:05d}',
        drug_name,
        drug_class,
        ae_name,
        ae_soc,
        outcome,
        age_group,
        sex,
        year,
        report_type,
        country
    ))

# ── Write to SQLite ───────────────────────────────────────────
os.makedirs('data', exist_ok=True)
db_path = 'data/faers.db'
conn    = sqlite3.connect(db_path)
cur     = conn.cursor()

cur.executescript("""
DROP TABLE IF EXISTS adverse_events;

CREATE TABLE adverse_events (
    report_id     TEXT PRIMARY KEY,
    drug_name     TEXT,
    drug_class    TEXT,
    ae_name       TEXT,
    ae_soc        TEXT,
    outcome       TEXT,
    age_group     TEXT,
    sex           TEXT,
    report_year   INTEGER,
    report_type   TEXT,
    country       TEXT
);
""")

cur.executemany(
    "INSERT INTO adverse_events VALUES (?,?,?,?,?,?,?,?,?,?,?)",
    reports
)
conn.commit()
conn.close()

print(f"Database created: {db_path}")
print(f"  Total reports : 2,000")
print(f"  Drug classes  : {len(DRUG_CLASSES)}")
print(f"  Drugs         : {len(DRUGS)}")
print(f"  Adverse events: {len(ADVERSE_EVENTS)}")
