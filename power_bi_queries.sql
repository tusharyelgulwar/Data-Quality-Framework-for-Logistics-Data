-- Power BI Queries for Data Quality Visualization
-- These queries provide data for Power BI dashboards to visualize error rates and trends

-- 1. Daily Error Rate Trends
-- Shows error rates over time for each validation rule
SELECT 
    CAST(validation_date AS DATE) as validation_date,
    rule_name,
    AVG(error_rate) as avg_error_rate,
    MAX(error_rate) as max_error_rate,
    MIN(error_rate) as min_error_rate,
    COUNT(*) as validation_count,
    SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) as passed_count,
    SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END) as failed_count,
    CASE 
        WHEN AVG(error_rate) <= 0.01 THEN 'Excellent'
        WHEN AVG(error_rate) <= 0.05 THEN 'Good'
        WHEN AVG(error_rate) <= 0.10 THEN 'Fair'
        ELSE 'Poor'
    END as quality_status
FROM data_quality_results
WHERE validation_date >= DATEADD(day, -90, GETDATE())
GROUP BY CAST(validation_date AS DATE), rule_name
ORDER BY validation_date DESC, rule_name;

-- 2. Overall Data Quality Summary
-- Provides high-level metrics for executive dashboard
SELECT 
    CAST(validation_date AS DATE) as validation_date,
    COUNT(DISTINCT rule_name) as total_rules,
    SUM(total_records) as total_records,
    SUM(total_errors) as total_errors,
    AVG(error_rate) as avg_error_rate,
    SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) as passed_rules,
    SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END) as failed_rules,
    CASE 
        WHEN AVG(error_rate) <= 0.01 THEN 'Excellent'
        WHEN AVG(error_rate) <= 0.05 THEN 'Good'
        WHEN AVG(error_rate) <= 0.10 THEN 'Fair'
        ELSE 'Poor'
    END as overall_quality_status
FROM data_quality_results
WHERE validation_date >= DATEADD(day, -30, GETDATE())
GROUP BY CAST(validation_date AS DATE)
ORDER BY validation_date DESC;

-- 3. Rule Performance Analysis
-- Analyzes performance of individual validation rules
SELECT 
    rule_name,
    COUNT(*) as total_validations,
    AVG(error_rate) as avg_error_rate,
    MAX(error_rate) as max_error_rate,
    MIN(error_rate) as min_error_rate,
    SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) as passed_count,
    SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END) as failed_count,
    CAST(SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as pass_rate,
    severity,
    CASE 
        WHEN AVG(error_rate) <= 0.01 THEN 'Excellent'
        WHEN AVG(error_rate) <= 0.05 THEN 'Good'
        WHEN AVG(error_rate) <= 0.10 THEN 'Fair'
        ELSE 'Poor'
    END as quality_status
FROM data_quality_results
WHERE validation_date >= DATEADD(day, -30, GETDATE())
GROUP BY rule_name, severity
ORDER BY avg_error_rate DESC;

-- 4. Weekly Error Trends
-- Shows weekly aggregated error trends
SELECT 
    DATEPART(year, validation_date) as year,
    DATEPART(week, validation_date) as week,
    rule_name,
    AVG(error_rate) as avg_error_rate,
    SUM(total_errors) as total_errors,
    SUM(total_records) as total_records,
    COUNT(*) as validation_count
FROM data_quality_results
WHERE validation_date >= DATEADD(day, -90, GETDATE())
GROUP BY DATEPART(year, validation_date), DATEPART(week, validation_date), rule_name
ORDER BY year DESC, week DESC, rule_name;

-- 5. Severity-based Error Analysis
-- Groups errors by severity level
SELECT 
    CAST(validation_date AS DATE) as validation_date,
    severity,
    COUNT(*) as rule_count,
    AVG(error_rate) as avg_error_rate,
    SUM(total_errors) as total_errors,
    SUM(total_records) as total_records,
    SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) as passed_count,
    SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END) as failed_count
FROM data_quality_results
WHERE validation_date >= DATEADD(day, -30, GETDATE())
GROUP BY CAST(validation_date AS DATE), severity
ORDER BY validation_date DESC, 
    CASE severity 
        WHEN 'critical' THEN 1 
        WHEN 'high' THEN 2 
        WHEN 'medium' THEN 3 
        WHEN 'low' THEN 4 
    END;

-- 6. Error Rate Threshold Violations
-- Identifies when error rates exceed defined thresholds
SELECT 
    CAST(validation_date AS DATE) as validation_date,
    rule_name,
    error_rate,
    severity,
    CASE 
        WHEN severity = 'critical' AND error_rate > 0.01 THEN 'Threshold Violated'
        WHEN severity = 'high' AND error_rate > 0.05 THEN 'Threshold Violated'
        WHEN severity = 'medium' AND error_rate > 0.10 THEN 'Threshold Violated'
        WHEN severity = 'low' AND error_rate > 0.20 THEN 'Threshold Violated'
        ELSE 'Within Threshold'
    END as threshold_status,
    total_errors,
    total_records
