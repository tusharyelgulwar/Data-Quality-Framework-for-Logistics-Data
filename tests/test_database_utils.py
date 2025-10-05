"""
Unit tests for database utilities
"""

import pytest
import pandas as pd
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database_utils import SQLServerConnector

class TestSQLServerConnector:
    """Test cases for SQLServerConnector class"""
    
    @pytest.fixture
    def connector(self):
        """Create a connector instance for testing"""
        return SQLServerConnector()
    
    def test_build_connection_string(self, connector):
        """Test connection string building"""
        connection_string = connector._build_connection_string()
        
        assert 'mssql+pyodbc://' in connection_string
        assert 'localhost' in connection_string
        assert 'LogisticsDB' in connection_string
    
    @patch('database_utils.create_engine')
    def test_connect_success(self, mock_create_engine, connector):
        """Test successful database connection"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        result = connector.connect()
        
        assert result == True
        assert connector.engine == mock_engine
        mock_create_engine.assert_called_once()
        mock_connection.execute.assert_called_once()
    
    @patch('database_utils.create_engine')
    def test_connect_failure(self, mock_create_engine, connector):
        """Test failed database connection"""
        # Mock connection failure
        mock_create_engine.side_effect = Exception("Connection failed")
        
        result = connector.connect()
        
        assert result == False
        assert connector.engine is None
    
    @patch('database_utils.create_engine')
    def test_execute_query_success(self, mock_create_engine, connector):
        """Test successful query execution"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock pandas read_sql
        with patch('pandas.read_sql') as mock_read_sql:
            expected_df = pd.DataFrame({'col1': [1, 2, 3], 'col2': ['a', 'b', 'c']})
            mock_read_sql.return_value = expected_df
            
            result = connector.execute_query("SELECT * FROM test_table")
            
            assert result.equals(expected_df)
            mock_read_sql.assert_called_once()
    
    @patch('database_utils.create_engine')
    def test_execute_query_with_params(self, mock_create_engine, connector):
        """Test query execution with parameters"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock pandas read_sql
        with patch('pandas.read_sql') as mock_read_sql:
            expected_df = pd.DataFrame({'col1': [1, 2, 3]})
            mock_read_sql.return_value = expected_df
            
            params = {'param1': 'value1'}
            result = connector.execute_query("SELECT * FROM test_table WHERE col = :param1", params)
            
            assert result.equals(expected_df)
            mock_read_sql.assert_called_once()
    
    @patch('database_utils.create_engine')
    def test_execute_query_failure(self, mock_create_engine, connector):
        """Test query execution failure"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock pandas read_sql to raise exception
        with patch('pandas.read_sql') as mock_read_sql:
            mock_read_sql.side_effect = Exception("Query failed")
            
            with pytest.raises(Exception):
                connector.execute_query("SELECT * FROM test_table")
    
    @patch('database_utils.create_engine')
    def test_execute_non_query_success(self, mock_create_engine, connector):
        """Test successful non-query execution"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock result with rowcount
        mock_result = Mock()
        mock_result.rowcount = 5
        mock_connection.execute.return_value = mock_result
        
        result = connector.execute_non_query("INSERT INTO test_table VALUES (1, 'test')")
        
        assert result == 5
        mock_connection.execute.assert_called_once()
        mock_connection.commit.assert_called_once()
    
    @patch('database_utils.create_engine')
    def test_execute_non_query_with_params(self, mock_create_engine, connector):
        """Test non-query execution with parameters"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock result with rowcount
        mock_result = Mock()
        mock_result.rowcount = 3
        mock_connection.execute.return_value = mock_result
        
        params = {'param1': 'value1'}
        result = connector.execute_non_query("INSERT INTO test_table VALUES (:param1)", params)
        
        assert result == 3
        mock_connection.execute.assert_called_once()
    
    @patch('database_utils.create_engine')
    def test_get_logistics_data(self, mock_create_engine, connector):
        """Test logistics data retrieval"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock pandas read_sql
        with patch('pandas.read_sql') as mock_read_sql:
            expected_df = pd.DataFrame({
                'shipment_id': ['SH001', 'SH002'],
                'customer_id': ['C001', 'C002'],
                'created_at': ['2024-01-01', '2024-01-02'],
                'delivery_status': ['delivered', 'shipped'],
                'cost': [100.0, 200.0]
            })
            mock_read_sql.return_value = expected_df
            
            result = connector.get_logistics_data('2024-01-01', '2024-01-02')
            
            assert result.equals(expected_df)
            mock_read_sql.assert_called_once()
    
    @patch('database_utils.create_engine')
    def test_get_logistics_data_no_dates(self, mock_create_engine, connector):
        """Test logistics data retrieval without date filters"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock pandas read_sql
        with patch('pandas.read_sql') as mock_read_sql:
            expected_df = pd.DataFrame({'shipment_id': ['SH001']})
            mock_read_sql.return_value = expected_df
            
            result = connector.get_logistics_data()
            
            assert result.equals(expected_df)
            mock_read_sql.assert_called_once()
    
    @patch('database_utils.create_engine')
    def test_insert_validation_results(self, mock_create_engine, connector):
        """Test inserting validation results"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock result with rowcount
        mock_result = Mock()
        mock_result.rowcount = 1
        mock_connection.execute.return_value = mock_result
        
        validation_results = {
            'overall_summary': {
                'validation_timestamp': '2024-01-01T10:00:00'
            },
            'detailed_results': {
                'rule1': {
                    'total_records': 100,
                    'total_errors': 5,
                    'error_rate': 0.05,
                    'severity': 'high',
                    'passed': False
                }
            }
        }
        
        result = connector.insert_validation_results(validation_results)
        
        assert result == 1
        # Should call execute twice (create table + insert)
        assert mock_connection.execute.call_count == 2
        mock_connection.commit.assert_called()
    
    @patch('database_utils.create_engine')
    def test_get_validation_history(self, mock_create_engine, connector):
        """Test getting validation history"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock pandas read_sql
        with patch('pandas.read_sql') as mock_read_sql:
            expected_df = pd.DataFrame({
                'validation_date': ['2024-01-01', '2024-01-02'],
                'rule_name': ['rule1', 'rule2'],
                'error_rate': [0.05, 0.03]
            })
            mock_read_sql.return_value = expected_df
            
            result = connector.get_validation_history(30)
            
            assert result.equals(expected_df)
            mock_read_sql.assert_called_once()
    
    @patch('database_utils.create_engine')
    def test_get_error_trends(self, mock_create_engine, connector):
        """Test getting error trends"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock pandas read_sql
        with patch('pandas.read_sql') as mock_read_sql:
            expected_df = pd.DataFrame({
                'validation_date': ['2024-01-01', '2024-01-02'],
                'rule_name': ['rule1', 'rule2'],
                'avg_error_rate': [0.05, 0.03]
            })
            mock_read_sql.return_value = expected_df
            
            result = connector.get_error_trends(30)
            
            assert result.equals(expected_df)
            mock_read_sql.assert_called_once()
    
    @patch('database_utils.create_engine')
    def test_get_daily_summary(self, mock_create_engine, connector):
        """Test getting daily summary"""
        # Mock the engine and connection
        mock_engine = Mock()
        mock_connection = Mock()
        mock_engine.connect.return_value.__enter__.return_value = mock_connection
        mock_create_engine.return_value = mock_engine
        
        # Mock pandas read_sql
        with patch('pandas.read_sql') as mock_read_sql:
            expected_df = pd.DataFrame({
                'validation_date': ['2024-01-01', '2024-01-02'],
                'total_rules': [4, 4],
                'total_records': [1000, 1200]
            })
            mock_read_sql.return_value = expected_df
            
            result = connector.get_daily_summary(30)
            
            assert result.equals(expected_df)
            mock_read_sql.assert_called_once()
    
    def test_close(self, connector):
        """Test closing database connection"""
        # Mock engine
        connector.engine = Mock()
        
        connector.close()
        
        connector.engine.dispose.assert_called_once()
    
    def test_close_no_engine(self, connector):
        """Test closing when no engine exists"""
        # Should not raise exception
        connector.close()
        
        # No assertions needed, just ensuring no exception is raised
