"""
Test Data Generator
Generates realistic test data for various testing scenarios
"""

import random
import string
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import json
from faker import Faker
import uuid

class TestDataGenerator:
    """
    Advanced test data generator for creating realistic test datasets
    """
    
    def __init__(self, locale: str = 'en_US'):
        """
        Initialize the test data generator
        
        Args:
            locale: Locale for generating localized data
        """
        self.fake = Faker(locale)
        self.generated_data = {}
        
    def generate_user_data(self, count: int = 1, user_type: str = 'standard') -> List[Dict[str, Any]]:
        """
        Generate realistic user data
        
        Args:
            count: Number of user records to generate
            user_type: Type of user (standard, admin, guest)
            
        Returns:
            List of user data dictionaries
        """
        users = []
        
        for _ in range(count):
            user = {
                'user_id': str(uuid.uuid4()),
                'username': self.fake.user_name(),
                'email': self.fake.email(),
                'first_name': self.fake.first_name(),
                'last_name': self.fake.last_name(),
                'full_name': self.fake.name(),
                'phone': self.fake.phone_number(),
                'date_of_birth': self.fake.date_of_birth(minimum_age=18, maximum_age=80).isoformat(),
                'address': {
                    'street': self.fake.street_address(),
                    'city': self.fake.city(),
                    'state': self.fake.state(),
                    'zip_code': self.fake.zipcode(),
                    'country': self.fake.country()
                },
                'created_at': self.fake.date_time_between(start_date='-2y', end_date='now').isoformat(),
                'is_active': random.choice([True, False]),
                'user_type': user_type
            }
            
            # Add specific fields based on user type
            if user_type == 'admin':
                user['permissions'] = ['read', 'write', 'delete', 'admin']
                user['access_level'] = 'admin'
            elif user_type == 'guest':
                user['permissions'] = ['read']
                user['access_level'] = 'guest'
            else:
                user['permissions'] = ['read', 'write']
                user['access_level'] = 'standard'
            
            users.append(user)
        
        return users
    
    def generate_form_data(self, form_fields: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate form data based on field definitions
        
        Args:
            form_fields: List of form field definitions
            
        Returns:
            Dictionary with generated form data
        """
        form_data = {}
        
        for field in form_fields:
            field_name = field.get('name', '')
            field_type = field.get('type', 'text')
            required = field.get('required', False)
            
            if not field_name:
                continue
            
            # Generate data based on field type
            if field_type == 'email':
                form_data[field_name] = self.fake.email()
            elif field_type == 'password':
                form_data[field_name] = self._generate_password()
            elif field_type == 'text' or field_type == 'input':
                if 'name' in field_name.lower():
                    form_data[field_name] = self.fake.name()
                elif 'phone' in field_name.lower():
                    form_data[field_name] = self.fake.phone_number()
                elif 'address' in field_name.lower():
                    form_data[field_name] = self.fake.address()
                elif 'company' in field_name.lower():
                    form_data[field_name] = self.fake.company()
                else:
                    form_data[field_name] = self.fake.text(max_nb_chars=50)
            elif field_type == 'number':
                form_data[field_name] = random.randint(1, 1000)
            elif field_type == 'date':
                form_data[field_name] = self.fake.date().isoformat()
            elif field_type == 'select':
                options = field.get('options', ['Option 1', 'Option 2', 'Option 3'])
                form_data[field_name] = random.choice(options)
            elif field_type == 'checkbox':
                form_data[field_name] = random.choice([True, False])
            elif field_type == 'textarea':
                form_data[field_name] = self.fake.text(max_nb_chars=200)
            else:
                form_data[field_name] = self.fake.word()
        
        return form_data
    
    def generate_invalid_form_data(self, form_fields: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate invalid form data for negative testing
        
        Args:
            form_fields: List of form field definitions
            
        Returns:
            Dictionary with invalid form data
        """
        invalid_data = {}
        
        for field in form_fields:
            field_name = field.get('name', '')
            field_type = field.get('type', 'text')
            required = field.get('required', False)
            
            if not field_name:
                continue
            
            # Generate invalid data based on field type
            if field_type == 'email':
                invalid_emails = ['invalid-email', '@domain.com', 'user@', 'plaintext']
                invalid_data[field_name] = random.choice(invalid_emails)
            elif field_type == 'password':
                # Weak passwords
                weak_passwords = ['123', 'password', 'abc', '']
                invalid_data[field_name] = random.choice(weak_passwords)
            elif field_type == 'number':
                # Invalid numbers
                invalid_numbers = ['abc', '-1', '999999999999', '']
                invalid_data[field_name] = random.choice(invalid_numbers)
            elif field_type == 'date':
                # Invalid dates
                invalid_dates = ['invalid-date', '32/13/2023', '2023-13-32', '']
                invalid_data[field_name] = random.choice(invalid_dates)
            elif required:
                # Empty value for required fields
                invalid_data[field_name] = ''
            else:
                # Extremely long values
                invalid_data[field_name] = 'x' * 1000
        
        return invalid_data
    
    def generate_api_test_data(self, api_spec: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate test data for API testing
        
        Args:
            api_spec: API specification dictionary
            
        Returns:
            Generated API test data
        """
        test_data = {
            'valid_requests': [],
            'invalid_requests': [],
            'edge_cases': []
        }
        
        # Generate valid request data
        if 'parameters' in api_spec:
            valid_request = {}
            for param in api_spec['parameters']:
                param_name = param.get('name', '')
                param_type = param.get('type', 'string')
                
                if param_type == 'string':
                    valid_request[param_name] = self.fake.word()
                elif param_type == 'integer':
                    valid_request[param_name] = random.randint(1, 100)
                elif param_type == 'boolean':
                    valid_request[param_name] = random.choice([True, False])
                elif param_type == 'array':
                    valid_request[param_name] = [self.fake.word() for _ in range(3)]
                
            test_data['valid_requests'].append(valid_request)
        
        # Generate invalid request data
        invalid_request = {}
        for param in api_spec.get('parameters', []):
            param_name = param.get('name', '')
            param_type = param.get('type', 'string')
            
            if param_type == 'string':
                invalid_request[param_name] = 123  # Wrong type
            elif param_type == 'integer':
                invalid_request[param_name] = 'invalid'  # Wrong type
            elif param_type == 'boolean':
                invalid_request[param_name] = 'maybe'  # Wrong type
        
        test_data['invalid_requests'].append(invalid_request)
        
        return test_data
    
    def generate_boundary_values(self, field_type: str, constraints: Dict[str, Any] = None) -> List[Any]:
        """
        Generate boundary values for testing
        
        Args:
            field_type: Type of field (string, number, date, etc.)
            constraints: Field constraints (min, max, etc.)
            
        Returns:
            List of boundary values
        """
        constraints = constraints or {}
        boundary_values = []
        
        if field_type == 'string':
            min_length = constraints.get('min_length', 0)
            max_length = constraints.get('max_length', 255)
            
            boundary_values.extend([
                '',  # Empty string
                'x' * min_length,  # Minimum length
                'x' * (min_length - 1) if min_length > 0 else '',  # Below minimum
                'x' * max_length,  # Maximum length
                'x' * (max_length + 1),  # Above maximum
            ])
        
        elif field_type == 'number':
            min_value = constraints.get('min_value', 0)
            max_value = constraints.get('max_value', 1000)
            
            boundary_values.extend([
                min_value,
                min_value - 1,
                max_value,
                max_value + 1,
                0,
                -1
            ])
        
        elif field_type == 'date':
            min_date = constraints.get('min_date', datetime(1900, 1, 1))
            max_date = constraints.get('max_date', datetime(2100, 12, 31))
            
            boundary_values.extend([
                min_date.isoformat(),
                (min_date - timedelta(days=1)).isoformat(),
                max_date.isoformat(),
                (max_date + timedelta(days=1)).isoformat(),
                datetime.now().isoformat()
            ])
        
        return boundary_values
    
    def generate_sql_injection_payloads(self) -> List[str]:
        """
        Generate SQL injection test payloads
        
        Returns:
            List of SQL injection payloads
        """
        payloads = [
            "' OR '1'='1",
            "'; DROP TABLE users; --",
            "' UNION SELECT * FROM users --",
            "admin'--",
            "admin'/*",
            "' OR 1=1--",
            "' OR 'a'='a",
            "\"; DROP TABLE users; --",
            "1' OR '1'='1' --",
            "x'; DELETE FROM users WHERE 't'='t"
        ]
        
        return payloads
    
    def generate_xss_payloads(self) -> List[str]:
        """
        Generate XSS (Cross-Site Scripting) test payloads
        
        Returns:
            List of XSS payloads
        """
        payloads = [
            "<script>alert('XSS')</script>",
            "<img src=x onerror=alert('XSS')>",
            "<svg onload=alert('XSS')>",
            "javascript:alert('XSS')",
            "<iframe src='javascript:alert(1)'></iframe>",
            "<body onload=alert('XSS')>",
            "<script>document.location='http://malicious.com'</script>",
            "'><script>alert('XSS')</script>",
            "\"><script>alert('XSS')</script>",
            "<ScRiPt>alert('XSS')</ScRiPt>"
        ]
        
        return payloads
    
    def generate_file_upload_test_files(self) -> List[Dict[str, Any]]:
        """
        Generate test files for file upload testing
        
        Returns:
            List of test file configurations
        """
        test_files = [
            # Valid files
            {'name': 'test.txt', 'content': 'This is a test file', 'size': 18, 'type': 'text/plain'},
            {'name': 'image.jpg', 'content': 'fake_image_content', 'size': 1024, 'type': 'image/jpeg'},
            {'name': 'document.pdf', 'content': 'fake_pdf_content', 'size': 2048, 'type': 'application/pdf'},
            
            # Invalid files
            {'name': 'malicious.exe', 'content': 'executable_content', 'size': 512, 'type': 'application/exe'},
            {'name': 'huge_file.txt', 'content': 'x' * 10000000, 'size': 10000000, 'type': 'text/plain'},  # 10MB
            {'name': '', 'content': 'content', 'size': 7, 'type': 'text/plain'},  # Empty filename
            {'name': '../../../etc/passwd', 'content': 'malicious', 'size': 9, 'type': 'text/plain'},  # Path traversal
        ]
        
        return test_files
    
    def generate_performance_test_data(self, data_size: str = 'medium') -> Dict[str, Any]:
        """
        Generate data for performance testing
        
        Args:
            data_size: Size of data to generate (small, medium, large)
            
        Returns:
            Performance test data
        """
        size_configs = {
            'small': {'users': 10, 'records': 100, 'requests': 50},
            'medium': {'users': 100, 'records': 1000, 'requests': 500},
            'large': {'users': 1000, 'records': 10000, 'requests': 5000}
        }
        
        config = size_configs.get(data_size, size_configs['medium'])
        
        performance_data = {
            'users': self.generate_user_data(config['users']),
            'test_records': [
                {
                    'id': i,
                    'data': self.fake.text(max_nb_chars=100),
                    'timestamp': self.fake.date_time_between(start_date='-1y', end_date='now').isoformat()
                }
                for i in range(config['records'])
            ],
            'api_requests': [
                {
                    'endpoint': f'/api/test/{i}',
                    'method': random.choice(['GET', 'POST', 'PUT', 'DELETE']),
                    'payload': {'test_data': self.fake.word()}
                }
                for i in range(config['requests'])
            ]
        }
        
        return performance_data
    
    def _generate_password(self, length: int = 12, include_special: bool = True) -> str:
        """
        Generate a random password
        
        Args:
            length: Password length
            include_special: Whether to include special characters
            
        Returns:
            Generated password
        """
        characters = string.ascii_letters + string.digits
        if include_special:
            characters += '!@#$%^&*'
        
        return ''.join(random.choice(characters) for _ in range(length))
    
    def save_test_data(self, data: Dict[str, Any], filename: str) -> str:
        """
        Save generated test data to file
        
        Args:
            data: Test data to save
            filename: Output filename
            
        Returns:
            Path to saved file
        """
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, default=str)
            
            return filename
        except Exception as e:
            raise Exception(f"Failed to save test data: {str(e)}")
    
    def load_test_data(self, filename: str) -> Dict[str, Any]:
        """
        Load test data from file
        
        Args:
            filename: Input filename
            
        Returns:
            Loaded test data
        """
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            raise Exception(f"Failed to load test data: {str(e)}")
