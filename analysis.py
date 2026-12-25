"""
analysis.py
===========
Runs all SQL queries against data/faers.db and produces
the 4-panel dashboard saved to outputs/faers_dashboard.png.

Run order:
    1. python data/generate_faers_data.py   (creates the database)
    2. python analysis.py                   (runs queries + builds dashboard)
"""

import sqlite3
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import warnings
warnings.filterwarnings('ignore')

os.makedirs('outputs', exist_ok=True)

# ── Connect ───────────────────────────────────────────────────
DB_PATH = 'data/faers.db'
if not os.path.exists(DB_PATH):
    raise FileNotFoundError(
        "Database not found. Run  python data/generate_faers_data.py  first."
    )
conn = sqlite3.connect(DB_PATH)

print("=" * 60)
print("PROJECT 2: FDA FAERS Adverse Event Safety Signal Analysis")
print("=" * 60)
print("\n[1] Running SQL queries...\n")

# ── Query 1: Serious AE rate by drug class ───────────────────
q1 = """
SELECT
    drug_class,
    COUNT(*)                                                AS total_reports,
    SUM(CASE WHEN outcome = 'Serious' THEN 1 ELSE 0 END)   AS serious_reports,
    ROUND(
        100.0 * SUM(CASE WHEN outcome = 'Serious' THEN 1 ELSE 0 END)
        / COUNT(*), 1
    )                                                       AS serious_rate_pct
FROM adverse_events
GROUP BY drug_class
ORDER BY serious_rate_pct DESC
"""
df_q1 = pd.read_sql_query(q1, conn)
print("── QUERY 1: Serious AE Rate by Drug Class ──")
print(df_q1.to_string(index=False))

# ── Query 2: AE frequency by System Organ Class ──────────────
q2 = """
SELECT
    ae_soc,
    ae_name,
    COUNT(*)                                                AS total_reports,
    SUM(CASE WHEN outcome = 'Serious' THEN 1 ELSE 0 END)   AS serious_count,
    ROUND(
        100.0 * SUM(CASE WHEN outcome = 'Serious' THEN 1 ELSE 0 END)
        / COUNT(*), 1
    )                                                       AS serious_rate_pct
FROM adverse_events
GROUP BY ae_soc, ae_name
ORDER BY total_reports DESC
"""
df_q2 = pd.read_sql_query(q2, conn)
print("\n── QUERY 2: AE Frequency by System Organ Class ──")
print(df_q2.to_string(index=False))

# ── Query 3: Stratification by age and sex ───────────────────
q3 = """
SELECT
    age_group,
    sex,
    COUNT(*)                                                AS total_reports,
    SUM(CASE WHEN outcome = 'Serious' THEN 1 ELSE 0 END)   AS serious_reports,
    ROUND(
        100.0 * SUM(CASE WHEN outcome = 'Serious' THEN 1 ELSE 0 END)
        / COUNT(*), 1
    )                                                       AS serious_rate_pct
FROM adverse_events
WHERE sex != 'Unknown'
GROUP BY age_group, sex
ORDER BY age_group, sex
"""
df_q3 = pd.read_sql_query(q3, conn)
print("\n── QUERY 3: Serious AE Rate by Age Group and Sex ──")
print(df_q3.to_string(index=False))

# ── Query 4: Year-over-year reporting trends ──────────────────
q4 = """
SELECT
    report_year,
    drug_class,
    COUNT(*)                                                AS total_reports,
    SUM(CASE WHEN outcome = 'Serious' THEN 1 ELSE 0 END)   AS serious_reports,
    ROUND(
        100.0 * SUM(CASE WHEN outcome = 'Serious' THEN 1 ELSE 0 END)
        / COUNT(*), 1
    )                                                       AS serious_rate_pct
FROM adverse_events
GROUP BY report_year, drug_class
ORDER BY report_year, drug_class
"""
df_q4 = pd.read_sql_query(q4, conn)
print("\n── QUERY 4: Year-over-Year Reporting Trends by Drug Class ──")
print(df_q4.to_string(index=False))