FROM data_quality_results
WHERE validation_date >= DATEADD(day, -30, GETDATE())
    AND (
        (severity = 'critical' AND error_rate > 0.01) OR
        (severity = 'high' AND error_rate > 0.05) OR
        (severity = 'medium' AND error_rate > 0.10) OR
        (severity = 'low' AND error_rate > 0.20)
    )
ORDER BY validation_date DESC, error_rate DESC;

-- 7. Monthly Quality Scorecard
-- Monthly summary for management reporting
SELECT 
    DATEPART(year, validation_date) as year,
    DATEPART(month, validation_date) as month,
    COUNT(DISTINCT rule_name) as total_rules,
    SUM(total_records) as total_records,
    SUM(total_errors) as total_errors,
    AVG(error_rate) as avg_error_rate,
    SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) as passed_validations,
    SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END) as failed_validations,
    CAST(SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) AS DECIMAL(5,2)) as overall_pass_rate,
    CASE 
        WHEN AVG(error_rate) <= 0.01 THEN 'Excellent'
        WHEN AVG(error_rate) <= 0.05 THEN 'Good'
        WHEN AVG(error_rate) <= 0.10 THEN 'Fair'
        ELSE 'Poor'
    END as quality_grade
FROM data_quality_results
WHERE validation_date >= DATEADD(month, -12, GETDATE())
GROUP BY DATEPART(year, validation_date), DATEPART(month, validation_date)
ORDER BY year DESC, month DESC;

-- 8. Real-time Error Monitoring
-- Current day's error status for real-time monitoring
SELECT 
    rule_name,
    error_rate,
    severity,
    total_errors,
    total_records,
    passed,
    validation_date,
    CASE 
        WHEN severity = 'critical' AND error_rate > 0.01 THEN 'ALERT'
        WHEN severity = 'high' AND error_rate > 0.05 THEN 'WARNING'
        WHEN severity = 'medium' AND error_rate > 0.10 THEN 'WARNING'
        WHEN severity = 'low' AND error_rate > 0.20 THEN 'WARNING'
        ELSE 'OK'
    END as alert_status
FROM data_quality_results
WHERE CAST(validation_date AS DATE) = CAST(GETDATE() AS DATE)
ORDER BY 
    CASE severity 
        WHEN 'critical' THEN 1 
        WHEN 'high' THEN 2 
        WHEN 'medium' THEN 3 
        WHEN 'low' THEN 4 
    END,
    error_rate DESC;

-- 9. Error Distribution by Rule
-- Shows distribution of errors across different validation rules
SELECT 
    rule_name,
    severity,
    COUNT(*) as validation_count,
    AVG(error_rate) as avg_error_rate,
    SUM(total_errors) as total_errors,
    SUM(total_records) as total_records,
    CAST(SUM(total_errors) * 100.0 / SUM(total_records) AS DECIMAL(5,2)) as overall_error_rate,
    SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) as passed_count,
    SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END) as failed_count
FROM data_quality_results
WHERE validation_date >= DATEADD(day, -30, GETDATE())
GROUP BY rule_name, severity
ORDER BY overall_error_rate DESC;

-- 10. Data Quality Improvement Trends
-- Tracks improvement in data quality over time
WITH quality_trends AS (
    SELECT 
        CAST(validation_date AS DATE) as validation_date,
        AVG(error_rate) as daily_avg_error_rate,
        LAG(AVG(error_rate), 1) OVER (ORDER BY CAST(validation_date AS DATE)) as prev_day_error_rate,
        LAG(AVG(error_rate), 7) OVER (ORDER BY CAST(validation_date AS DATE)) as prev_week_error_rate
    FROM data_quality_results
    WHERE validation_date >= DATEADD(day, -90, GETDATE())
    GROUP BY CAST(validation_date AS DATE)
)
SELECT 
    validation_date,
    daily_avg_error_rate,
    prev_day_error_rate,
    prev_week_error_rate,
    CASE 
        WHEN prev_day_error_rate IS NOT NULL THEN 
            CAST((daily_avg_error_rate - prev_day_error_rate) * 100 AS DECIMAL(5,2))
        ELSE NULL 
    END as day_over_day_change,
    CASE 
        WHEN prev_week_error_rate IS NOT NULL THEN 
            CAST((daily_avg_error_rate - prev_week_error_rate) * 100 AS DECIMAL(5,2))
        ELSE NULL 
    END as week_over_week_change,
    CASE 
        WHEN prev_day_error_rate IS NOT NULL AND daily_avg_error_rate < prev_day_error_rate THEN 'Improving'
        WHEN prev_day_error_rate IS NOT NULL AND daily_avg_error_rate > prev_day_error_rate THEN 'Declining'
        ELSE 'Stable'
    END as trend_direction
FROM quality_trends
ORDER BY validation_date DESC;
