"""
Data Quality Validation Module for Logistics Data
Validates missing shipment IDs, incorrect timestamps, null cost values, and mismatched delivery statuses
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any
import logging
from config import DATA_QUALITY_RULES

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class LogisticsDataValidator:
    """
    Main class for validating logistics data quality
    """
    
    def __init__(self):
        self.validation_results = {}
        self.error_summary = {}
        
    def validate_missing_shipment_ids(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate that shipment IDs are not missing or empty
        
        Args:
            df: DataFrame containing logistics data
            
        Returns:
            Dictionary with validation results
        """
        logger.info("Validating missing shipment IDs...")
        
        # Check for null shipment IDs
        null_shipment_ids = df['shipment_id'].isnull().sum()
        
        # Check for empty string shipment IDs
        empty_shipment_ids = (df['shipment_id'] == '').sum()
        
        # Check for whitespace-only shipment IDs
        whitespace_shipment_ids = df['shipment_id'].astype(str).str.strip().eq('').sum()
        
        total_errors = null_shipment_ids + empty_shipment_ids + whitespace_shipment_ids
        total_records = len(df)
        error_rate = total_errors / total_records if total_records > 0 else 0
        
        result = {
            'rule_name': 'missing_shipment_ids',
            'total_records': total_records,
            'null_ids': int(null_shipment_ids),
            'empty_ids': int(empty_shipment_ids),
            'whitespace_ids': int(whitespace_shipment_ids),
            'total_errors': int(total_errors),
            'error_rate': error_rate,
            'severity': DATA_QUALITY_RULES['missing_shipment_ids']['severity'],
            'passed': total_errors == 0,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Missing shipment IDs validation completed. Error rate: {error_rate:.2%}")
        return result
    
    def validate_incorrect_timestamps(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate that timestamps are correct and within reasonable range
        
        Args:
            df: DataFrame containing logistics data
            
        Returns:
            Dictionary with validation results
        """
        logger.info("Validating incorrect timestamps...")
        
        timestamp_columns = ['created_at', 'shipped_at', 'delivered_at']
        timestamp_errors = {}
        
        for col in timestamp_columns:
            if col in df.columns:
                # Check for null timestamps
                null_timestamps = df[col].isnull().sum()
                
                # Check for invalid date formats
                try:
                    pd.to_datetime(df[col], errors='coerce')
                    invalid_format = pd.to_datetime(df[col], errors='coerce').isnull().sum() - null_timestamps
                except:
                    invalid_format = len(df)
                
                # Check for future dates (more than 1 day in future)
                try:
                    df[col] = pd.to_datetime(df[col], errors='coerce')
                    future_dates = (df[col] > datetime.now() + timedelta(days=1)).sum()
                except:
                    future_dates = 0
                
                # Check for dates too far in past (more than 10 years)
                try:
                    old_dates = (df[col] < datetime.now() - timedelta(days=3650)).sum()
                except:
                    old_dates = 0
                
                timestamp_errors[col] = {
                    'null_timestamps': int(null_timestamps),
                    'invalid_format': int(invalid_format),
                    'future_dates': int(future_dates),
                    'old_dates': int(old_dates)
                }
        
        total_errors = sum(sum(errors.values()) for errors in timestamp_errors.values())
        total_records = len(df)
        error_rate = total_errors / total_records if total_records > 0 else 0
        
        result = {
            'rule_name': 'incorrect_timestamps',
            'total_records': total_records,
            'timestamp_errors': timestamp_errors,
            'total_errors': int(total_errors),
            'error_rate': error_rate,
            'severity': DATA_QUALITY_RULES['incorrect_timestamps']['severity'],
            'passed': total_errors == 0,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Incorrect timestamps validation completed. Error rate: {error_rate:.2%}")
        return result
    
    def validate_null_cost_values(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate that cost values are not null for completed shipments
        
        Args:
            df: DataFrame containing logistics data
            
        Returns:
            Dictionary with validation results
        """
        logger.info("Validating null cost values...")
        
        # Check for null cost values in completed shipments
        completed_shipments = df[df['delivery_status'] == 'delivered']
        null_costs_completed = completed_shipments['cost'].isnull().sum()
        
        # Check for null cost values in all shipments
        null_costs_all = df['cost'].isnull().sum()
        
        # Check for zero or negative costs in completed shipments
        zero_negative_costs = (completed_shipments['cost'] <= 0).sum()
        
        total_errors = null_costs_completed + zero_negative_costs
        total_completed = len(completed_shipments)
        error_rate = total_errors / total_completed if total_completed > 0 else 0
        
        result = {
            'rule_name': 'null_cost_values',
            'total_records': len(df),
            'completed_shipments': int(total_completed),
            'null_costs_completed': int(null_costs_completed),
            'null_costs_all': int(null_costs_all),
            'zero_negative_costs': int(zero_negative_costs),
            'total_errors': int(total_errors),
            'error_rate': error_rate,
            'severity': DATA_QUALITY_RULES['null_cost_values']['severity'],
            'passed': total_errors == 0,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Null cost values validation completed. Error rate: {error_rate:.2%}")
        return result
    
    def validate_mismatched_delivery_status(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Validate that delivery status matches actual delivery data
        
        Args:
            df: DataFrame containing logistics data
            
        Returns:
            Dictionary with validation results
        """
        logger.info("Validating mismatched delivery status...")
        
        # Check for delivered status but no delivery timestamp
        delivered_no_timestamp = (
            (df['delivery_status'] == 'delivered') & 
            (df['delivered_at'].isnull())
        ).sum()
        
        # Check for delivery timestamp but not delivered status
        timestamp_not_delivered = (
            (df['delivered_at'].notnull()) & 
            (df['delivery_status'] != 'delivered')
        ).sum()
        
        # Check for shipped status but no shipping timestamp
        shipped_no_timestamp = (
            (df['delivery_status'] == 'shipped') & 
            (df['shipped_at'].isnull())
        ).sum()
        
        # Check for invalid status values
        valid_statuses = ['pending', 'shipped', 'delivered', 'cancelled']
        invalid_status = (~df['delivery_status'].isin(valid_statuses)).sum()
        
        total_errors = delivered_no_timestamp + timestamp_not_delivered + shipped_no_timestamp + invalid_status
        total_records = len(df)
        error_rate = total_errors / total_records if total_records > 0 else 0
        
        result = {
            'rule_name': 'mismatched_delivery_status',
            'total_records': total_records,
            'delivered_no_timestamp': int(delivered_no_timestamp),
            'timestamp_not_delivered': int(timestamp_not_delivered),
            'shipped_no_timestamp': int(shipped_no_timestamp),
            'invalid_status': int(invalid_status),
            'total_errors': int(total_errors),
            'error_rate': error_rate,
            'severity': DATA_QUALITY_RULES['mismatched_delivery_status']['severity'],
            'passed': total_errors == 0,
            'timestamp': datetime.now().isoformat()
        }
        
        logger.info(f"Mismatched delivery status validation completed. Error rate: {error_rate:.2%}")
        return result
    
    def run_all_validations(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Run all data quality validations
        
        Args:
            df: DataFrame containing logistics data
            
        Returns:
            Dictionary with all validation results
        """
        logger.info("Starting comprehensive data quality validation...")
        
        all_results = {}
        
        # Run each validation rule
        if DATA_QUALITY_RULES['missing_shipment_ids']['enabled']:
            all_results['missing_shipment_ids'] = self.validate_missing_shipment_ids(df)
        
        if DATA_QUALITY_RULES['incorrect_timestamps']['enabled']:
            all_results['incorrect_timestamps'] = self.validate_incorrect_timestamps(df)
        
        if DATA_QUALITY_RULES['null_cost_values']['enabled']:
            all_results['null_cost_values'] = self.validate_null_cost_values(df)
        
        if DATA_QUALITY_RULES['mismatched_delivery_status']['enabled']:
            all_results['mismatched_delivery_status'] = self.validate_mismatched_delivery_status(df)
        
        # Calculate overall summary
        total_errors = sum(result['total_errors'] for result in all_results.values())
        total_records = len(df)
        overall_error_rate = total_errors / total_records if total_records > 0 else 0
        
        # Count rules that passed
        passed_rules = sum(1 for result in all_results.values() if result['passed'])
        total_rules = len(all_results)
        
        summary = {
            'overall_summary': {
                'total_records': total_records,
                'total_errors': total_errors,
                'overall_error_rate': overall_error_rate,
                'rules_passed': passed_rules,
                'total_rules': total_rules,
                'validation_timestamp': datetime.now().isoformat()
            },
            'detailed_results': all_results
        }
        
        self.validation_results = summary
        logger.info(f"Data quality validation completed. Overall error rate: {overall_error_rate:.2%}")
        
        return summary
    
    def get_error_summary(self) -> Dict[str, Any]:
        """
        Get a summary of all errors found during validation
        
        Returns:
            Dictionary with error summary
        """
        if not self.validation_results:
            return {}
        
        error_summary = {
            'critical_errors': [],
            'high_errors': [],
            'medium_errors': [],
            'low_errors': []
        }
        
        for rule_name, result in self.validation_results['detailed_results'].items():
            if result['total_errors'] > 0:
                error_info = {
                    'rule_name': rule_name,
                    'error_count': result['total_errors'],
                    'error_rate': result['error_rate'],
                    'description': DATA_QUALITY_RULES[rule_name]['description']
                }
                
                severity = result['severity']
                if severity == 'critical':
                    error_summary['critical_errors'].append(error_info)
                elif severity == 'high':
                    error_summary['high_errors'].append(error_info)
                elif severity == 'medium':
                    error_summary['medium_errors'].append(error_info)
                else:
                    error_summary['low_errors'].append(error_info)
        
        return error_summary
