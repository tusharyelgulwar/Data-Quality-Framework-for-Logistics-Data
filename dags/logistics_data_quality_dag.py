"""
Airflow DAG for Logistics Data Quality Monitoring
Schedules daily data validation jobs and generates quality reports
"""

from datetime import datetime, timedelta
from airflow import DAG
from airflow.operators.python import PythonOperator
from airflow.operators.email import EmailOperator
from airflow.models import Variable
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_validation import LogisticsDataValidator
from database_utils import SQLServerConnector
from excel_export import ExcelReportGenerator
from config import AIRFLOW_CONFIG

# Default arguments for the DAG
default_args = {
    'owner': 'data-engineering-team',
    'depends_on_past': False,
    'start_date': datetime(2024, 1, 1),
    'email_on_failure': True,
    'email_on_retry': False,
    'retries': 2,
    'retry_delay': timedelta(minutes=5),
    'email': ['data-team@company.com']
}

# Create the DAG
dag = DAG(
    'logistics_data_quality',
    default_args=default_args,
    description='Daily data quality monitoring for logistics data',
    schedule_interval='@daily',
    catchup=False,
    max_active_runs=1,
    tags=['data-quality', 'logistics', 'monitoring']
)

def extract_logistics_data(**context):
    """
    Extract logistics data from SQL Server for validation
    """
    from datetime import datetime, timedelta
    
    # Get execution date
    execution_date = context['execution_date']
    date_from = (execution_date - timedelta(days=1)).strftime('%Y-%m-%d')
    date_to = execution_date.strftime('%Y-%m-%d')
    
    # Connect to database and extract data
    db_connector = SQLServerConnector()
    if not db_connector.connect():
        raise Exception("Failed to connect to database")
    
    try:
        # Extract data for the previous day
        df = db_connector.get_logistics_data(date_from, date_to)
        
        if df.empty:
            print(f"No data found for date range {date_from} to {date_to}")
            return None
        
        # Store data in XCom for next task
        context['task_instance'].xcom_push(key='logistics_data', value=df.to_json())
        context['task_instance'].xcom_push(key='data_count', value=len(df))
        
        print(f"Extracted {len(df)} records for validation")
        return len(df)
        
    finally:
        db_connector.close()

def validate_data_quality(**context):
    """
    Run data quality validations on extracted data
    """
    import pandas as pd
    
    # Get data from previous task
    data_json = context['task_instance'].xcom_pull(key='logistics_data')
    if not data_json:
        print("No data available for validation")
        return None
    
    # Convert JSON back to DataFrame
    df = pd.read_json(data_json)
    
    # Run validations
    validator = LogisticsDataValidator()
    validation_results = validator.run_all_validations(df)
    
    # Store results in XCom
    context['task_instance'].xcom_push(key='validation_results', value=validation_results)
    
    # Log summary
    summary = validation_results['overall_summary']
    print(f"Validation completed:")
    print(f"  Total records: {summary['total_records']}")
    print(f"  Total errors: {summary['total_errors']}")
    print(f"  Overall error rate: {summary['overall_error_rate']:.2%}")
    print(f"  Rules passed: {summary['rules_passed']}/{summary['total_rules']}")
    
    return validation_results

def store_validation_results(**context):
    """
    Store validation results in database
    """
    # Get validation results from previous task
    validation_results = context['task_instance'].xcom_pull(key='validation_results')
    if not validation_results:
        print("No validation results to store")
        return None
    
    # Connect to database and store results
    db_connector = SQLServerConnector()
    if not db_connector.connect():
        raise Exception("Failed to connect to database")
    
    try:
        inserted_count = db_connector.insert_validation_results(validation_results)
        print(f"Stored {inserted_count} validation result records")
        return inserted_count
        
    finally:
        db_connector.close()

def generate_quality_report(**context):
    """
    Generate Excel report with data quality results
    """
    from datetime import datetime
    
    # Get validation results from previous task
    validation_results = context['task_instance'].xcom_pull(key='validation_results')
    if not validation_results:
        print("No validation results to generate report")
        return None
    
    # Generate Excel report
    report_generator = ExcelReportGenerator()
    
    # Create report filename with timestamp
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    report_filename = f"data_quality_report_{timestamp}.xlsx"
    
    try:
        report_path = report_generator.generate_report(validation_results, report_filename)
        print(f"Generated quality report: {report_path}")
        
        # Store report path in XCom for email task
        context['task_instance'].xcom_push(key='report_path', value=report_path)
        
        return report_path
        
    except Exception as e:
        print(f"Failed to generate report: {str(e)}")
        raise