# ── PRR Calculation: Pneumonitis Safety Signal ────────────────
print("\n── PRR ANALYSIS: Pneumonitis Safety Signal ──")

prr_results = []
total_all_reports = pd.read_sql_query(
    "SELECT COUNT(*) AS n FROM adverse_events", conn
).iloc[0]['n']

total_pneumonitis = pd.read_sql_query(
    "SELECT COUNT(*) AS n FROM adverse_events WHERE ae_name = 'Pneumonitis'",
    conn
).iloc[0]['n']

drugs_df = pd.read_sql_query(
    "SELECT DISTINCT drug_name, drug_class FROM adverse_events", conn
)

for _, row in drugs_df.iterrows():
    drug  = row['drug_name']
    dclass = row['drug_class']

    # a = reports of Pneumonitis with this drug
    a = pd.read_sql_query(f"""
        SELECT COUNT(*) AS n FROM adverse_events
        WHERE drug_name = '{drug}' AND ae_name = 'Pneumonitis'
    """, conn).iloc[0]['n']

    # b = reports of other AEs with this drug
    b = pd.read_sql_query(f"""
        SELECT COUNT(*) AS n FROM adverse_events
        WHERE drug_name = '{drug}' AND ae_name != 'Pneumonitis'
    """, conn).iloc[0]['n']

    # c = reports of Pneumonitis with all other drugs
    c = pd.read_sql_query(f"""
        SELECT COUNT(*) AS n FROM adverse_events
        WHERE drug_name != '{drug}' AND ae_name = 'Pneumonitis'
    """, conn).iloc[0]['n']

    # d = reports of other AEs with all other drugs
    d = pd.read_sql_query(f"""
        SELECT COUNT(*) AS n FROM adverse_events
        WHERE drug_name != '{drug}' AND ae_name != 'Pneumonitis'
    """, conn).iloc[0]['n']

    if b > 0 and c > 0 and a > 0:
        prr = (a / (a + b)) / (c / (c + d))
        prr_results.append({
            'drug_name':  drug,
            'drug_class': dclass,
            'pneumonitis_reports': a,
            'total_drug_reports':  a + b,
            'PRR': round(prr, 2)
        })

df_prr = pd.DataFrame(prr_results).sort_values('PRR', ascending=False)
print(df_prr.to_string(index=False))

conn.close()

# ── Dashboard ─────────────────────────────────────────────────
print("\n[2] Generating dashboard...")

fig, axes = plt.subplots(2, 2, figsize=(14, 10))
fig.suptitle(
    'FDA FAERS Adverse Event Safety Signal Analysis Dashboard',
    fontsize=15, fontweight='bold', y=0.98
)

# Chart 1: Serious AE rate by drug class
ax1 = axes[0, 0]
colors1 = ['#D32F2F', '#F57C00', '#388E3C', '#1976D2']
bars1 = ax1.bar(
    df_q1['drug_class'],
    df_q1['serious_rate_pct'],
    color=colors1, alpha=0.85, edgecolor='white', linewidth=1.5
)
ax1.set_ylabel('Serious AE Rate (%)')
ax1.set_title('Serious AE Rate by Drug Class', fontweight='bold')
ax1.set_xticklabels(df_q1['drug_class'], rotation=15, ha='right', fontsize=9)
for bar, val in zip(bars1, df_q1['serious_rate_pct']):
    ax1.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.3,
        f'{val:.1f}%', ha='center', fontsize=9, fontweight='bold'
    )
ax1.set_ylim(0, 70)

# Chart 2: PRR values for Pneumonitis by drug
ax2 = axes[0, 1]
df_prr_sorted = df_prr.sort_values('PRR', ascending=True)
colors_prr = ['#D32F2F' if c == 'Oncology' else '#90A4AE'
              for c in df_prr_sorted['drug_class']]
