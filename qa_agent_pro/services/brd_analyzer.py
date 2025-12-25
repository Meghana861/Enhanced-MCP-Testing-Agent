"""
BRD Analyzer
Business Requirements Document analyzer for generating test scenarios
"""

import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import json
import re
from pathlib import Path

class BRDAnalyzer:
    """
    Business Requirements Document analyzer for automated test generation
    """
    
    def __init__(self):
        """Initialize the BRD analyzer"""
        self.requirements = {}
        self.test_scenarios = []
        self.business_rules = {}
        self.user_stories = []
        
    def analyze_brd_document(self, brd_content: str, document_type: str = 'text') -> Dict[str, Any]:
        """
        Analyze Business Requirements Document and extract testable requirements
        
        Args:
            brd_content: Content of the BRD document
            document_type: Type of document (text, json, xml)
            
        Returns:
            Analysis results with extracted requirements
        """
        analysis_result = {
            'timestamp': datetime.now().isoformat(),
            'document_type': document_type,
            'requirements_extracted': 0,
            'user_stories_found': 0,
            'business_rules_found': 0,
            'test_scenarios_generated': 0,
            'functional_requirements': [],
            'non_functional_requirements': [],
            'user_stories': [],
            'business_rules': [],
            'test_scenarios': [],
            'validation_criteria': []
        }
        
        try:
            if document_type == 'text':
                analysis_result = self._analyze_text_brd(brd_content, analysis_result)
            elif document_type == 'json':
                analysis_result = self._analyze_json_brd(brd_content, analysis_result)
            else:
                # Default to text analysis
                analysis_result = self._analyze_text_brd(brd_content, analysis_result)
            
            # Generate test scenarios from extracted requirements
            analysis_result['test_scenarios'] = self._generate_test_scenarios_from_requirements(
                analysis_result['functional_requirements'],
                analysis_result['user_stories'],
                analysis_result['business_rules']
            )
            analysis_result['test_scenarios_generated'] = len(analysis_result['test_scenarios'])
            
            logging.info(f"BRD analysis completed. Found {analysis_result['requirements_extracted']} requirements")
            
        except Exception as e:
            logging.error(f"BRD analysis failed: {str(e)}")
            analysis_result['error'] = str(e)
        
        return analysis_result
    
    def _analyze_text_brd(self, content: str, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze text-based BRD document"""
        lines = content.split('\\n')
        current_section = None
        
        # Patterns for identifying different types of requirements
        functional_patterns = [
            r'(?i)the system shall',
            r'(?i)the application must',
            r'(?i)requirement:\s*(.+)',
            r'(?i)functionality:\s*(.+)',
            r'(?i)the user can',
            r'(?i)the system will'
        ]
        
        user_story_patterns = [
            r'(?i)as a (.+), i want (.+) so that (.+)',
            r'(?i)user story:\s*(.+)',
            r'(?i)story:\s*(.+)'
        ]
        
        business_rule_patterns = [
            r'(?i)business rule:\s*(.+)',
            r'(?i)rule:\s*(.+)',
            r'(?i)validation:\s*(.+)',
            r'(?i)constraint:\s*(.+)'
        ]
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Check for section headers
            if self._is_section_header(line):
                current_section = line.lower()
                continue
            
            # Extract functional requirements
            for pattern in functional_patterns:
                match = re.search(pattern, line)
                if match:
                    requirement = {
                        'id': f"FR_{len(analysis_result['functional_requirements']) + 1:03d}",
                        'text': line,
                        'section': current_section,
                        'type': 'functional',
                        'priority': self._extract_priority(line),
                        'testable': True
                    }
                    analysis_result['functional_requirements'].append(requirement)
                    analysis_result['requirements_extracted'] += 1
                    break
            
            # Extract user stories
            for pattern in user_story_patterns:
                match = re.search(pattern, line)
                if match:
                    user_story = {
                        'id': f"US_{len(analysis_result['user_stories']) + 1:03d}",
                        'text': line,
                        'section': current_section,
                        'role': self._extract_user_role(line),
                        'goal': self._extract_user_goal(line),
                        'benefit': self._extract_user_benefit(line)
                    }
                    analysis_result['user_stories'].append(user_story)
                    analysis_result['user_stories_found'] += 1
                    break
            
            # Extract business rules
            for pattern in business_rule_patterns:
                match = re.search(pattern, line)
                if match:
                    business_rule = {
                        'id': f"BR_{len(analysis_result['business_rules']) + 1:03d}",
                        'text': line,
                        'section': current_section,
                        'type': 'business_rule',
                        'validation_required': True
                    }
                    analysis_result['business_rules'].append(business_rule)
                    analysis_result['business_rules_found'] += 1
                    break
        
        # Extract non-functional requirements
        analysis_result['non_functional_requirements'] = self._extract_non_functional_requirements(content)
        
        return analysis_result
    
    def _analyze_json_brd(self, content: str, analysis_result: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze JSON-formatted BRD document"""
        try:
            brd_data = json.loads(content)
            
            # Extract functional requirements
            functional_reqs = brd_data.get('functional_requirements', [])
            for i, req in enumerate(functional_reqs):
                requirement = {
                    'id': req.get('id', f"FR_{i+1:03d}"),
                    'text': req.get('description', req.get('text', '')),
                    'section': req.get('section', 'unknown'),
                    'type': 'functional',
                    'priority': req.get('priority', 'medium'),
                    'testable': req.get('testable', True)
                }
                analysis_result['functional_requirements'].append(requirement)
                analysis_result['requirements_extracted'] += 1
            
            # Extract user stories
            user_stories = brd_data.get('user_stories', [])
            for i, story in enumerate(user_stories):
                user_story = {
                    'id': story.get('id', f"US_{i+1:03d}"),
                    'text': story.get('description', story.get('text', '')),
                    'section': story.get('section', 'unknown'),
                    'role': story.get('role', ''),
                    'goal': story.get('goal', ''),
                    'benefit': story.get('benefit', '')
                }
                analysis_result['user_stories'].append(user_story)
                analysis_result['user_stories_found'] += 1
            
            # Extract business rules
            business_rules = brd_data.get('business_rules', [])
            for i, rule in enumerate(business_rules):
                business_rule = {
                    'id': rule.get('id', f"BR_{i+1:03d}"),
                    'text': rule.get('description', rule.get('text', '')),
                    'section': rule.get('section', 'unknown'),
                    'type': 'business_rule',
                    'validation_required': rule.get('validation_required', True)
                }
                analysis_result['business_rules'].append(business_rule)
                analysis_result['business_rules_found'] += 1
            
            # Extract non-functional requirements
            nfr_data = brd_data.get('non_functional_requirements', [])
            for nfr in nfr_data:
                analysis_result['non_functional_requirements'].append({
                    'id': nfr.get('id', ''),
                    'text': nfr.get('description', ''),
                    'category': nfr.get('category', 'performance'),
                    'measurable': nfr.get('measurable', False)
                })
            
        except json.JSONDecodeError as e:
            logging.error(f"Invalid JSON in BRD document: {str(e)}")
            analysis_result['error'] = f"Invalid JSON: {str(e)}"
        
        return analysis_result
    
    def _generate_test_scenarios_from_requirements(self, functional_reqs: List[Dict], 
                                                 user_stories: List[Dict], 
                                                 business_rules: List[Dict]) -> List[Dict[str, Any]]:
        """Generate test scenarios from extracted requirements"""
        test_scenarios = []
        
        # Generate scenarios from functional requirements
        for req in functional_reqs:
            if req.get('testable', True):
                scenarios = self._create_scenarios_from_functional_requirement(req)
                test_scenarios.extend(scenarios)
        
        # Generate scenarios from user stories
        for story in user_stories:
            scenarios = self._create_scenarios_from_user_story(story)
            test_scenarios.extend(scenarios)
        
        # Generate scenarios from business rules
        for rule in business_rules:
            if rule.get('validation_required', True):
                scenarios = self._create_scenarios_from_business_rule(rule)
                test_scenarios.extend(scenarios)
        
        return test_scenarios
    
    def _create_scenarios_from_functional_requirement(self, requirement: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create test scenarios from a functional requirement"""
        scenarios = []
        req_text = requirement['text'].lower()
        
        # Positive test scenario
        positive_scenario = {
            'id': f"TS_POS_{requirement['id']}",
            'title': f"Verify {requirement['id']} - Positive Test",
            'description': f"Test that {requirement['text']}",
            'type': 'positive',
            'requirement_id': requirement['id'],
            'priority': requirement.get('priority', 'medium'),
            'steps': self._generate_test_steps_from_requirement(requirement, 'positive'),
            'expected_result': 'Requirement should be satisfied successfully'
        }
        scenarios.append(positive_scenario)
        
        # Negative test scenario
        negative_scenario = {
            'id': f"TS_NEG_{requirement['id']}",
            'title': f"Verify {requirement['id']} - Negative Test", 
            'description': f"Test edge cases and invalid inputs for {requirement['text']}",
            'type': 'negative',
            'requirement_id': requirement['id'],
            'priority': requirement.get('priority', 'medium'),
            'steps': self._generate_test_steps_from_requirement(requirement, 'negative'),
            'expected_result': 'System should handle invalid cases gracefully'
        }
        scenarios.append(negative_scenario)
        
        # Boundary test scenario (if applicable)
        if any(keyword in req_text for keyword in ['limit', 'maximum', 'minimum', 'range']):
            boundary_scenario = {
                'id': f"TS_BND_{requirement['id']}",
                'title': f"Verify {requirement['id']} - Boundary Test",
                'description': f"Test boundary conditions for {requirement['text']}",
                'type': 'boundary',
                'requirement_id': requirement['id'],
                'priority': requirement.get('priority', 'medium'),
                'steps': self._generate_test_steps_from_requirement(requirement, 'boundary'),
                'expected_result': 'System should handle boundary values correctly'
            }
            scenarios.append(boundary_scenario)
        
        return scenarios
    
    def _create_scenarios_from_user_story(self, story: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create test scenarios from a user story"""
        scenarios = []
        
        main_scenario = {
            'id': f"TS_US_{story['id']}",
            'title': f"User Story: {story['role']} - {story['goal']}",
            'description': story['text'],
            'type': 'user_story',
            'user_story_id': story['id'],
            'priority': 'high',
            'steps': self._generate_test_steps_from_user_story(story),
            'expected_result': f"User achieves the goal: {story['goal']}"
        }
        scenarios.append(main_scenario)
        
        return scenarios
    
    def _create_scenarios_from_business_rule(self, rule: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Create test scenarios from a business rule"""
        scenarios = []
        
        validation_scenario = {
            'id': f"TS_BR_{rule['id']}",
            'title': f"Business Rule Validation: {rule['id']}",
            'description': f"Validate business rule: {rule['text']}",
            'type': 'business_rule',
            'business_rule_id': rule['id'],
            'priority': 'high',
            'steps': self._generate_test_steps_from_business_rule(rule),
            'expected_result': 'Business rule should be enforced correctly'
        }
        scenarios.append(validation_scenario)
        
        return scenarios
    
    def _generate_test_steps_from_requirement(self, requirement: Dict[str, Any], scenario_type: str) -> List[str]:
        """Generate test steps from a functional requirement"""
        steps = []
        req_text = requirement['text'].lower()
        
        if scenario_type == 'positive':
            steps.append("Navigate to the relevant page/section")
            if 'login' in req_text or 'authenticate' in req_text:
                steps.append("Enter valid credentials")
                steps.append("Click login/submit button")
                steps.append("Verify successful authentication")
            elif 'form' in req_text or 'input' in req_text:
                steps.append("Fill in all required fields with valid data")
                steps.append("Submit the form")
                steps.append("Verify successful form submission")
            elif 'search' in req_text:
                steps.append("Enter valid search criteria")
                steps.append("Execute search")
                steps.append("Verify search results are displayed")
            else:
                steps.append("Perform the required action")
                steps.append("Verify the expected outcome")
        
        elif scenario_type == 'negative':
            steps.append("Navigate to the relevant page/section")
            if 'login' in req_text:
                steps.append("Enter invalid credentials")
                steps.append("Attempt to login")
                steps.append("Verify error message is displayed")
            elif 'form' in req_text:
                steps.append("Leave required fields empty or enter invalid data")
                steps.append("Attempt to submit the form")
                steps.append("Verify validation errors are displayed")
            else:
                steps.append("Perform invalid action or provide invalid input")
                steps.append("Verify appropriate error handling")
        
        elif scenario_type == 'boundary':
            steps.append("Navigate to the relevant page/section")
            steps.append("Test with minimum allowed values")
            steps.append("Test with maximum allowed values")
            steps.append("Test with values just outside the allowed range")
            steps.append("Verify boundary conditions are handled correctly")
        
        return steps
    
    def _generate_test_steps_from_user_story(self, story: Dict[str, Any]) -> List[str]:
        """Generate test steps from a user story"""
        steps = []
        
        steps.append(f"Login as {story['role']}")
        steps.append("Navigate to the relevant feature/page")
        steps.append(f"Perform actions to achieve: {story['goal']}")
        steps.append(f"Verify the benefit is realized: {story['benefit']}")
        
        return steps
    
    def _generate_test_steps_from_business_rule(self, rule: Dict[str, Any]) -> List[str]:
        """Generate test steps from a business rule"""
        steps = []
        
        steps.append("Set up test data according to business rule conditions")
        steps.append("Execute the business process/workflow")
        steps.append("Verify the business rule is enforced")
        steps.append("Test edge cases and exceptions to the rule")
        
        return steps
    
    def _is_section_header(self, line: str) -> bool:
        """Check if a line is a section header"""
        section_patterns = [
            r'^[0-9]+\.?\s+[A-Z]',  # Numbered sections
            r'^[A-Z][A-Z\s]+$',     # ALL CAPS headers
            r'^[A-Za-z\s]+:$',      # Headers ending with colon
        ]
        
        for pattern in section_patterns:
            if re.match(pattern, line.strip()):
                return True
        
        return False
    
    def _extract_priority(self, text: str) -> str:
        """Extract priority from requirement text"""
        text_lower = text.lower()
        if 'critical' in text_lower or 'high priority' in text_lower:
            return 'high'
        elif 'low priority' in text_lower or 'nice to have' in text_lower:
            return 'low'
        else:
            return 'medium'
    
    def _extract_user_role(self, text: str) -> str:
        """Extract user role from user story text"""
        match = re.search(r'(?i)as a (.+?),', text)
        return match.group(1) if match else 'user'
    
    def _extract_user_goal(self, text: str) -> str:
        """Extract user goal from user story text"""
        match = re.search(r'(?i)i want (.+?) so that', text)
        return match.group(1) if match else ''
    
    def _extract_user_benefit(self, text: str) -> str:
        """Extract user benefit from user story text"""
        match = re.search(r'(?i)so that (.+)', text)
        return match.group(1) if match else ''
    
    def _extract_non_functional_requirements(self, content: str) -> List[Dict[str, Any]]:
        """Extract non-functional requirements from content"""
        nfrs = []
        
        # Performance requirements
        perf_patterns = [
            r'(?i)response time.+?(\d+)\s*(second|millisecond)',
            r'(?i)load time.+?(\d+)\s*(second|millisecond)',
            r'(?i)throughput.+?(\d+)',
            r'(?i)concurrent users.+?(\d+)'
        ]
        
        for pattern in perf_patterns:
            matches = re.findall(pattern, content)
            for match in matches:
                nfrs.append({
                    'id': f"NFR_PERF_{len(nfrs)+1:03d}",
                    'text': f"Performance requirement: {match}",
                    'category': 'performance',
                    'measurable': True
                })
        
        # Security requirements
        security_keywords = ['security', 'encryption', 'authentication', 'authorization', 'ssl', 'https']
        lines = content.split('\\n')
        
        for line in lines:
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in security_keywords):
                if 'requirement' in line_lower or 'must' in line_lower or 'shall' in line_lower:
                    nfrs.append({
                        'id': f"NFR_SEC_{len(nfrs)+1:03d}",
                        'text': line.strip(),
                        'category': 'security',
                        'measurable': False
                    })
        
        return nfrs
    
    def export_test_scenarios(self, scenarios: List[Dict[str, Any]], output_format: str = 'json') -> str:
        """
        Export test scenarios to specified format
        
        Args:
            scenarios: List of test scenarios
            output_format: Format for export (json, csv, xml)
            
        Returns:
            Formatted test scenarios
        """
        if output_format == 'json':
            return json.dumps(scenarios, indent=2)
        elif output_format == 'csv':
            # Basic CSV implementation
            csv_lines = ['ID,Title,Type,Priority,Description']
            for scenario in scenarios:
                csv_line = f"{scenario['id']},{scenario['title']},{scenario['type']},{scenario['priority']},\"{scenario['description']}\""
                csv_lines.append(csv_line)
            return '\\n'.join(csv_lines)
        else:
            return json.dumps(scenarios, indent=2)