def check_error_thresholds(**context):
    """
    Check if error rates exceed thresholds and trigger alerts
    """
    # Get validation results from previous task
    validation_results = context['task_instance'].xcom_pull(key='validation_results')
    if not validation_results:
        print("No validation results to check")
        return None
    
    # Define error thresholds
    thresholds = {
        'critical': 0.01,  # 1%
        'high': 0.05,      # 5%
        'medium': 0.10,    # 10%
        'low': 0.20        # 20%
    }
    
    alerts = []
    summary = validation_results['overall_summary']
    
    # Check overall error rate
    if summary['overall_error_rate'] > thresholds['critical']:
        alerts.append(f"CRITICAL: Overall error rate {summary['overall_error_rate']:.2%} exceeds threshold")
    
    # Check individual rule error rates
    for rule_name, result in validation_results['detailed_results'].items():
        if result['error_rate'] > thresholds.get(result['severity'], 0.10):
            alerts.append(f"{result['severity'].upper()}: {rule_name} error rate {result['error_rate']:.2%} exceeds threshold")
    
    if alerts:
        alert_message = "Data Quality Alerts:\n" + "\n".join(alerts)
        print(alert_message)
        
        # Store alerts in XCom for email task
        context['task_instance'].xcom_push(key='alerts', value=alerts)
        context['task_instance'].xcom_push(key='alert_message', value=alert_message)
        
        return alerts
    else:
        print("No error threshold violations detected")
        return []

# Define tasks
extract_task = PythonOperator(
    task_id='extract_logistics_data',
    python_callable=extract_logistics_data,
    dag=dag
)

validate_task = PythonOperator(
    task_id='validate_data_quality',
    python_callable=validate_data_quality,
    dag=dag
)

store_results_task = PythonOperator(
    task_id='store_validation_results',
    python_callable=store_validation_results,
    dag=dag
)

generate_report_task = PythonOperator(
    task_id='generate_quality_report',
    python_callable=generate_quality_report,
    dag=dag
)

check_thresholds_task = PythonOperator(
    task_id='check_error_thresholds',
    python_callable=check_error_thresholds,
    dag=dag
)

# Email task for alerts
email_alerts_task = EmailOperator(
    task_id='email_alerts',
    to=['data-team@company.com', 'operations@company.com'],
    subject='Data Quality Alerts - {{ ds }}',
    html_content="""
    <h3>Data Quality Alerts for {{ ds }}</h3>
    <p>The following data quality issues were detected:</p>
    <ul>
    {% for alert in task_instance.xcom_pull(task_ids='check_error_thresholds', key='alerts') %}
        <li>{{ alert }}</li>
    {% endfor %}
    </ul>
    <p>Please review the attached report for detailed information.</p>
    """,
    files=['{{ task_instance.xcom_pull(task_ids="generate_quality_report", key="report_path") }}'],
    dag=dag
)

# Email task for daily summary
email_summary_task = EmailOperator(
    task_id='email_daily_summary',
    to=['data-team@company.com'],
    subject='Daily Data Quality Summary - {{ ds }}',
    html_content="""
    <h3>Daily Data Quality Summary for {{ ds }}</h3>
    <p>Data quality validation completed successfully.</p>
    <p>Total records processed: {{ task_instance.xcom_pull(task_ids='extract_logistics_data', key='data_count') }}</p>
    <p>Overall error rate: {{ task_instance.xcom_pull(task_ids='validate_data_quality', key='validation_results')['overall_summary']['overall_error_rate'] }}</p>
    <p>Rules passed: {{ task_instance.xcom_pull(task_ids='validate_data_quality', key='validation_results')['overall_summary']['rules_passed'] }}/{{ task_instance.xcom_pull(task_ids='validate_data_quality', key='validation_results')['overall_summary']['total_rules'] }}</p>
    """,
    dag=dag
)

# Define task dependencies
extract_task >> validate_task >> [store_results_task, generate_report_task, check_thresholds_task]

# Conditional email tasks based on alerts
check_thresholds_task >> email_alerts_task
generate_report_task >> email_summary_task
