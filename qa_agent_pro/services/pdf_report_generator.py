"""
PDF Report Generator
Creates comprehensive PDF reports from test execution results
"""
import os
import json
from datetime import datetime
from typing import Dict, List, Any, Optional
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor, black, white, green, red, orange
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image, PageBreak
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.lib import colors
import base64
from io import BytesIO
from PIL import Image as PILImage

class PDFReportGenerator:
    """
    Generates comprehensive PDF reports from test execution results
    """
    
    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the PDF report generator
        
        Args:
            config: Configuration dictionary
        """
        self.config = config or self._get_default_config()
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _get_default_config(self) -> Dict[str, Any]:
        """Get default configuration"""
        return {
            'page_size': A4,
            'margin': 0.75 * inch,
            'title': 'QA Agent Pro - Test Execution Report',
            'company': 'QA Testing Team',
            'include_screenshots': True,
            'include_charts': True,
            'include_details': True,
            'max_screenshot_width': 4 * inch,
            'max_screenshot_height': 3 * inch
        }
    
    def _setup_custom_styles(self) -> None:
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Title'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=HexColor('#2E3440')
        ))
        
        # Heading styles
        self.styles.add(ParagraphStyle(
            name='SectionHeading',
            parent=self.styles['Heading1'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=20,
            textColor=HexColor('#2E3440'),
            borderPadding=(0, 0, 10, 0)
        ))
        
        self.styles.add(ParagraphStyle(
            name='SubHeading',
            parent=self.styles['Heading2'],
            fontSize=14,
            spaceAfter=8,
            spaceBefore=15,
            textColor=HexColor('#3B4252')
        ))
        
        # Status styles
        self.styles.add(ParagraphStyle(
            name='StatusPassed',
            parent=self.styles['Normal'],
            textColor=HexColor('#27AE60'),
            fontSize=12,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='StatusFailed',
            parent=self.styles['Normal'],
            textColor=HexColor('#E74C3C'),
            fontSize=12,
            fontName='Helvetica-Bold'
        ))
        
        self.styles.add(ParagraphStyle(
            name='StatusError',
            parent=self.styles['Normal'],
            textColor=HexColor('#F39C12'),
            fontSize=12,
            fontName='Helvetica-Bold'
        ))
        
        # Info style
        self.styles.add(ParagraphStyle(
            name='InfoText',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=HexColor('#5D6D7E'),
            leftIndent=20
        ))
    
    def generate_report(self, suite_results: Dict[str, Any], output_path: str) -> str:
        """
        Generate a comprehensive PDF report
        
        Args:
            suite_results: Test suite execution results
            output_path: Output file path for the PDF
            
        Returns:
            Generated PDF file path
        """
        try:
            # Create the PDF document
            doc = SimpleDocTemplate(
                output_path,
                pagesize=self.config['page_size'],
                rightMargin=self.config['margin'],
                leftMargin=self.config['margin'],
                topMargin=self.config['margin'],
                bottomMargin=self.config['margin']
            )
            
            # Build the content
            content = []
            
            # Title page
            content.extend(self._build_title_page(suite_results))
            content.append(PageBreak())
            
            # Executive summary
            content.extend(self._build_executive_summary(suite_results))
            content.append(PageBreak())
            
            # Charts and metrics (if enabled)
            if self.config.get('include_charts', True):
                content.extend(self._build_charts_section(suite_results))
                content.append(PageBreak())
            
            # Detailed test results
            if self.config.get('include_details', True):
                content.extend(self._build_detailed_results(suite_results))
            
            # Build the PDF
            doc.build(content)
            
            return output_path
        
        except Exception as e:
            raise Exception(f"Failed to generate PDF report: {str(e)}")
    
    def _build_title_page(self, suite_results: Dict[str, Any]) -> List:
        """Build the title page"""
        content = []
        
        # Title
        content.append(Spacer(1, 2 * inch))
        content.append(Paragraph(self.config['title'], self.styles['CustomTitle']))
        content.append(Spacer(1, 0.5 * inch))
        
        # Subtitle
        execution_date = suite_results.get('execution_start', datetime.now().isoformat())
        try:
            date_obj = datetime.fromisoformat(execution_date.replace('Z', '+00:00'))
            formatted_date = date_obj.strftime('%B %d, %Y at %I:%M %p')
        except:
            formatted_date = execution_date
        
        content.append(Paragraph(f"Test Execution Report - {formatted_date}", self.styles['Heading2']))
        content.append(Spacer(1, 1 * inch))
        
        # Summary box
        summary_data = [
            ['Total Tests', str(suite_results.get('total_tests', 0))],
            ['Passed', str(suite_results.get('passed', 0))],
            ['Failed', str(suite_results.get('failed', 0))],
            ['Errors', str(suite_results.get('errors', 0))],
            ['Execution Time', f"{suite_results.get('execution_time', 0):.2f} seconds"],
            ['Base URL', suite_results.get('base_url', 'N/A')]
        ]
        
        summary_table = Table(summary_data, colWidths=[2.5 * inch, 3 * inch])
        summary_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTNAME', (1, 0), (1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 12),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [HexColor('#F8F9FA'), white]),
            ('GRID', (0, 0), (-1, -1), 1, HexColor('#DEE2E6'))
        ]))
        
        content.append(summary_table)
        content.append(Spacer(1, 1 * inch))
        
        # Company info
        content.append(Paragraph(f"Generated by: {self.config['company']}", self.styles['Normal']))
        content.append(Paragraph(f"Report ID: {suite_results.get('suite_id', 'N/A')}", self.styles['Normal']))
        
        return content
    
    def _build_executive_summary(self, suite_results: Dict[str, Any]) -> List:
        """Build the executive summary section"""
        content = []
        
        content.append(Paragraph("Executive Summary", self.styles['SectionHeading']))
        
        # Calculate success rate
        total_tests = suite_results.get('total_tests', 0)
        passed_tests = suite_results.get('passed', 0)
        success_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Summary text
        summary_text = f"""
        This report presents the results of automated testing performed on {suite_results.get('base_url', 'the target application')}. 
        A total of {total_tests} test cases were executed with a success rate of {success_rate:.1f}%.
        
        <b>Key Findings:</b>
        """
        
        content.append(Paragraph(summary_text, self.styles['Normal']))
        content.append(Spacer(1, 12))
        
        # Key findings
        findings = []
        
        if success_rate >= 90:
            findings.append("✓ Excellent test coverage with high success rate")
        elif success_rate >= 70:
            findings.append("⚠ Good test coverage with some issues identified")
        else:
            findings.append("✗ Multiple test failures require immediate attention")
        
        if suite_results.get('failed', 0) > 0:
            findings.append(f"• {suite_results.get('failed', 0)} test case(s) failed")
        
        if suite_results.get('errors', 0) > 0:
            findings.append(f"• {suite_results.get('errors', 0)} test case(s) encountered errors")
        
        execution_time = suite_results.get('execution_time', 0)
        avg_time = execution_time / total_tests if total_tests > 0 else 0
        findings.append(f"• Average test execution time: {avg_time:.2f} seconds")
        
        for finding in findings:
            content.append(Paragraph(finding, self.styles['Normal']))
        
        content.append(Spacer(1, 20))
        
        # Recommendations
        content.append(Paragraph("Recommendations", self.styles['SubHeading']))
        
        recommendations = []
        
        if success_rate < 70:
            recommendations.append("1. Investigate and fix failing test cases immediately")
            recommendations.append("2. Review application stability and error handling")
        
        if suite_results.get('errors', 0) > 0:
            recommendations.append("3. Check test environment configuration and dependencies")
        
        if execution_time > 300:  # 5 minutes
            recommendations.append("4. Optimize test execution time for faster feedback")
        
        if not recommendations:
            recommendations.append("• Continue monitoring test results for any degradation")
            recommendations.append("• Consider adding more comprehensive test coverage")
        
        for recommendation in recommendations:
            content.append(Paragraph(recommendation, self.styles['Normal']))
        
        return content
    
    def _build_charts_section(self, suite_results: Dict[str, Any]) -> List:
        """Build charts and metrics section"""
        content = []
        
        content.append(Paragraph("Test Results Overview", self.styles['SectionHeading']))
        
        # Create pie chart for test results
        pie_chart = self._create_pie_chart(suite_results)
        if pie_chart:
            content.append(pie_chart)
            content.append(Spacer(1, 20))
        
        # Performance metrics table
        if suite_results.get('test_results'):
            content.append(Paragraph("Performance Metrics", self.styles['SubHeading']))
            perf_table = self._create_performance_table(suite_results)
            if perf_table:
                content.append(perf_table)
        
        return content
    
    def _create_pie_chart(self, suite_results: Dict[str, Any]) -> Optional[Drawing]:
        """Create a pie chart showing test results distribution"""
        try:
            passed = suite_results.get('passed', 0)
            failed = suite_results.get('failed', 0)
            errors = suite_results.get('errors', 0)
            
            if passed + failed + errors == 0:
                return None
            
            drawing = Drawing(400, 200)
            pie = Pie()
            pie.x = 50
            pie.y = 50
            pie.width = 150
            pie.height = 150
            
            pie.data = [passed, failed, errors]
            pie.labels = ['Passed', 'Failed', 'Errors']
            pie.slices.strokeColor = colors.white
            pie.slices.strokeWidth = 2
            
            # Colors
            pie.slices[0].fillColor = HexColor('#27AE60')  # Green for passed
            pie.slices[1].fillColor = HexColor('#E74C3C')  # Red for failed
            pie.slices[2].fillColor = HexColor('#F39C12')  # Orange for errors
            
            drawing.add(pie)
            
            # Add legend
            legend_y = 170
            legend_items = [
                ('Passed', HexColor('#27AE60'), passed),
                ('Failed', HexColor('#E74C3C'), failed),
                ('Errors', HexColor('#F39C12'), errors)
            ]
            
            for i, (label, color, count) in enumerate(legend_items):
                y_pos = legend_y - (i * 20)
                # Legend color box
                drawing.add(Rect(250, y_pos, 15, 15, fillColor=color, strokeColor=colors.black))
                # Legend text
                from reportlab.graphics.shapes import String
                drawing.add(String(275, y_pos + 5, f"{label}: {count}", fontSize=12))
            
            return drawing
        
        except Exception as e:
            print(f"Failed to create pie chart: {str(e)}")
            return None
    
    def _create_performance_table(self, suite_results: Dict[str, Any]) -> Optional[Table]:
        """Create performance metrics table"""
        try:
            test_results = suite_results.get('test_results', [])
            if not test_results:
                return None
            
            # Calculate metrics
            execution_times = [result.get('execution_time', 0) for result in test_results]
            avg_time = sum(execution_times) / len(execution_times)
            min_time = min(execution_times)
            max_time = max(execution_times)
            
            data = [
                ['Metric', 'Value'],
                ['Total Tests', str(len(test_results))],
                ['Average Execution Time', f"{avg_time:.2f} seconds"],
                ['Fastest Test', f"{min_time:.2f} seconds"],
                ['Slowest Test', f"{max_time:.2f} seconds"],
                ['Total Execution Time', f"{suite_results.get('execution_time', 0):.2f} seconds"]
            ]
            
            table = Table(data, colWidths=[3 * inch, 2 * inch])
            table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#F8F9FA'), white]),
                ('GRID', (0, 0), (-1, -1), 1, HexColor('#DEE2E6')),
                ('BACKGROUND', (0, 0), (-1, 0), HexColor('#6C757D')),
                ('TEXTCOLOR', (0, 0), (-1, 0), white)
            ]))
            
            return table
        
        except Exception as e:
            print(f"Failed to create performance table: {str(e)}")
            return None
    
    def _build_detailed_results(self, suite_results: Dict[str, Any]) -> List:
        """Build detailed test results section"""
        content = []
        
        content.append(Paragraph("Detailed Test Results", self.styles['SectionHeading']))
        
        test_results = suite_results.get('test_results', [])
        
        for i, test_result in enumerate(test_results, 1):
            # Test header
            test_name = test_result.get('test_name', f'Test {i}')
            status = test_result.get('status', 'unknown').upper()
            
            # Choose style based on status
            if status == 'PASSED':
                status_style = self.styles['StatusPassed']
            elif status == 'FAILED':
                status_style = self.styles['StatusFailed']
            else:
                status_style = self.styles['StatusError']
            
            content.append(Paragraph(f"Test {i}: {test_name}", self.styles['SubHeading']))
            content.append(Paragraph(f"Status: {status}", status_style))
            content.append(Paragraph(f"Execution Time: {test_result.get('execution_time', 0):.2f} seconds", self.styles['Normal']))
            
            # Error message if present
            if test_result.get('error_message'):
                content.append(Paragraph(f"Error: {test_result.get('error_message')}", self.styles['StatusFailed']))
            
            # Steps executed
            steps = test_result.get('steps_executed', [])
            if steps:
                content.append(Paragraph("Steps Executed:", self.styles['Normal']))
                
                steps_data = [['Step', 'Action', 'Status']]
                for step in steps:
                    step_num = str(step.get('step', 'N/A'))
                    action = step.get('action', 'Unknown')
                    step_status = '✓ Success' if step.get('success') else '✗ Failed'
                    steps_data.append([step_num, action, step_status])
                
                steps_table = Table(steps_data, colWidths=[0.8 * inch, 2.5 * inch, 1.2 * inch])
                steps_table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 9),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#F8F9FA'), white]),
                    ('GRID', (0, 0), (-1, -1), 1, HexColor('#DEE2E6')),
                    ('BACKGROUND', (0, 0), (-1, 0), HexColor('#6C757D')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), white)
                ]))
                
                content.append(steps_table)
            
            # Assertions
            assertions = test_result.get('assertions', [])
            if assertions:
                content.append(Spacer(1, 10))
                content.append(Paragraph("Assertions:", self.styles['Normal']))
                
                assertions_data = [['Type', 'Expected', 'Actual', 'Result']]
                for assertion in assertions:
                    assertion_type = assertion.get('type', 'Unknown')
                    expected = str(assertion.get('expected', 'N/A'))[:50]  # Truncate long values
                    actual = str(assertion.get('actual', 'N/A'))[:50]
                    result = '✓ Pass' if assertion.get('passed') else '✗ Fail'
                    assertions_data.append([assertion_type, expected, actual, result])
                
                assertions_table = Table(assertions_data, colWidths=[1.5 * inch, 1.5 * inch, 1.5 * inch, 0.8 * inch])
                assertions_table.setStyle(TableStyle([
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, -1), 8),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [HexColor('#F8F9FA'), white]),
                    ('GRID', (0, 0), (-1, -1), 1, HexColor('#DEE2E6')),
                    ('BACKGROUND', (0, 0), (-1, 0), HexColor('#6C757D')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), white)
                ]))
                
                content.append(assertions_table)
            
            # Screenshot if available
            if test_result.get('screenshot_path') and self.config.get('include_screenshots', True):
                content.append(Spacer(1, 10))
                screenshot = self._add_screenshot(test_result.get('screenshot_path'))
                if screenshot:
                    content.append(Paragraph("Screenshot:", self.styles['Normal']))
                    content.append(screenshot)
            
            content.append(Spacer(1, 20))
            
            # Page break after every 3 tests to avoid overcrowding
            if i % 3 == 0 and i < len(test_results):
                content.append(PageBreak())
        
        return content
    
    def _add_screenshot(self, screenshot_path: str) -> Optional[Image]:
        """Add screenshot to the report"""
        try:
            if not os.path.exists(screenshot_path):
                return None
            
            # Open and resize image if necessary
            with PILImage.open(screenshot_path) as img:
                # Calculate size maintaining aspect ratio
                max_width = self.config.get('max_screenshot_width', 4 * inch)
                max_height = self.config.get('max_screenshot_height', 3 * inch)
                
                # Calculate scaling factor
                width_ratio = max_width / img.width
                height_ratio = max_height / img.height
                scale_factor = min(width_ratio, height_ratio, 1.0)  # Don't upscale
                
                new_width = img.width * scale_factor
                new_height = img.height * scale_factor
                
                # Create ReportLab Image
                return Image(screenshot_path, width=new_width, height=new_height)
        
        except Exception as e:
            print(f"Failed to add screenshot {screenshot_path}: {str(e)}")
            return None
    
    def generate_downloadable_scripts(self, test_cases: List[Dict[str, Any]], output_dir: str) -> Dict[str, str]:
        """
        Generate downloadable test scripts in various formats
        
        Args:
            test_cases: List of test case dictionaries
            output_dir: Output directory for scripts
            
        Returns:
            Dictionary mapping format to file path
        """
        os.makedirs(output_dir, exist_ok=True)
        generated_files = {}
        
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # Generate Python/Selenium script
            python_script = self._generate_python_script(test_cases)
            python_path = os.path.join(output_dir, f"test_automation_{timestamp}.py")
            with open(python_path, 'w', encoding='utf-8') as f:
                f.write(python_script)
            generated_files['python'] = python_path
            
            # Generate JSON test data
            json_path = os.path.join(output_dir, f"test_data_{timestamp}.json")
            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(test_cases, f, indent=2, default=str)
            generated_files['json'] = json_path
            
            # Generate CSV summary
            csv_path = os.path.join(output_dir, f"test_summary_{timestamp}.csv")
            self._generate_csv_summary(test_cases, csv_path)
            generated_files['csv'] = csv_path
            
        except Exception as e:
            print(f"Failed to generate downloadable scripts: {str(e)}")
        
        return generated_files
    
    def _generate_python_script(self, test_cases: List[Dict[str, Any]]) -> str:
        """Generate a Python/Selenium test script"""
        script_template = '''#!/usr/bin/env python3
"""
Auto-generated Selenium Test Script
Generated by QA Agent Pro on {timestamp}
"""

import pytest
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class TestAutomation:
    """Automated test class generated from QA Agent Pro analysis"""
    
    @pytest.fixture(scope="class")
    def setup_driver(self):
        """Setup Chrome WebDriver"""
        options = ChromeOptions()
        options.add_argument('--no-sandbox')
        options.add_argument('--disable-dev-shm-usage')
        # Uncomment the next line to run headless
        # options.add_argument('--headless')
        
        driver = webdriver.Chrome(options=options)
        driver.implicitly_wait(10)
        driver.set_window_size(1920, 1080)
        
        yield driver
        driver.quit()
    
{test_methods}

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
'''
        
        test_methods = []
        
        for i, test_case in enumerate(test_cases, 1):
            test_name = test_case.get('name', f'test_{i}').replace(' ', '_').lower()
            test_name = ''.join(c for c in test_name if c.isalnum() or c == '_')
            
            method_code = f'''    def test_{test_name}(self, setup_driver):
        """
        Test: {test_case.get('name', f'Test {i}')}
        Description: {test_case.get('description', 'Auto-generated test case')}
        """
        driver = setup_driver
        wait = WebDriverWait(driver, 10)
        
        try:
            # Navigate to test URL
            driver.get("{test_case.get('url', '')}")
            
            # Wait for page to load
            wait.until(EC.presence_of_element_located((By.TAG_NAME, "body")))
'''
            
            # Add test steps
            steps = test_case.get('steps', [])
            for step in steps:
                action = step.get('action', '').lower()
                selector = step.get('selector', {})
                
                if action == 'click':
                    method_code += f'''
            # Click element
            element = wait.until(EC.element_to_be_clickable({self._format_selector(selector)}))
            element.click()
'''
                elif action in ['type', 'input']:
                    text = step.get('text', step.get('value', ''))
                    method_code += f'''
            # Enter text
            element = wait.until(EC.presence_of_element_located({self._format_selector(selector)}))
            element.clear()
            element.send_keys("{text}")
'''
                elif action == 'wait':
                    duration = step.get('duration', 1)
                    method_code += f'''
            # Wait
            time.sleep({duration})
'''
            
            # Add assertions
            assertions = test_case.get('assertions', [])
            for assertion in assertions:
                assertion_type = assertion.get('type', '').lower()
                expected = assertion.get('expected', '')
                
                if assertion_type == 'title_contains':
                    method_code += f'''
            # Assert title contains
            assert "{expected}" in driver.title, f"Title should contain '{expected}'"
'''
                elif assertion_type == 'url_contains':
                    method_code += f'''
            # Assert URL contains
            assert "{expected}" in driver.current_url, f"URL should contain '{expected}'"
'''
                elif assertion_type == 'element_exists':
                    selector = assertion.get('selector', {})
                    method_code += f'''
            # Assert element exists
            element = driver.find_element{self._format_selector(selector)}
            assert element is not None, "Element should exist"
'''
            
            method_code += '''
        except Exception as e:
            pytest.fail(f"Test failed: {str(e)}")
'''
            
            test_methods.append(method_code)
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        return script_template.format(
            timestamp=timestamp,
            test_methods='\n'.join(test_methods)
        )
    
    def _format_selector(self, selector: Dict[str, str]) -> str:
        """Format selector for Python code"""
        by_type = selector.get('by', '').lower()
        value = selector.get('value', '')
        
        by_mapping = {
            'id': 'By.ID',
            'name': 'By.NAME',
            'class': 'By.CLASS_NAME',
            'css': 'By.CSS_SELECTOR',
            'xpath': 'By.XPATH',
            'tag': 'By.TAG_NAME',
            'link_text': 'By.LINK_TEXT',
            'partial_link_text': 'By.PARTIAL_LINK_TEXT'
        }
        
        by_method = by_mapping.get(by_type, 'By.CSS_SELECTOR')
        return f'({by_method}, "{value}")'
    
    def _generate_csv_summary(self, test_cases: List[Dict[str, Any]], output_path: str) -> None:
        """Generate CSV summary of test cases"""
        import csv
        
        with open(output_path, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['Test Name', 'Description', 'URL', 'Steps Count', 'Assertions Count', 'Priority']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for i, test_case in enumerate(test_cases, 1):
                writer.writerow({
                    'Test Name': test_case.get('name', f'Test {i}'),
                    'Description': test_case.get('description', 'Auto-generated test case'),
                    'URL': test_case.get('url', ''),
                    'Steps Count': len(test_case.get('steps', [])),
                    'Assertions Count': len(test_case.get('assertions', [])),
                    'Priority': test_case.get('priority', 'Medium')
                })

# Global instance
pdf_generator = PDFReportGenerator()