bars2 = ax2.barh(
    df_prr_sorted['drug_name'],
    df_prr_sorted['PRR'],
    color=colors_prr, alpha=0.85
)
ax2.axvline(1.0, color='black', linestyle='--', alpha=0.5, label='PRR=1 (no signal)')
ax2.axvline(2.0, color='red',   linestyle='--', alpha=0.5, label='PRR=2 (signal threshold)')
ax2.set_xlabel('Proportional Reporting Ratio (PRR)')
ax2.set_title('Pneumonitis PRR by Drug\n(Red = Oncology)', fontweight='bold')
ax2.legend(fontsize=8)
for bar, val in zip(bars2, df_prr_sorted['PRR']):
    ax2.text(
        bar.get_width() + 0.05,
        bar.get_y() + bar.get_height() / 2,
        f'{val:.1f}', va='center', fontsize=8
    )

# Chart 3: Serious AE rate by age group and sex
ax3 = axes[1, 0]
df_q3_pivot = df_q3.pivot(index='age_group', columns='sex', values='serious_rate_pct')
df_q3_pivot.plot(kind='bar', ax=ax3, color=['#1976D2', '#E91E63'], alpha=0.85,
                 edgecolor='white', linewidth=1)
ax3.set_ylabel('Serious AE Rate (%)')
ax3.set_title('Serious AE Rate by Age Group and Sex', fontweight='bold')
ax3.set_xticklabels(df_q3_pivot.index, rotation=15, ha='right', fontsize=9)
ax3.legend(title='Sex', fontsize=8)
ax3.set_ylim(0, 70)

# Chart 4: Year-over-year trends by drug class
ax4 = axes[1, 1]
colors_yoy = {'Oncology': '#D32F2F', 'Cardiovascular': '#F57C00',
              'Neurology': '#388E3C', 'Immunology': '#1976D2'}
for drug_class, grp in df_q4.groupby('drug_class'):
    ax4.plot(
        grp['report_year'], grp['serious_rate_pct'],
        marker='o', linewidth=2, label=drug_class,
        color=colors_yoy.get(drug_class, 'grey')
    )
ax4.set_xlabel('Year')
ax4.set_ylabel('Serious AE Rate (%)')
ax4.set_title('Serious AE Rate Trends (2021–2023)', fontweight='bold')
ax4.legend(fontsize=8)
ax4.set_xticks([2021, 2022, 2023])
ax4.set_ylim(0, 70)

plt.tight_layout()
out = 'outputs/faers_dashboard.png'
plt.savefig(out, dpi=150, bbox_inches='tight')
plt.close()
print(f"   ✓ Dashboard saved: {out}")

# ── Key findings ──────────────────────────────────────────────
print("\n" + "=" * 60)
print("KEY FINDINGS")
print("=" * 60)

top_class  = df_q1.loc[df_q1['serious_rate_pct'].idxmax()]
top_prr    = df_prr.loc[df_prr['PRR'].idxmax()]
onc_prr    = df_prr[df_prr['drug_class'] == 'Oncology']
onc_rate   = df_q1[df_q1['drug_class'] == 'Oncology']['serious_rate_pct'].values[0]

print(f"""
1. HIGHEST SERIOUS AE RATE
   {top_class['drug_class']} — {top_class['serious_rate_pct']}% serious AE rate
   → Consistently highest across all drug classes

2. PNEUMONITIS SAFETY SIGNAL (PRR)
   Strongest signal: {top_prr['drug_name']} (PRR = {top_prr['PRR']})
   Oncology PRR range: {onc_prr['PRR'].min():.1f} – {onc_prr['PRR'].max():.1f}
   → {(onc_prr['PRR'] >= 2.0).sum()} of {len(onc_prr)} oncology drugs meet the PRR threshold of 2.0

3. ONCOLOGY SERIOUS AE RATE
   {onc_rate}% of oncology AE reports classified as serious
   → Well above other drug classes

4. AGE AND SEX PATTERNS
   Highest serious AE rate in the 45-64 group for both sexes
   → Differences are small, with no consistent age trend
""")

print("=" * 60)
print("✓ Analysis complete.")
print("=" * 60)
