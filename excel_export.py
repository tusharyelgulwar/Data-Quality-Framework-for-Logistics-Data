"""
Excel export functionality for data quality reports
"""

import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from datetime import datetime
from typing import Dict, Any, List
import os
import logging

logger = logging.getLogger(__name__)

class ExcelReportGenerator:
    """
    Generate comprehensive Excel reports for data quality validation results
    """
    
    def __init__(self):
        self.reports_dir = "reports"
        if not os.path.exists(self.reports_dir):
            os.makedirs(self.reports_dir)
    
    def generate_report(self, validation_results: Dict[str, Any], filename: str) -> str:
        """
        Generate comprehensive Excel report with validation results
        
        Args:
            validation_results: Dictionary containing validation results
            filename: Name of the Excel file to generate
            
        Returns:
            Path to the generated Excel file
        """
        filepath = os.path.join(self.reports_dir, filename)
        
        # Create workbook and worksheets
        wb = openpyxl.Workbook()
        
        # Remove default sheet
        wb.remove(wb.active)
        
        # Create summary sheet
        self._create_summary_sheet(wb, validation_results)
        
        # Create detailed results sheet
        self._create_detailed_results_sheet(wb, validation_results)
        
        # Create error trends sheet
        self._create_error_trends_sheet(wb, validation_results)
        
        # Create recommendations sheet
        self._create_recommendations_sheet(wb, validation_results)
        
        # Save workbook
        wb.save(filepath)
        logger.info(f"Excel report generated: {filepath}")
        
        return filepath
    
    def _create_summary_sheet(self, wb: openpyxl.Workbook, validation_results: Dict[str, Any]):
        """
        Create summary sheet with overall validation results
        """
        ws = wb.create_sheet("Summary", 0)
        
        # Get overall summary
        summary = validation_results['overall_summary']
        
        # Title
        ws['A1'] = "Data Quality Validation Summary"
        ws['A1'].font = Font(size=16, bold=True)
        ws.merge_cells('A1:D1')
        
        # Validation timestamp
        ws['A3'] = "Validation Date:"
        ws['B3'] = summary['validation_timestamp']
        ws['A3'].font = Font(bold=True)
        
        # Overall metrics
        metrics = [
            ("Total Records", summary['total_records']),
            ("Total Errors", summary['total_errors']),
            ("Overall Error Rate", f"{summary['overall_error_rate']:.2%}"),
            ("Rules Passed", f"{summary['rules_passed']}/{summary['total_rules']}"),
            ("Success Rate", f"{(summary['rules_passed']/summary['total_rules']*100):.1f}%")
        ]
        
        row = 5
        for metric, value in metrics:
            ws[f'A{row}'] = metric
            ws[f'B{row}'] = value
            ws[f'A{row}'].font = Font(bold=True)
            row += 1
        
        # Rule summary table
        row += 2
        ws[f'A{row}'] = "Rule Summary"
        ws[f'A{row}'].font = Font(size=14, bold=True)
        ws.merge_cells(f'A{row}:E{row}')
        
        # Headers
        headers = ["Rule Name", "Status", "Error Count", "Error Rate", "Severity"]
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row+2, column=col, value=header)
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        
        # Rule data
        for rule_name, result in validation_results['detailed_results'].items():
            row += 1
            status = "PASSED" if result['passed'] else "FAILED"
            error_rate = f"{result['error_rate']:.2%}"
            
            ws.cell(row=row+2, column=1, value=rule_name)
            ws.cell(row=row+2, column=2, value=status)
            ws.cell(row=row+2, column=3, value=result['total_errors'])
            ws.cell(row=row+2, column=4, value=error_rate)
            ws.cell(row=row+2, column=5, value=result['severity'].upper())
            
            # Color code based on status
            if status == "FAILED":
                for col in range(1, 6):
                    ws.cell(row=row+2, column=col).fill = PatternFill(
                        start_color="FFCCCC", end_color="FFCCCC", fill_type="solid"
                    )
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def _create_detailed_results_sheet(self, wb: openpyxl.Workbook, validation_results: Dict[str, Any]):
        """
        Create detailed results sheet with specific validation details
        """
        ws = wb.create_sheet("Detailed Results")
        
        # Title
        ws['A1'] = "Detailed Validation Results"
        ws['A1'].font = Font(size=16, bold=True)
        ws.merge_cells('A1:F1')
        
        row = 3
        for rule_name, result in validation_results['detailed_results'].items():
            # Rule header
            ws[f'A{row}'] = f"Rule: {rule_name.replace('_', ' ').title()}"
            ws[f'A{row}'].font = Font(size=12, bold=True)
            ws.merge_cells(f'A{row}:F{row}')
            
            row += 1
            
            # Rule details
            details = [
                ("Severity", result['severity'].upper()),
                ("Total Records", result['total_records']),
                ("Total Errors", result['total_errors']),
                ("Error Rate", f"{result['error_rate']:.2%}"),
                ("Status", "PASSED" if result['passed'] else "FAILED"),
                ("Timestamp", result['timestamp'])
            ]
            
            for detail, value in details:
                ws[f'A{row}'] = detail
                ws[f'B{row}'] = value
                ws[f'A{row}'].font = Font(bold=True)
                row += 1
            
            # Specific error details based on rule type
            if rule_name == 'missing_shipment_ids':
                ws[f'A{row}'] = "Error Breakdown:"
                ws[f'A{row}'].font = Font(bold=True)
                row += 1
                ws[f'A{row}'] = "Null IDs"
                ws[f'B{row}'] = result['null_ids']
                row += 1
                ws[f'A{row}'] = "Empty IDs"
                ws[f'B{row}'] = result['empty_ids']
                row += 1
                ws[f'A{row}'] = "Whitespace IDs"
                ws[f'B{row}'] = result['whitespace_ids']
                
            elif rule_name == 'incorrect_timestamps':
                ws[f'A{row}'] = "Timestamp Error Breakdown:"
                ws[f'A{row}'].font = Font(bold=True)
                row += 1
                for col, errors in result['timestamp_errors'].items():
                    ws[f'A{row}'] = f"{col}:"
                    ws[f'A{row}'].font = Font(bold=True)
                    row += 1
                    for error_type, count in errors.items():
                        ws[f'B{row}'] = f"{error_type}: {count}"
                        row += 1
                        
            elif rule_name == 'null_cost_values':
                ws[f'A{row}'] = "Cost Error Breakdown:"
                ws[f'A{row}'].font = Font(bold=True)
                row += 1
                ws[f'A{row}'] = "Completed Shipments"
                ws[f'B{row}'] = result['completed_shipments']
                row += 1
                ws[f'A{row}'] = "Null Costs (Completed)"
                ws[f'B{row}'] = result['null_costs_completed']
                row += 1
                ws[f'A{row}'] = "Zero/Negative Costs"
                ws[f'B{row}'] = result['zero_negative_costs']
                
            elif rule_name == 'mismatched_delivery_status':
                ws[f'A{row}'] = "Status Error Breakdown:"
                ws[f'A{row}'].font = Font(bold=True)
                row += 1
                ws[f'A{row}'] = "Delivered but No Timestamp"
                ws[f'B{row}'] = result['delivered_no_timestamp']
                row += 1
                ws[f'A{row}'] = "Timestamp but Not Delivered"
                ws[f'B{row}'] = result['timestamp_not_delivered']
                row += 1
                ws[f'A{row}'] = "Shipped but No Timestamp"
                ws[f'B{row}'] = result['shipped_no_timestamp']
                row += 1
                ws[f'A{row}'] = "Invalid Status Values"
                ws[f'B{row}'] = result['invalid_status']
            
            row += 2  # Add space between rules
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def _create_error_trends_sheet(self, wb: openpyxl.Workbook, validation_results: Dict[str, Any]):
        """
        Create error trends sheet for historical analysis
        """
        ws = wb.create_sheet("Error Trends")
        
        # Title
        ws['A1'] = "Error Rate Trends"
        ws['A1'].font = Font(size=16, bold=True)
        ws.merge_cells('A1:D1')
        
        # Create trend data
        trend_data = []
        for rule_name, result in validation_results['detailed_results'].items():
            trend_data.append({
                'Rule': rule_name.replace('_', ' ').title(),
                'Error Rate': result['error_rate'],
                'Severity': result['severity'].upper(),
                'Status': 'PASSED' if result['passed'] else 'FAILED'
            })
        
        # Convert to DataFrame and write to sheet
        df = pd.DataFrame(trend_data)
        for r in dataframe_to_rows(df, index=False, header=True):
            ws.append(r)
        
        # Format headers
        for cell in ws[3]:
            cell.font = Font(bold=True)
            cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def _create_recommendations_sheet(self, wb: openpyxl.Workbook, validation_results: Dict[str, Any]):
        """
        Create recommendations sheet with actionable insights
        """
        ws = wb.create_sheet("Recommendations")
        
        # Title
        ws['A1'] = "Data Quality Recommendations"
        ws['A1'].font = Font(size=16, bold=True)
        ws.merge_cells('A1:D1')
        
        # Generate recommendations based on validation results
        recommendations = []
        
        for rule_name, result in validation_results['detailed_results'].items():
            if not result['passed']:
                if rule_name == 'missing_shipment_ids':
                    recommendations.append({
                        'Priority': 'HIGH',
                        'Issue': 'Missing Shipment IDs',
                        'Recommendation': 'Implement data validation at source system to prevent null/empty shipment IDs',
                        'Action': 'Add NOT NULL constraints and validation rules in ETL process'
                    })
                elif rule_name == 'incorrect_timestamps':
                    recommendations.append({
                        'Priority': 'HIGH',
                        'Issue': 'Incorrect Timestamps',
                        'Recommendation': 'Standardize timestamp formats and validate date ranges',
                        'Action': 'Update ETL process to validate and format timestamps consistently'
                    })
                elif rule_name == 'null_cost_values':
                    recommendations.append({
                        'Priority': 'MEDIUM',
                        'Issue': 'Null Cost Values',
                        'Recommendation': 'Ensure cost data is captured for all completed shipments',
                        'Action': 'Review cost calculation logic and add validation for completed shipments'
                    })
                elif rule_name == 'mismatched_delivery_status':
                    recommendations.append({
                        'Priority': 'MEDIUM',
                        'Issue': 'Mismatched Delivery Status',
                        'Recommendation': 'Synchronize delivery status with actual delivery timestamps',
                        'Action': 'Implement business rules to validate status consistency'
                    })
        
        # Add general recommendations
        summary = validation_results['overall_summary']
        if summary['overall_error_rate'] > 0.05:  # 5% threshold
            recommendations.append({
                'Priority': 'CRITICAL',
                'Issue': 'High Overall Error Rate',
                'Recommendation': 'Implement comprehensive data quality monitoring',
                'Action': 'Set up real-time alerts and automated data quality checks'
            })
        
        # Write recommendations to sheet
        if recommendations:
            # Headers
            headers = ["Priority", "Issue", "Recommendation", "Action"]
            for col, header in enumerate(headers, 1):
                cell = ws.cell(row=3, column=col, value=header)
                cell.font = Font(bold=True)
                cell.fill = PatternFill(start_color="CCCCCC", end_color="CCCCCC", fill_type="solid")
            
            # Data
            for row, rec in enumerate(recommendations, 4):
                ws.cell(row=row, column=1, value=rec['Priority'])
                ws.cell(row=row, column=2, value=rec['Issue'])
                ws.cell(row=row, column=3, value=rec['Recommendation'])
                ws.cell(row=row, column=4, value=rec['Action'])
                
                # Color code based on priority
                if rec['Priority'] == 'CRITICAL':
                    fill_color = "FFCCCC"
                elif rec['Priority'] == 'HIGH':
                    fill_color = "FFFFCC"
                else:
                    fill_color = "CCFFCC"
                
                for col in range(1, 5):
                    ws.cell(row=row, column=col).fill = PatternFill(
                        start_color=fill_color, end_color=fill_color, fill_type="solid"
                    )
        else:
            ws['A3'] = "No critical issues found. Data quality is within acceptable limits."
            ws['A3'].font = Font(bold=True, color="008000")
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
