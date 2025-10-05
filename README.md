# Data Quality Framework for Logistics Data

A comprehensive data quality monitoring pipeline designed to validate logistics data, identify errors, and provide actionable insights for data reliability improvement.

## 🚀 Features

- **Automated Data Validation**: Validates missing shipment IDs, incorrect timestamps, null cost values, and mismatched delivery statuses
- **SQL Server Integration**: Seamless connection to SQL Server databases for data extraction and result storage
- **Airflow Scheduling**: Automated daily data quality checks with configurable schedules
- **Power BI Visualization**: Pre-built SQL queries for comprehensive data quality dashboards
- **Excel Reporting**: Detailed Excel reports with actionable recommendations
- **Comprehensive Testing**: Full test coverage with pytest for reliable validation logic

## 🏗️ Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   SQL Server    │    │   Airflow DAG    │    │   Power BI      │
│   (Data Source) │◄──►│   (Scheduler)    │◄──►│   (Dashboard)   │
└─────────────────┘    └──────────────────┘    └─────────────────┘
         │                       │                       │
         ▼                       ▼                       ▼
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   Validation    │    │   Excel Reports  │    │   Error Alerts  │
│   Results       │    │   (Export)       │    │   (Email)       │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 📋 Prerequisites

- Python 3.8+
- SQL Server 2016+
- Apache Airflow 2.7+
- Power BI Desktop/Service
- Microsoft Excel

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd data-quality-framework
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure environment variables**
   ```bash
   cp env_example.txt .env
   # Edit .env with your database credentials
   ```

4. **Set up SQL Server database**
   ```sql
   -- Create the logistics database
   CREATE DATABASE LogisticsDB;
   
   -- Create sample table (adjust schema as needed)
   CREATE TABLE logistics_shipments (
       shipment_id NVARCHAR(50) PRIMARY KEY,
       customer_id NVARCHAR(50),
       created_at DATETIME2,
       shipped_at DATETIME2,
       delivered_at DATETIME2,
       delivery_status NVARCHAR(20),
       cost DECIMAL(10,2),
       weight DECIMAL(8,2),
       destination_city NVARCHAR(100),
       destination_country NVARCHAR(50),
       carrier_name NVARCHAR(50),
       tracking_number NVARCHAR(100)
   );
   ```

5. **Configure Airflow**
   ```bash
   # Set Airflow home directory
   export AIRFLOW_HOME=/path/to/airflow
   
   # Initialize Airflow database
   airflow db init
   
   # Copy DAG to Airflow DAGs folder
   cp dags/logistics_data_quality_dag.py $AIRFLOW_HOME/dags/
   ```

## 🚀 Usage

### 1. Manual Data Validation

```python
from data_validation import LogisticsDataValidator
from database_utils import SQLServerConnector
import pandas as pd

# Connect to database
db_connector = SQLServerConnector()
db_connector.connect()

# Extract data
df = db_connector.get_logistics_data('2024-01-01', '2024-01-31')

# Run validations
validator = LogisticsDataValidator()
results = validator.run_all_validations(df)

# Print summary
summary = results['overall_summary']
print(f"Total records: {summary['total_records']}")
print(f"Total errors: {summary['total_errors']}")
print(f"Error rate: {summary['overall_error_rate']:.2%}")
```

### 2. Generate Excel Report

```python
from excel_export import ExcelReportGenerator

# Generate report
report_generator = ExcelReportGenerator()
report_path = report_generator.generate_report(results, "quality_report.xlsx")
print(f"Report generated: {report_path}")
```

### 3. Run Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_data_validation.py

# Run with coverage
pytest --cov=data_validation --cov=database_utils --cov=excel_export
```

### 4. Airflow DAG Execution

The DAG runs daily and performs:
- Data extraction from SQL Server
- Data quality validation
- Result storage in database
- Excel report generation
- Email alerts for threshold violations

## 📊 Data Quality Rules

### 1. Missing Shipment IDs
- **Severity**: Critical
- **Description**: Shipment IDs cannot be null, empty, or whitespace-only
- **Threshold**: 0% tolerance

### 2. Incorrect Timestamps
- **Severity**: High
- **Description**: Timestamps must be valid dates within reasonable range
- **Threshold**: 5% error rate

### 3. Null Cost Values
- **Severity**: High
- **Description**: Cost values cannot be null for completed shipments
- **Threshold**: 5% error rate

### 4. Mismatched Delivery Status
- **Severity**: Medium
- **Description**: Delivery status must match actual delivery data
- **Threshold**: 10% error rate

## 📈 Power BI Dashboard

Use the provided SQL queries in `power_bi_queries.sql` to create dashboards showing:

- **Daily Error Rate Trends**: Track error rates over time
- **Rule Performance Analysis**: Compare performance across validation rules
- **Severity-based Error Analysis**: Group errors by severity level
- **Monthly Quality Scorecard**: Executive summary for management
- **Real-time Error Monitoring**: Current day's error status

## 🔧 Configuration

### Database Configuration
Edit `config.py` to modify:
- SQL Server connection parameters
- Data quality rule thresholds
- Airflow scheduling intervals

### Environment Variables
Set the following in your `.env` file:
```
SQL_SERVER=your_server_name
SQL_DATABASE=LogisticsDB
SQL_USERNAME=your_username
SQL_PASSWORD=your_password
```

## 📁 Project Structure

```
data-quality-framework/
├── config.py                 # Configuration settings
├── data_validation.py        # Core validation logic
├── database_utils.py         # SQL Server utilities
├── excel_export.py           # Excel report generation
├── requirements.txt          # Python dependencies
├── pytest.ini              # Test configuration
├── dags/
│   └── logistics_data_quality_dag.py  # Airflow DAG
├── tests/
│   ├── test_data_validation.py
│   ├── test_database_utils.py
│   └── test_excel_export.py
├── reports/                 # Generated Excel reports
├── power_bi_queries.sql     # Power BI dashboard queries
└── README.md               # This file
```

## 🧪 Testing

The framework includes comprehensive unit tests:

```bash
# Run all tests
pytest

# Run tests with coverage report
pytest --cov=. --cov-report=html

# Run specific test categories
pytest -m unit          # Unit tests only
pytest -m integration   # Integration tests only
pytest -m "not slow"    # Exclude slow tests
```

## 📧 Monitoring and Alerts

The system provides multiple monitoring options:

1. **Email Alerts**: Automatic notifications when error rates exceed thresholds
2. **Power BI Dashboards**: Real-time visualization of data quality metrics
3. **Excel Reports**: Detailed analysis with actionable recommendations
4. **Airflow UI**: Monitor DAG execution status and logs

## 🔍 Troubleshooting

### Common Issues

1. **Database Connection Failed**
   - Verify SQL Server credentials in `.env`
   - Check network connectivity
   - Ensure SQL Server allows remote connections

2. **Airflow DAG Not Appearing**
   - Check DAG file syntax
   - Verify Airflow can import the DAG
   - Check Airflow logs for import errors

3. **Power BI Connection Issues**
   - Verify SQL queries work in SQL Server Management Studio
   - Check Power BI data source permissions
   - Ensure database user has read access

### Logs and Debugging

- **Airflow Logs**: Check Airflow UI for DAG execution logs
- **Python Logs**: Use logging module for detailed debugging
- **Database Logs**: Check SQL Server error logs

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Check the troubleshooting section
- Review the test files for usage examples

## 🔄 Version History

- **v1.0.0**: Initial release with core validation features
- **v1.1.0**: Added Power BI integration and Excel reporting
- **v1.2.0**: Enhanced error handling and monitoring capabilities
