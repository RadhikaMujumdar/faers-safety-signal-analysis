# FDA FAERS Adverse Event Safety Signal Analysis

**Portfolio project — Radhika Mujumdar**  
Pharmacovigilance analysis of FDA FAERS-style adverse event data using PRR methodology, SQL, and Python.

---

## Overview

| Item | Detail |
|---|---|
| Dataset | Synthetic FDA FAERS-style adverse event reports (2,000 records) |
| Structure | Mirrors real FDA FAERS data (fda.gov/drugs/surveillance/faers) |
| Tools | Python, SQLite, Pandas, Matplotlib, Seaborn |
| Skills demonstrated | Pharmacovigilance, PRR signal detection, SQL stratification, data visualization |

> **Note:** Synthetically generated for portfolio purposes. No real patient data is used.

---

## Key Findings

- **Oncology** had the highest serious AE rate at **~51%** — well above all other drug classes
- **Simulated pneumonitis signal recovered** in oncology drug class (PRR range **1.6–2.9**); 3 of 4 oncology drugs exceeded the signal threshold of PRR ≥ 2.0
- **No consistent age pattern:** serious AE rates were highest in the 45–64 group for both sexes (~35%), but differences were small
- Serious AE rates remained consistently elevated in oncology drugs across all three reporting years (2021–2023)
- **Data is synthetic:** the pneumonitis signal was built into the generated data, so results validate the method and do not describe real drugs

---

## PRR Methodology

The **Proportional Reporting Ratio (PRR)** is a standard pharmacovigilance disproportionality measure used to detect safety signals in spontaneous reporting databases such as FDA FAERS.

**Formula:**

```
PRR = [a / (a + b)] / [c / (c + d)]

Where:
  a = reports of target AE with drug of interest
  b = reports of other AEs with drug of interest
  c = reports of target AE with all other drugs
  d = reports of other AEs with all other drugs
```

**Signal threshold:** PRR ≥ 2.0 with ≥ 3 reports is considered a potential safety signal.

---

## Project Structure

```
faers-safety-signal-analysis/
├── data/
│   ├── generate_faers_data.py    # Generates synthetic SQLite database
│   └── faers.db                  # Auto-generated — not committed to Git
├── sql/
│   └── faers_queries.sql         # All 6 SQL queries with comments and insights
├── outputs/
│   └── faers_dashboard.png       # 4-panel Matplotlib/Seaborn dashboard
├── analysis.py                   # Main analysis script (SQL + PRR + dashboard)
├── requirements.txt
└── README.md
```

---

## How to Run

**1. Clone and install**
```bash
git clone https://github.com/RadhikaMujumdar/faers-safety-signal-analysis.git
cd faers-safety-signal-analysis
pip install -r requirements.txt
```

**2. Generate the database**
```bash
python data/generate_faers_data.py
```

**3. Run the analysis and build the dashboard**
```bash
python analysis.py
```

---

## SQL Queries Covered

| # | Query | Insight |
|---|---|---|
| 1 | Serious AE rate by drug class | Oncology highest at ~51% |
| 2 | AE frequency by System Organ Class | Pneumonitis concentrated in Respiratory SOC |
| 3 | Serious AE rate by age group and sex | Highest in 45–64 for both sexes; no consistent trend |
| 4 | Year-over-year trends by drug class | Oncology consistently highest 2021–2023 |
| 5 | Pneumonitis reports by drug (PRR input) | Oncology drugs PRR range 1.6–2.9 |
| 6 | Oncology drug safety profile summary | Drug-level breakdown of serious AEs |

---

## Dashboard

![FAERS Safety Signal Dashboard](outputs/faers_dashboard.png)

---

## About

Built to demonstrate pharmacovigilance and healthcare data analysis skills: synthetic FAERS data generation → SQL stratification → PRR disproportionality analysis → safety signal detection → dashboard visualization. Dataset mirrors real FDA FAERS structure and analytical methodology used in post-market drug safety surveillance.
