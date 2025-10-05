"""
Unit tests for Excel export functionality
"""

import pytest
import pandas as pd
import openpyxl
import os
import tempfile
import shutil
from unittest.mock import patch, Mock
import sys

# Add the project root to Python path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from excel_export import ExcelReportGenerator

class TestExcelReportGenerator:
    """Test cases for ExcelReportGenerator class"""
    
    @pytest.fixture
    def report_generator(self):
        """Create a report generator instance for testing"""
        return ExcelReportGenerator()
    
    @pytest.fixture
    def sample_validation_results(self):
        """Create sample validation results for testing"""
        return {
            'overall_summary': {
                'total_records': 1000,
                'total_errors': 50,
                'overall_error_rate': 0.05,
                'rules_passed': 3,
                'total_rules': 4,
                'validation_timestamp': '2024-01-01T10:00:00'
            },
            'detailed_results': {
                'missing_shipment_ids': {
                    'total_records': 1000,
                    'null_ids': 10,
                    'empty_ids': 5,
                    'whitespace_ids': 2,
                    'total_errors': 17,
                    'error_rate': 0.017,
                    'severity': 'critical',
                    'passed': False,
                    'timestamp': '2024-01-01T10:00:00'
                },
                'incorrect_timestamps': {
                    'total_records': 1000,
                    'timestamp_errors': {
                        'created_at': {'null_timestamps': 0, 'invalid_format': 0, 'future_dates': 0, 'old_dates': 0},
                        'shipped_at': {'null_timestamps': 5, 'invalid_format': 2, 'future_dates': 1, 'old_dates': 0}
                    },
                    'total_errors': 8,
                    'error_rate': 0.008,
                    'severity': 'high',
                    'passed': False,
                    'timestamp': '2024-01-01T10:00:00'
                },
                'null_cost_values': {
                    'total_records': 1000,
                    'completed_shipments': 800,
                    'null_costs_completed': 15,
                    'null_costs_all': 20,
                    'zero_negative_costs': 5,
                    'total_errors': 20,
                    'error_rate': 0.025,
                    'severity': 'high',
                    'passed': False,
                    'timestamp': '2024-01-01T10:00:00'
                },
                'mismatched_delivery_status': {
                    'total_records': 1000,
                    'delivered_no_timestamp': 3,
                    'timestamp_not_delivered': 2,
                    'shipped_no_timestamp': 0,
                    'invalid_status': 0,
                    'total_errors': 5,
                    'error_rate': 0.005,
                    'severity': 'medium',
                    'passed': False,
                    'timestamp': '2024-01-01T10:00:00'
                }
            }
        }
    
    @pytest.fixture
    def clean_validation_results(self):
        """Create clean validation results (no errors) for testing"""
        return {
            'overall_summary': {
                'total_records': 1000,
                'total_errors': 0,
                'overall_error_rate': 0.0,
                'rules_passed': 4,
                'total_rules': 4,
                'validation_timestamp': '2024-01-01T10:00:00'
            },
            'detailed_results': {
                'missing_shipment_ids': {
                    'total_records': 1000,
                    'null_ids': 0,
                    'empty_ids': 0,
                    'whitespace_ids': 0,
                    'total_errors': 0,
                    'error_rate': 0.0,
                    'severity': 'critical',
                    'passed': True,
                    'timestamp': '2024-01-01T10:00:00'
                },
                'incorrect_timestamps': {
                    'total_records': 1000,
                    'timestamp_errors': {
                        'created_at': {'null_timestamps': 0, 'invalid_format': 0, 'future_dates': 0, 'old_dates': 0},
                        'shipped_at': {'null_timestamps': 0, 'invalid_format': 0, 'future_dates': 0, 'old_dates': 0}
                    },
                    'total_errors': 0,
                    'error_rate': 0.0,
                    'severity': 'high',
                    'passed': True,
                    'timestamp': '2024-01-01T10:00:00'
                },
                'null_cost_values': {
                    'total_records': 1000,
                    'completed_shipments': 800,
                    'null_costs_completed': 0,
                    'null_costs_all': 0,
                    'zero_negative_costs': 0,
                    'total_errors': 0,
                    'error_rate': 0.0,
                    'severity': 'high',
                    'passed': True,
                    'timestamp': '2024-01-01T10:00:00'
                },
                'mismatched_delivery_status': {
                    'total_records': 1000,
                    'delivered_no_timestamp': 0,
                    'timestamp_not_delivered': 0,
                    'shipped_no_timestamp': 0,
                    'invalid_status': 0,
                    'total_errors': 0,
                    'error_rate': 0.0,
                    'severity': 'medium',
                    'passed': True,
                    'timestamp': '2024-01-01T10:00:00'
                }
            }
        }
    
    def test_init_creates_reports_directory(self, report_generator):
        """Test that initialization creates reports directory"""
        assert os.path.exists(report_generator.reports_dir)
        assert os.path.isdir(report_generator.reports_dir)
    
    def test_generate_report_creates_file(self, report_generator, sample_validation_results):
        """Test that report generation creates Excel file"""
        filename = "test_report.xlsx"
        filepath = report_generator.generate_report(sample_validation_results, filename)
        
        assert os.path.exists(filepath)
        assert filepath.endswith(filename)
        assert filepath.startswith(report_generator.reports_dir)
    
    def test_generate_report_creates_all_sheets(self, report_generator, sample_validation_results):
        """Test that report generation creates all required sheets"""
        filename = "test_report.xlsx"
        filepath = report_generator.generate_report(sample_validation_results, filename)
        
        # Load the workbook and check sheets
        wb = openpyxl.load_workbook(filepath)
        expected_sheets = ["Summary", "Detailed Results", "Error Trends", "Recommendations"]
        
        for sheet_name in expected_sheets:
            assert sheet_name in wb.sheetnames
        
        wb.close()
    
    def test_summary_sheet_content(self, report_generator, sample_validation_results):
        """Test summary sheet content"""
        filename = "test_report.xlsx"
        filepath = report_generator.generate_report(sample_validation_results, filename)
        
        wb = openpyxl.load_workbook(filepath)
        ws = wb["Summary"]
        
        # Check title
        assert ws['A1'].value == "Data Quality Validation Summary"
        
        # Check validation date
        assert ws['A3'].value == "Validation Date:"
        assert ws['B3'].value == sample_validation_results['overall_summary']['validation_timestamp']
        
        # Check metrics
        assert ws['A5'].value == "Total Records"
        assert ws['B5'].value == sample_validation_results['overall_summary']['total_records']
        
        wb.close()
    
    def test_detailed_results_sheet_content(self, report_generator, sample_validation_results):
        """Test detailed results sheet content"""
        filename = "test_report.xlsx"
        filepath = report_generator.generate_report(sample_validation_results, filename)
        
        wb = openpyxl.load_workbook(filepath)
        ws = wb["Detailed Results"]
        
        # Check title
        assert ws['A1'].value == "Detailed Validation Results"
        
        # Check that rule names are present
        rule_names = [rule.replace('_', ' ').title() for rule in sample_validation_results['detailed_results'].keys()]
        for rule_name in rule_names:
            # Find the rule in the sheet
            found = False
            for row in ws.iter_rows():
                for cell in row:
                    if cell.value and rule_name in str(cell.value):
                        found = True
                        break
                if found:
                    break
            assert found, f"Rule {rule_name} not found in detailed results sheet"
        
        wb.close()
    
    def test_error_trends_sheet_content(self, report_generator, sample_validation_results):
        """Test error trends sheet content"""
        filename = "test_report.xlsx"
        filepath = report_generator.generate_report(sample_validation_results, filename)
        
        wb = openpyxl.load_workbook(filepath)
        ws = wb["Error Trends"]
        
        # Check title
        assert ws['A1'].value == "Error Rate Trends"
        
        # Check headers
        assert ws['A3'].value == "Rule"
        assert ws['B3'].value == "Error Rate"
        assert ws['C3'].value == "Severity"
        assert ws['D3'].value == "Status"
        
        wb.close()
    
    def test_recommendations_sheet_content(self, report_generator, sample_validation_results):
        """Test recommendations sheet content"""
        filename = "test_report.xlsx"
        filepath = report_generator.generate_report(sample_validation_results, filename)
        
        wb = openpyxl.load_workbook(filepath)
        ws = wb["Recommendations"]
        
        # Check title
        assert ws['A1'].value == "Data Quality Recommendations"
        
        # Check headers
        assert ws['A3'].value == "Priority"
        assert ws['B3'].value == "Issue"
        assert ws['C3'].value == "Recommendation"
        assert ws['D3'].value == "Action"
        
        wb.close()
    
    def test_clean_data_recommendations(self, report_generator, clean_validation_results):
        """Test recommendations for clean data (no errors)"""
        filename = "test_report.xlsx"
        filepath = report_generator.generate_report(clean_validation_results, filename)
        
        wb = openpyxl.load_workbook(filepath)
        ws = wb["Recommendations"]
        
        # Should have message about no critical issues
        assert "No critical issues found" in str(ws['A3'].value)
        
        wb.close()
    
    def test_file_cleanup(self, report_generator, sample_validation_results):
        """Test that generated files can be cleaned up"""
        filename = "test_cleanup_report.xlsx"
        filepath = report_generator.generate_report(sample_validation_results, filename)
        
        # Verify file exists
        assert os.path.exists(filepath)
        
        # Clean up
        os.remove(filepath)
        assert not os.path.exists(filepath)
    
    def test_multiple_reports(self, report_generator, sample_validation_results):
        """Test generating multiple reports"""
        filenames = ["report1.xlsx", "report2.xlsx", "report3.xlsx"]
        filepaths = []
        
        try:
            for filename in filenames:
                filepath = report_generator.generate_report(sample_validation_results, filename)
                filepaths.append(filepath)
                assert os.path.exists(filepath)
            
            # All files should exist
            for filepath in filepaths:
                assert os.path.exists(filepath)
                
        finally:
            # Clean up
            for filepath in filepaths:
                if os.path.exists(filepath):
                    os.remove(filepath)
    
    def test_empty_validation_results(self, report_generator):
        """Test handling of empty validation results"""
        empty_results = {
            'overall_summary': {
                'total_records': 0,
                'total_errors': 0,
                'overall_error_rate': 0.0,
                'rules_passed': 0,
                'total_rules': 0,
                'validation_timestamp': '2024-01-01T10:00:00'
            },
            'detailed_results': {}
        }
        
        filename = "empty_report.xlsx"
        filepath = report_generator.generate_report(empty_results, filename)
        
        assert os.path.exists(filepath)
        
        # Clean up
        os.remove(filepath)
    
    def test_invalid_filename(self, report_generator, sample_validation_results):
        """Test handling of invalid filename"""
        invalid_filename = "test/report.xlsx"  # Contains invalid character
        
        # Should handle invalid filename gracefully
        try:
            filepath = report_generator.generate_report(sample_validation_results, invalid_filename)
            # If it succeeds, clean up
            if os.path.exists(filepath):
                os.remove(filepath)
        except Exception as e:
            # Expected to fail with invalid filename
            assert "Invalid filename" in str(e) or "Permission denied" in str(e)
    
    def test_large_validation_results(self, report_generator):
        """Test handling of large validation results"""
        # Create large validation results
        large_results = {
            'overall_summary': {
                'total_records': 1000000,
                'total_errors': 50000,
                'overall_error_rate': 0.05,
                'rules_passed': 3,
                'total_rules': 4,
                'validation_timestamp': '2024-01-01T10:00:00'
            },
            'detailed_results': {}
        }
        
        # Add many rules
        for i in range(100):
            large_results['detailed_results'][f'rule_{i}'] = {
                'total_records': 1000000,
                'total_errors': 5000,
                'error_rate': 0.005,
                'severity': 'medium',
                'passed': False,
                'timestamp': '2024-01-01T10:00:00'
            }
        
        filename = "large_report.xlsx"
        filepath = report_generator.generate_report(large_results, filename)
        
        assert os.path.exists(filepath)
        
        # Clean up
        os.remove(filepath)
