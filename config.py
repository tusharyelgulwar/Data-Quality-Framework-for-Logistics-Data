"""
Configuration settings for Data Quality Framework
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Database Configuration
SQL_SERVER_CONFIG = {
    'server': os.getenv('SQL_SERVER', 'localhost'),
    'database': os.getenv('SQL_DATABASE', 'LogisticsDB'),
    'username': os.getenv('SQL_USERNAME', 'sa'),
    'password': os.getenv('SQL_PASSWORD', ''),
    'driver': '{ODBC Driver 17 for SQL Server}'
}

# Data Quality Rules
DATA_QUALITY_RULES = {
    'missing_shipment_ids': {
        'enabled': True,
        'severity': 'critical',
        'description': 'Shipment IDs cannot be null or empty'
    },
    'incorrect_timestamps': {
        'enabled': True,
        'severity': 'high',
        'description': 'Timestamps must be valid dates and within reasonable range'
    },
    'null_cost_values': {
        'enabled': True,
        'severity': 'high',
        'description': 'Cost values cannot be null for completed shipments'
    },
    'mismatched_delivery_status': {
        'enabled': True,
        'severity': 'medium',
        'description': 'Delivery status must match actual delivery data'
    }
}

# Airflow Configuration
AIRFLOW_CONFIG = {
    'dag_id': 'logistics_data_quality',
    'schedule_interval': '@daily',
    'start_date': '2024-01-01',
    'catchup': False
}

# Power BI Configuration
POWER_BI_CONFIG = {
    'error_rate_threshold': 0.05,  # 5% error rate threshold
    'dashboard_refresh_interval': '1 hour'
}
