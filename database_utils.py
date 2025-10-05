"""
Database utilities for SQL Server connection and data operations
"""

import pandas as pd
import pyodbc
import sqlalchemy
from sqlalchemy import create_engine, text
from typing import Dict, List, Any, Optional
import logging
from config import SQL_SERVER_CONFIG

logger = logging.getLogger(__name__)

class SQLServerConnector:
    """
    SQL Server database connector and query utilities
    """
    
    def __init__(self):
        self.connection_string = self._build_connection_string()
        self.engine = None
        
    def _build_connection_string(self) -> str:
        """
        Build SQL Server connection string
        
        Returns:
            Connection string for SQL Server
        """
        return (
            f"mssql+pyodbc://{SQL_SERVER_CONFIG['username']}:"
            f"{SQL_SERVER_CONFIG['password']}@{SQL_SERVER_CONFIG['server']}/"
            f"{SQL_SERVER_CONFIG['database']}?driver={SQL_SERVER_CONFIG['driver']}"
        )
    
    def connect(self) -> bool:
        """
        Establish connection to SQL Server
        
        Returns:
            True if connection successful, False otherwise
        """
        try:
            self.engine = create_engine(self.connection_string)
            # Test connection
            with self.engine.connect() as conn:
                conn.execute(text("SELECT 1"))
            logger.info("Successfully connected to SQL Server")
            return True
        except Exception as e:
            logger.error(f"Failed to connect to SQL Server: {str(e)}")
            return False
    
    def execute_query(self, query: str, params: Optional[Dict] = None) -> pd.DataFrame:
        """
        Execute SQL query and return results as DataFrame
        
        Args:
            query: SQL query string
            params: Optional parameters for the query
            
        Returns:
            DataFrame with query results
        """
        try:
            if not self.engine:
                self.connect()
            
            with self.engine.connect() as conn:
                if params:
                    result = pd.read_sql(text(query), conn, params=params)
                else:
                    result = pd.read_sql(text(query), conn)
            
            logger.info(f"Query executed successfully. Returned {len(result)} rows")
            return result
            
        except Exception as e:
            logger.error(f"Failed to execute query: {str(e)}")
            raise
    
    def execute_non_query(self, query: str, params: Optional[Dict] = None) -> int:
        """
        Execute non-query SQL statement (INSERT, UPDATE, DELETE)
        
        Args:
            query: SQL query string
            params: Optional parameters for the query
            
        Returns:
            Number of affected rows
        """
        try:
            if not self.engine:
                self.connect()
            
            with self.engine.connect() as conn:
                if params:
                    result = conn.execute(text(query), params)
                else:
                    result = conn.execute(text(query))
                conn.commit()
            
            affected_rows = result.rowcount
            logger.info(f"Non-query executed successfully. Affected {affected_rows} rows")
            return affected_rows
            
        except Exception as e:
            logger.error(f"Failed to execute non-query: {str(e)}")
            raise
    
    def get_logistics_data(self, date_from: Optional[str] = None, 
                          date_to: Optional[str] = None) -> pd.DataFrame:
        """
        Retrieve logistics data from database
        
        Args:
            date_from: Start date for data retrieval (YYYY-MM-DD)
            date_to: End date for data retrieval (YYYY-MM-DD)
            
        Returns:
            DataFrame with logistics data
        """
        base_query = """
        SELECT 
            shipment_id,
            customer_id,
            created_at,
            shipped_at,
            delivered_at,
            delivery_status,
            cost,
            weight,
            destination_city,
            destination_country,
            carrier_name,
            tracking_number
        FROM logistics_shipments
        WHERE 1=1
        """
        
        params = {}
        if date_from:
            base_query += " AND created_at >= :date_from"
            params['date_from'] = date_from
        
        if date_to:
            base_query += " AND created_at <= :date_to"
            params['date_to'] = date_to
        
        base_query += " ORDER BY created_at DESC"
        
        return self.execute_query(base_query, params)
    
    def insert_validation_results(self, validation_results: Dict[str, Any]) -> int:
        """
        Insert data quality validation results into database
        
        Args:
            validation_results: Dictionary containing validation results
            
        Returns:
            Number of inserted records
        """
        # Create table if it doesn't exist
        create_table_query = """
        IF NOT EXISTS (SELECT * FROM sysobjects WHERE name='data_quality_results' AND xtype='U')
        CREATE TABLE data_quality_results (
            id INT IDENTITY(1,1) PRIMARY KEY,
            validation_date DATETIME2,
            rule_name NVARCHAR(100),
            total_records INT,
            total_errors INT,
            error_rate DECIMAL(10,4),
            severity NVARCHAR(20),
            passed BIT,
            details NVARCHAR(MAX),
            created_at DATETIME2 DEFAULT GETDATE()
        )
        """
        
        self.execute_non_query(create_table_query)
        
        # Insert validation results
        insert_query = """
        INSERT INTO data_quality_results 
        (validation_date, rule_name, total_records, total_errors, error_rate, severity, passed, details)
        VALUES (:validation_date, :rule_name, :total_records, :total_errors, :error_rate, :severity, :passed, :details)
        """
        
        inserted_count = 0
        validation_date = validation_results['overall_summary']['validation_timestamp']
        
        for rule_name, result in validation_results['detailed_results'].items():
            params = {
                'validation_date': validation_date,
                'rule_name': rule_name,
                'total_records': result['total_records'],
                'total_errors': result['total_errors'],
                'error_rate': result['error_rate'],
                'severity': result['severity'],
                'passed': result['passed'],
                'details': str(result)
            }
            
            self.execute_non_query(insert_query, params)
            inserted_count += 1
        
        logger.info(f"Inserted {inserted_count} validation result records")
        return inserted_count
    
    def get_validation_history(self, days: int = 30) -> pd.DataFrame:
        """
        Get historical validation results
        
        Args:
            days: Number of days to look back
            
        Returns:
            DataFrame with validation history
        """
        query = """
        SELECT 
            validation_date,
            rule_name,
            total_records,
            total_errors,
            error_rate,
            severity,
            passed,
            created_at
        FROM data_quality_results
        WHERE validation_date >= DATEADD(day, -:days, GETDATE())
        ORDER BY validation_date DESC, rule_name
        """
        
        return self.execute_query(query, {'days': days})
    
    def get_error_trends(self, days: int = 30) -> pd.DataFrame:
        """
        Get error trends for Power BI visualization
        
        Args:
            days: Number of days to analyze
            
        Returns:
            DataFrame with error trends
        """
        query = """
        SELECT 
            CAST(validation_date AS DATE) as validation_date,
            rule_name,
            AVG(error_rate) as avg_error_rate,
            MAX(error_rate) as max_error_rate,
            MIN(error_rate) as min_error_rate,
            COUNT(*) as validation_count,
            SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) as passed_count,
            SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END) as failed_count
        FROM data_quality_results
        WHERE validation_date >= DATEADD(day, -:days, GETDATE())
        GROUP BY CAST(validation_date AS DATE), rule_name
        ORDER BY validation_date DESC, rule_name
        """
        
        return self.execute_query(query, {'days': days})
    
    def get_daily_summary(self, days: int = 30) -> pd.DataFrame:
        """
        Get daily data quality summary
        
        Args:
            days: Number of days to analyze
            
        Returns:
            DataFrame with daily summary
        """
        query = """
        SELECT 
            CAST(validation_date AS DATE) as validation_date,
            COUNT(DISTINCT rule_name) as total_rules,
            SUM(total_records) as total_records,
            SUM(total_errors) as total_errors,
            AVG(error_rate) as avg_error_rate,
            SUM(CASE WHEN passed = 1 THEN 1 ELSE 0 END) as passed_rules,
            SUM(CASE WHEN passed = 0 THEN 1 ELSE 0 END) as failed_rules
        FROM data_quality_results
        WHERE validation_date >= DATEADD(day, -:days, GETDATE())
        GROUP BY CAST(validation_date AS DATE)
        ORDER BY validation_date DESC
        """
        
        return self.execute_query(query, {'days': days})
    
    def close(self):
        """
        Close database connection
        """
        if self.engine:
            self.engine.dispose()
            logger.info("Database connection closed")
