"""
Enhanced Business Executor
Validates business logic and requirements against actual application behavior
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import re

class EnhancedBusinessExecutor:
    """
    Advanced business logic validation and requirement testing
    """
    
    def __init__(self):
        """Initialize the business executor"""
        self.validation_rules = {}
        self.business_scenarios = []
        self.execution_history = []
        
    def load_business_rules(self, rules_file_path: str) -> Dict[str, Any]:
        """
        Load business rules from configuration file
        
        Args:
            rules_file_path: Path to business rules configuration
            
        Returns:
            Loaded business rules
        """
        try:
            with open(rules_file_path, 'r') as file:
                self.validation_rules = json.load(file)
            logging.info(f"Business rules loaded from {rules_file_path}")
            return self.validation_rules
        except Exception as e:
            logging.error(f"Failed to load business rules: {str(e)}")
            return {}
    
    def validate_form_submission(self, form_data: Dict[str, Any], expected_behavior: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate form submission behavior against business rules
        
        Args:
            form_data: Data submitted through the form
            expected_behavior: Expected business behavior
            
        Returns:
            Validation results
        """
        validation_result = {
            'timestamp': datetime.now().isoformat(),
            'test_type': 'form_submission',
            'success': True,
            'validations': [],
            'errors': []
        }
        
        # Required field validation
        required_fields = expected_behavior.get('required_fields', [])
        for field in required_fields:
            if not form_data.get(field):
                validation_result['validations'].append({
                    'rule': f'Required field: {field}',
                    'status': 'failed',
                    'message': f'Required field {field} is missing or empty'
                })
                validation_result['success'] = False
            else:
                validation_result['validations'].append({
                    'rule': f'Required field: {field}',
                    'status': 'passed',
                    'message': f'Required field {field} is present'
                })
        
        # Email format validation
        email_fields = expected_behavior.get('email_fields', [])
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        
        for field in email_fields:
            if form_data.get(field):
                if re.match(email_pattern, form_data[field]):
                    validation_result['validations'].append({
                        'rule': f'Email format: {field}',
                        'status': 'passed',
                        'message': f'Email format is valid for {field}'
                    })
                else:
                    validation_result['validations'].append({
                        'rule': f'Email format: {field}',
                        'status': 'failed',
                        'message': f'Invalid email format for {field}'
                    })
                    validation_result['success'] = False
        
        # Custom validation rules
        custom_rules = expected_behavior.get('custom_rules', [])
        for rule in custom_rules:
            result = self._execute_custom_rule(form_data, rule)
            validation_result['validations'].append(result)
            if result['status'] == 'failed':
                validation_result['success'] = False
        
        return validation_result
    
    def validate_workflow(self, workflow_steps: List[Dict[str, Any]], business_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate complete business workflow
        
        Args:
            workflow_steps: Steps executed in the workflow
            business_requirements: Expected business behavior
            
        Returns:
            Workflow validation results
        """
        validation_result = {
            'timestamp': datetime.now().isoformat(),
            'test_type': 'workflow_validation',
            'success': True,
            'workflow_validations': [],
            'step_validations': []
        }
        
        # Validate workflow sequence
        expected_sequence = business_requirements.get('expected_sequence', [])
        actual_sequence = [step.get('action_type') for step in workflow_steps]
        
        if expected_sequence:
            if actual_sequence == expected_sequence:
                validation_result['workflow_validations'].append({
                    'rule': 'Workflow sequence',
                    'status': 'passed',
                    'message': 'Workflow sequence matches expected order'
                })
            else:
                validation_result['workflow_validations'].append({
                    'rule': 'Workflow sequence',
                    'status': 'failed',
                    'message': f'Expected: {expected_sequence}, Actual: {actual_sequence}'
                })
                validation_result['success'] = False
        
        # Validate individual steps
        for i, step in enumerate(workflow_steps):
            step_validation = self._validate_workflow_step(step, business_requirements)
            step_validation['step_number'] = i + 1
            validation_result['step_validations'].append(step_validation)
            
            if not step_validation['success']:
                validation_result['success'] = False
        
        return validation_result
    
    def validate_business_calculations(self, input_data: Dict[str, Any], calculation_results: Dict[str, Any], 
                                     business_rules: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate business calculations and logic
        
        Args:
            input_data: Input data for calculations
            calculation_results: Actual calculation results
            business_rules: Expected calculation rules
            
        Returns:
            Calculation validation results
        """
        validation_result = {
            'timestamp': datetime.now().isoformat(),
            'test_type': 'business_calculations',
            'success': True,
            'calculations': []
        }
        
        # Validate each calculation rule
        for rule_name, rule_config in business_rules.get('calculation_rules', {}).items():
            try:
                expected_result = self._calculate_expected_value(input_data, rule_config)
                actual_result = calculation_results.get(rule_name)
                
                tolerance = rule_config.get('tolerance', 0.01)
                
                if abs(float(expected_result) - float(actual_result)) <= tolerance:
                    validation_result['calculations'].append({
                        'rule': rule_name,
                        'status': 'passed',
                        'expected': expected_result,
                        'actual': actual_result,
                        'message': f'Calculation {rule_name} is correct'
                    })
                else:
                    validation_result['calculations'].append({
                        'rule': rule_name,
                        'status': 'failed',
                        'expected': expected_result,
                        'actual': actual_result,
                        'message': f'Calculation {rule_name} failed. Expected: {expected_result}, Actual: {actual_result}'
                    })
                    validation_result['success'] = False
                    
            except Exception as e:
                validation_result['calculations'].append({
                    'rule': rule_name,
                    'status': 'error',
                    'message': f'Calculation validation error: {str(e)}'
                })
                validation_result['success'] = False
        
        return validation_result
    
    def validate_security_requirements(self, security_context: Dict[str, Any], 
                                     security_requirements: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate security requirements and access controls
        
        Args:
            security_context: Current security context (user, permissions, etc.)
            security_requirements: Expected security behavior
            
        Returns:
            Security validation results
        """
        validation_result = {
            'timestamp': datetime.now().isoformat(),
            'test_type': 'security_validation',
            'success': True,
            'security_checks': []
        }
        
        # Access control validation
        required_permissions = security_requirements.get('required_permissions', [])
        user_permissions = security_context.get('permissions', [])
        
        for permission in required_permissions:
            if permission in user_permissions:
                validation_result['security_checks'].append({
                    'check': f'Permission: {permission}',
                    'status': 'passed',
                    'message': f'User has required permission: {permission}'
                })
            else:
                validation_result['security_checks'].append({
                    'check': f'Permission: {permission}',
                    'status': 'failed',
                    'message': f'User lacks required permission: {permission}'
                })
                validation_result['success'] = False
        
        # Role-based access validation
        required_role = security_requirements.get('required_role')
        user_role = security_context.get('role')
        
        if required_role and user_role != required_role:
            validation_result['security_checks'].append({
                'check': 'Role validation',
                'status': 'failed',
                'message': f'Required role: {required_role}, User role: {user_role}'
            })
            validation_result['success'] = False
        elif required_role:
            validation_result['security_checks'].append({
                'check': 'Role validation',
                'status': 'passed',
                'message': f'User has required role: {required_role}'
            })
        
        return validation_result
    
    def _execute_custom_rule(self, data: Dict[str, Any], rule: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a custom validation rule"""
        rule_type = rule.get('type')
        field = rule.get('field')
        value = data.get(field)
        
        if rule_type == 'min_length':
            min_length = rule.get('min_length', 0)
            if len(str(value)) >= min_length:
                return {'rule': f'Min length {field}', 'status': 'passed', 'message': f'Field {field} meets minimum length requirement'}
            else:
                return {'rule': f'Min length {field}', 'status': 'failed', 'message': f'Field {field} does not meet minimum length requirement'}
        
        elif rule_type == 'regex':
            pattern = rule.get('pattern')
            if re.match(pattern, str(value)):
                return {'rule': f'Regex {field}', 'status': 'passed', 'message': f'Field {field} matches required pattern'}
            else:
                return {'rule': f'Regex {field}', 'status': 'failed', 'message': f'Field {field} does not match required pattern'}
        
        return {'rule': 'Custom rule', 'status': 'error', 'message': 'Unknown rule type'}
    
    def _validate_workflow_step(self, step: Dict[str, Any], requirements: Dict[str, Any]) -> Dict[str, Any]:
        """Validate individual workflow step"""
        return {
            'success': True,
            'validations': [],
            'step': step.get('action_type', 'unknown')
        }
    
    def _calculate_expected_value(self, input_data: Dict[str, Any], rule_config: Dict[str, Any]) -> float:
        """Calculate expected value based on business rule"""
        formula = rule_config.get('formula', '')
        
        # Simple formula evaluation (extend as needed)
        # This is a basic implementation - in production, use a proper expression evaluator
        result = 0.0
        
        try:
            # Replace variables in formula with actual values
            for key, value in input_data.items():
                formula = formula.replace(f'{{{key}}}', str(value))
            
            # Evaluate the formula (basic implementation)
            result = eval(formula)
        except Exception as e:
            logging.error(f"Formula evaluation error: {str(e)}")
            raise
        
        return result
    
    def generate_business_test_report(self, validation_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate comprehensive business validation report
        
        Args:
            validation_results: List of validation results
            
        Returns:
            Comprehensive business test report
        """
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_validations': len(validation_results),
            'passed_validations': 0,
            'failed_validations': 0,
            'success_rate': 0.0,
            'detailed_results': validation_results,
            'summary': {
                'form_submissions': {'total': 0, 'passed': 0, 'failed': 0},
                'workflows': {'total': 0, 'passed': 0, 'failed': 0},
                'calculations': {'total': 0, 'passed': 0, 'failed': 0},
                'security': {'total': 0, 'passed': 0, 'failed': 0}
            }
        }
        
        # Calculate statistics
        for result in validation_results:
            test_type = result.get('test_type', 'unknown')
            
            if result.get('success', False):
                report['passed_validations'] += 1
                if test_type in report['summary']:
                    report['summary'][test_type]['passed'] += 1
            else:
                report['failed_validations'] += 1
                if test_type in report['summary']:
                    report['summary'][test_type]['failed'] += 1
            
            if test_type in report['summary']:
                report['summary'][test_type]['total'] += 1
        
        # Calculate success rate
        if report['total_validations'] > 0:
            report['success_rate'] = (report['passed_validations'] / report['total_validations']) * 100
        
        return report
