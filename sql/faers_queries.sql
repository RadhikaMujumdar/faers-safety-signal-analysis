-- ================================================================
-- FDA FAERS Adverse Event Safety Signal Analysis
-- Radhika Mujumdar | Portfolio Project
-- ================================================================
-- Database : data/faers.db  (SQLite)
-- Table    : adverse_events
-- Run via  : analysis.py  (queries are embedded there too)
--            or any SQLite client pointed at data/faers.db
-- ================================================================


-- ----------------------------------------------------------------
-- QUERY 1: Serious AE Rate by Drug Class
-- Purpose : Compare overall safety burden across drug classes
-- Insight : Oncology had the highest serious AE rate at ~51%
-- ----------------------------------------------------------------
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
ORDER BY serious_rate_pct DESC;


-- ----------------------------------------------------------------
-- QUERY 2: AE Frequency by System Organ Class (SOC)
-- Purpose : Identify most commonly reported adverse events and SOCs
-- Insight : Pneumonitis concentrated in Respiratory SOC;
--           higher serious rate than other AEs
-- ----------------------------------------------------------------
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
ORDER BY total_reports DESC;


-- ----------------------------------------------------------------
-- QUERY 3: Serious AE Rate Stratified by Age Group and Sex
-- Purpose : Identify demographic vulnerability patterns
-- Insight : 45-64 age group had the highest serious AE rate for both sexes;
--           differences were small, with no consistent age trend
-- ----------------------------------------------------------------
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
ORDER BY age_group, sex;


-- ----------------------------------------------------------------
-- QUERY 4: Year-over-Year Reporting Trends by Drug Class
-- Purpose : Track how serious AE rates changed 2021-2023
-- Insight : Oncology consistently highest across all years
-- ----------------------------------------------------------------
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
ORDER BY report_year, drug_class;


-- ----------------------------------------------------------------
-- QUERY 5: Pneumonitis Reports by Drug (for PRR calculation)
-- Purpose : Extract counts needed for PRR safety signal detection
-- Insight : Oncology drugs showed disproportionate Pneumonitis
--           reporting (PRR range 4.9-11.8, all above threshold of 2.0)
-- ----------------------------------------------------------------
SELECT
    drug_name,
    drug_class,
    COUNT(*)                                                AS total_drug_reports,
    SUM(CASE WHEN ae_name = 'Pneumonitis' THEN 1 ELSE 0 END)
                                                            AS pneumonitis_reports,
    ROUND(
        100.0 * SUM(CASE WHEN ae_name = 'Pneumonitis' THEN 1 ELSE 0 END)
        / COUNT(*), 2
    )                                                       AS pneumonitis_rate_pct
FROM adverse_events
GROUP BY drug_name, drug_class
ORDER BY pneumonitis_rate_pct DESC;


-- ----------------------------------------------------------------
-- QUERY 6: Oncology Drug Safety Profile Summary
-- Purpose : Detailed safety breakdown for oncology drug class
-- ----------------------------------------------------------------
SELECT
    drug_name,
    COUNT(*)                                                AS total_reports,
    SUM(CASE WHEN outcome = 'Serious' THEN 1 ELSE 0 END)   AS serious_reports,
    ROUND(
        100.0 * SUM(CASE WHEN outcome = 'Serious' THEN 1 ELSE 0 END)
        / COUNT(*), 1
    )                                                       AS serious_rate_pct,
    SUM(CASE WHEN ae_name = 'Pneumonitis' THEN 1 ELSE 0 END)
                                                            AS pneumonitis_reports
FROM adverse_events
WHERE drug_class = 'Oncology'
GROUP BY drug_name
ORDER BY serious_rate_pct DESC;
