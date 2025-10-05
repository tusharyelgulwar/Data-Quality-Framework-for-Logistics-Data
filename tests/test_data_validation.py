"""
Unit tests for data validation module
"""

import pytest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import sys
import os

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from data_validation import LogisticsDataValidator

class TestLogisticsDataValidator:
    """Test cases for LogisticsDataValidator class"""
    
    @pytest.fixture
    def validator(self):
        """Create a validator instance for testing"""
        return LogisticsDataValidator()
    
    @pytest.fixture
    def sample_data(self):
        """Create sample logistics data for testing"""
        return pd.DataFrame({
            'shipment_id': ['SH001', 'SH002', 'SH003', 'SH004', 'SH005'],
            'customer_id': ['C001', 'C002', 'C003', 'C004', 'C005'],
            'created_at': [
                datetime.now() - timedelta(days=5),
                datetime.now() - timedelta(days=4),
                datetime.now() - timedelta(days=3),
                datetime.now() - timedelta(days=2),
                datetime.now() - timedelta(days=1)
            ],
            'shipped_at': [
                datetime.now() - timedelta(days=4),
                datetime.now() - timedelta(days=3),
                datetime.now() - timedelta(days=2),
                datetime.now() - timedelta(days=1),
                None
            ],
            'delivered_at': [
                datetime.now() - timedelta(days=2),
                datetime.now() - timedelta(days=1),
                None,
                None,
                None
            ],
            'delivery_status': ['delivered', 'delivered', 'shipped', 'shipped', 'pending'],
            'cost': [100.50, 200.75, 150.00, 300.25, 75.00],
            'weight': [10.5, 20.0, 15.0, 25.5, 8.0],
            'destination_city': ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix'],
            'destination_country': ['USA', 'USA', 'USA', 'USA', 'USA'],
            'carrier_name': ['UPS', 'FedEx', 'DHL', 'UPS', 'FedEx'],
            'tracking_number': ['TN001', 'TN002', 'TN003', 'TN004', 'TN005']
        })
    
    @pytest.fixture
    def data_with_errors(self):
        """Create sample data with various errors for testing"""
        return pd.DataFrame({
            'shipment_id': ['SH001', None, 'SH003', '', '   '],  # Missing, null, empty, whitespace
            'customer_id': ['C001', 'C002', 'C003', 'C004', 'C005'],
            'created_at': [
                datetime.now() - timedelta(days=5),
                'invalid_date',  # Invalid date
                datetime.now() - timedelta(days=3),
                datetime.now() + timedelta(days=1),  # Future date
                datetime.now() - timedelta(days=4000)  # Too old
            ],
            'shipped_at': [
                datetime.now() - timedelta(days=4),
                datetime.now() - timedelta(days=3),
                None,
                datetime.now() - timedelta(days=1),
                None
            ],
            'delivered_at': [
                datetime.now() - timedelta(days=2),
                None,
                None,
                None,
                None
            ],
            'delivery_status': ['delivered', 'delivered', 'shipped', 'invalid_status', 'pending'],
            'cost': [100.50, None, 150.00, 0, -50.00],  # Null, zero, negative
            'weight': [10.5, 20.0, 15.0, 25.5, 8.0],
            'destination_city': ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix'],
            'destination_country': ['USA', 'USA', 'USA', 'USA', 'USA'],
            'carrier_name': ['UPS', 'FedEx', 'DHL', 'UPS', 'FedEx'],
            'tracking_number': ['TN001', 'TN002', 'TN003', 'TN004', 'TN005']
        })
    
    def test_validate_missing_shipment_ids_clean_data(self, validator, sample_data):
        """Test missing shipment IDs validation with clean data"""
        result = validator.validate_missing_shipment_ids(sample_data)
        
        assert result['rule_name'] == 'missing_shipment_ids'
        assert result['total_records'] == 5
        assert result['null_ids'] == 0
        assert result['empty_ids'] == 0
        assert result['whitespace_ids'] == 0
        assert result['total_errors'] == 0
        assert result['error_rate'] == 0.0
        assert result['passed'] == True
    
    def test_validate_missing_shipment_ids_with_errors(self, validator, data_with_errors):
        """Test missing shipment IDs validation with errors"""
        result = validator.validate_missing_shipment_ids(data_with_errors)
        
        assert result['rule_name'] == 'missing_shipment_ids'
        assert result['total_records'] == 5
        assert result['null_ids'] == 1
        assert result['empty_ids'] == 1
        assert result['whitespace_ids'] == 1
        assert result['total_errors'] == 3
        assert result['error_rate'] == 0.6
        assert result['passed'] == False
    
    def test_validate_incorrect_timestamps_clean_data(self, validator, sample_data):
        """Test timestamp validation with clean data"""
        result = validator.validate_incorrect_timestamps(sample_data)
        
        assert result['rule_name'] == 'incorrect_timestamps'
        assert result['total_records'] == 5
        assert result['total_errors'] == 0
        assert result['error_rate'] == 0.0
        assert result['passed'] == True
    
    def test_validate_incorrect_timestamps_with_errors(self, validator, data_with_errors):
        """Test timestamp validation with errors"""
        result = validator.validate_incorrect_timestamps(data_with_errors)
        
        assert result['rule_name'] == 'incorrect_timestamps'
        assert result['total_records'] == 5
        assert result['total_errors'] > 0
        assert result['error_rate'] > 0
        assert result['passed'] == False
    
    def test_validate_null_cost_values_clean_data(self, validator, sample_data):
        """Test cost validation with clean data"""
        result = validator.validate_null_cost_values(sample_data)
        
        assert result['rule_name'] == 'null_cost_values'
        assert result['total_records'] == 5
        assert result['completed_shipments'] == 2  # 2 delivered
        assert result['null_costs_completed'] == 0
        assert result['zero_negative_costs'] == 0
        assert result['total_errors'] == 0
        assert result['error_rate'] == 0.0
        assert result['passed'] == True
    
    def test_validate_null_cost_values_with_errors(self, validator, data_with_errors):
        """Test cost validation with errors"""
        result = validator.validate_null_cost_values(data_with_errors)
        
        assert result['rule_name'] == 'null_cost_values'
        assert result['total_records'] == 5
        assert result['completed_shipments'] == 2  # 2 delivered
        assert result['null_costs_completed'] == 1  # 1 null cost in delivered
        assert result['zero_negative_costs'] == 2  # 1 zero, 1 negative
        assert result['total_errors'] == 3
        assert result['error_rate'] > 0
        assert result['passed'] == False
    
    def test_validate_mismatched_delivery_status_clean_data(self, validator, sample_data):
        """Test delivery status validation with clean data"""
        result = validator.validate_mismatched_delivery_status(sample_data)
        
        assert result['rule_name'] == 'mismatched_delivery_status'
        assert result['total_records'] == 5
        assert result['delivered_no_timestamp'] == 0
        assert result['timestamp_not_delivered'] == 0
        assert result['shipped_no_timestamp'] == 0
        assert result['invalid_status'] == 0
        assert result['total_errors'] == 0
        assert result['error_rate'] == 0.0
        assert result['passed'] == True
    
    def test_validate_mismatched_delivery_status_with_errors(self, validator, data_with_errors):
        """Test delivery status validation with errors"""
        result = validator.validate_mismatched_delivery_status(data_with_errors)
        
        assert result['rule_name'] == 'mismatched_delivery_status'
        assert result['total_records'] == 5
        assert result['invalid_status'] == 1  # 1 invalid status
        assert result['total_errors'] >= 1
        assert result['error_rate'] > 0
        assert result['passed'] == False
    
    def test_run_all_validations_clean_data(self, validator, sample_data):
        """Test running all validations with clean data"""
        result = validator.run_all_validations(sample_data)
        
        assert 'overall_summary' in result
        assert 'detailed_results' in result
        
        summary = result['overall_summary']
        assert summary['total_records'] == 5
        assert summary['total_errors'] == 0
        assert summary['overall_error_rate'] == 0.0
        assert summary['rules_passed'] == summary['total_rules']
        
        assert len(result['detailed_results']) == 4  # 4 validation rules
    
    def test_run_all_validations_with_errors(self, validator, data_with_errors):
        """Test running all validations with data containing errors"""
        result = validator.run_all_validations(data_with_errors)
        
        assert 'overall_summary' in result
        assert 'detailed_results' in result
        
        summary = result['overall_summary']
        assert summary['total_records'] == 5
        assert summary['total_errors'] > 0
        assert summary['overall_error_rate'] > 0
        assert summary['rules_passed'] < summary['total_rules']
    
    def test_get_error_summary_no_errors(self, validator, sample_data):
        """Test error summary with no errors"""
        validator.run_all_validations(sample_data)
        error_summary = validator.get_error_summary()
        
        assert len(error_summary['critical_errors']) == 0
        assert len(error_summary['high_errors']) == 0
        assert len(error_summary['medium_errors']) == 0
        assert len(error_summary['low_errors']) == 0
    
    def test_get_error_summary_with_errors(self, validator, data_with_errors):
        """Test error summary with errors"""
        validator.run_all_validations(data_with_errors)
        error_summary = validator.get_error_summary()
        
        # Should have errors in different severity levels
        total_errors = (len(error_summary['critical_errors']) + 
                       len(error_summary['high_errors']) + 
                       len(error_summary['medium_errors']) + 
                       len(error_summary['low_errors']))
        assert total_errors > 0
    
    def test_empty_dataframe(self, validator):
        """Test validation with empty DataFrame"""
        empty_df = pd.DataFrame()
        
        # Should handle empty DataFrame gracefully
        result = validator.run_all_validations(empty_df)
        
        assert result['overall_summary']['total_records'] == 0
        assert result['overall_summary']['total_errors'] == 0
        assert result['overall_summary']['overall_error_rate'] == 0
    
    def test_missing_columns(self, validator):
        """Test validation with missing columns"""
        incomplete_df = pd.DataFrame({
            'shipment_id': ['SH001', 'SH002'],
            'delivery_status': ['delivered', 'shipped']
        })
        
        # Should handle missing columns gracefully
        result = validator.run_all_validations(incomplete_df)
        
        # Some validations should still work, others might fail gracefully
        assert 'overall_summary' in result
        assert 'detailed_results' in result
    
    def test_data_types_validation(self, validator):
        """Test validation with different data types"""
        mixed_types_df = pd.DataFrame({
            'shipment_id': [1, 2, 3],  # Numeric instead of string
            'created_at': ['2024-01-01', '2024-01-02', '2024-01-03'],
            'delivery_status': ['delivered', 'shipped', 'pending'],
            'cost': ['100.50', '200.75', '150.00']  # String instead of numeric
        })
        
        result = validator.run_all_validations(mixed_types_df)
        
        # Should handle mixed data types
        assert 'overall_summary' in result
        assert 'detailed_results' in result
    
    def test_large_dataset(self, validator):
        """Test validation with large dataset"""
        # Create a larger dataset
        large_data = []
        for i in range(1000):
            large_data.append({
                'shipment_id': f'SH{i:04d}',
                'customer_id': f'C{i:04d}',
                'created_at': datetime.now() - timedelta(days=i),
                'shipped_at': datetime.now() - timedelta(days=i-1) if i > 0 else None,
                'delivered_at': datetime.now() - timedelta(days=i-2) if i > 1 else None,
                'delivery_status': 'delivered' if i > 1 else 'shipped' if i > 0 else 'pending',
                'cost': 100.0 + i,
                'weight': 10.0 + i,
                'destination_city': 'City' + str(i % 10),
                'destination_country': 'USA',
                'carrier_name': 'Carrier' + str(i % 3),
                'tracking_number': f'TN{i:04d}'
            })
        
        large_df = pd.DataFrame(large_data)
        result = validator.run_all_validations(large_df)
        
        assert result['overall_summary']['total_records'] == 1000
        assert result['overall_summary']['total_errors'] == 0  # Clean data
        assert result['overall_summary']['overall_error_rate'] == 0.0
