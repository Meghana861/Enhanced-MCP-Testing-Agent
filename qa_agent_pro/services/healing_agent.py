"""
Healing Agent - Phase 4: Self-Correction
Analyzes ReportAnalyzerAgent output to automatically fix failed tests
and generate more robust test cases for future execution cycles.
"""

import asyncio
import json
import re
from datetime import datetime, timedelta
from dataclasses import dataclass, field
from typing import List, Dict, Optional, Any, Tuple
from enum import Enum
import hashlib
from pathlib import Path

# Import dependencies
try:
    from selenium import webdriver
    from selenium.webdriver.common.by import By
    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC
    from selenium.common.exceptions import TimeoutException, NoSuchElementException
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

class LocatorStrategy(Enum):
    """Different strategies for element location"""
    ID = "id"
    NAME = "name"
    CLASS_NAME = "class_name"
    TAG_NAME = "tag_name"
    CSS_SELECTOR = "css_selector"
    XPATH = "xpath"
    LINK_TEXT = "link_text"
    PARTIAL_LINK_TEXT = "partial_link_text"
    DATA_ATTRIBUTE = "data_attribute"
    ARIA_LABEL = "aria_label"
    TEXT_CONTENT = "text_content"
    PLACEHOLDER = "placeholder"

class HealingStrategy(Enum):
    """Different healing strategies"""
    ROBUST_LOCATOR_GENERATION = "robust_locator_generation"
    TIMEOUT_OPTIMIZATION = "timeout_optimization"
    RETRY_MECHANISM = "retry_mechanism"
    ELEMENT_FALLBACK = "element_fallback"
    WAIT_STRATEGY = "wait_strategy"
    DATA_GENERATION = "data_generation"
    ASSERTION_REFINEMENT = "assertion_refinement"

@dataclass
class LocatorCandidate:
    """Represents a potential element locator"""
    strategy: LocatorStrategy
    value: str
    priority: int
    confidence: float
    context: str
    fallback_options: List[str] = field(default_factory=list)

@dataclass
class HealingAction:
    """Represents a specific healing action to be taken"""
    test_id: str
    test_title: str
    healing_strategy: HealingStrategy
    original_issue: str
    proposed_fix: str
    confidence_score: float
    implementation_details: Dict[str, Any]
    validation_steps: List[str]
    business_impact: str
    effort_estimate: str
    success_probability: float

@dataclass
class HealedTestCase:
    """Represents a test case that has been healed"""
    original_test_id: str
    healed_test_id: str
    healing_timestamp: datetime
    healing_actions: List[HealingAction]
    original_locators: Dict[str, str]
    healed_locators: Dict[str, List[LocatorCandidate]]
    test_steps: List[Dict[str, Any]]
    validation_results: Dict[str, Any]
    priority_boost: float
    next_execution_priority: int

class HealingAgent:
    """
    Advanced self-healing agent that analyzes failures and automatically
    generates improved test cases with robust locators and strategies.
    """
    
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.selenium_available = SELENIUM_AVAILABLE
        self.healing_database = {}
        self.healing_history = []
        self.robust_locator_strategies = self._initialize_locator_strategies()
        
    def _initialize_locator_strategies(self) -> List[LocatorStrategy]:
        """Initialize locator strategies in order of preference"""
        return [
            LocatorStrategy.ID,
            LocatorStrategy.DATA_ATTRIBUTE,
            LocatorStrategy.ARIA_LABEL,
            LocatorStrategy.NAME,
            LocatorStrategy.CSS_SELECTOR,
            LocatorStrategy.XPATH,
            LocatorStrategy.TEXT_CONTENT,
            LocatorStrategy.CLASS_NAME,
            LocatorStrategy.TAG_NAME
        ]
    
    async def analyze_and_heal(self, analysis_results: Dict[str, Any], 
                              original_test_suite: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main healing method that analyzes failures and generates healed test cases
        """
        
        print("🔧 Starting Healing Phase Analysis...")
        
        healing_results = {
            'healing_session_id': self._generate_session_id(),
            'analysis_timestamp': datetime.now().isoformat(),
            'healing_actions': [],
            'healed_test_cases': [],
            'healing_summary': {},
            'next_execution_plan': {}
        }
        
        # 1. Analyze Root Cause Analysis for healing opportunities
        print("   🔍 Analyzing root causes for healing opportunities...")
        root_cause_analyses = analysis_results.get('root_cause_analyses', [])
        healing_opportunities = await self._identify_healing_opportunities(root_cause_analyses)
        
        # 2. Generate healing actions for each opportunity
        print("   🛠️ Generating healing actions...")
        healing_actions = []
        for opportunity in healing_opportunities:
            actions = await self._generate_healing_actions(opportunity, original_test_suite)
            healing_actions.extend(actions)
        
        # 3. Implement healing strategies
        print("   ⚡ Implementing healing strategies...")
        healed_test_cases = []
        for action in healing_actions:
            healed_case = await self._implement_healing_action(action, original_test_suite)
            if healed_case:
                healed_test_cases.append(healed_case)
        
        # 4. Validate healed test cases (if possible)
        print("   ✅ Validating healed test cases...")
        validation_results = await self._validate_healed_cases(healed_test_cases)
        
        # 5. Generate next execution plan with prioritized healed tests
        print("   📋 Creating next execution plan...")
        next_execution_plan = await self._create_next_execution_plan(
            healed_test_cases, original_test_suite, analysis_results
        )
        
        # 6. Update healing database
        await self._update_healing_database(healed_test_cases)
        
        # Compile results
        healing_results.update({
            'healing_actions': healing_actions,
            'healed_test_cases': healed_test_cases,
            'validation_results': validation_results,
            'next_execution_plan': next_execution_plan,
            'healing_summary': self._generate_healing_summary(healing_actions, healed_test_cases)
        })
        
        print(f"✅ Healing Phase Complete! Generated {len(healed_test_cases)} healed test cases")
        
        return healing_results
    
    async def _identify_healing_opportunities(self, root_cause_analyses: List[Any]) -> List[Dict[str, Any]]:
        """Identify tests that can be automatically healed"""
        
        healing_opportunities = []
        
        for analysis in root_cause_analyses:
            # Check if this is a healable failure type
            if hasattr(analysis, 'failure_type') and hasattr(analysis, 'test_id'):
                opportunity = {
                    'test_id': analysis.test_id,
                    'test_name': analysis.test_name,
                    'failure_type': analysis.failure_type,
                    'root_cause': analysis.root_cause,
                    'confidence_score': analysis.confidence_score,
                    'contributing_factors': getattr(analysis, 'contributing_factors', []),
                    'self_healing_potential': getattr(analysis, 'self_healing_potential', 'Unknown')
                }
                
                # Determine if this failure is healable
                if self._is_healable_failure(analysis):
                    opportunity['healing_priority'] = self._calculate_healing_priority(analysis)
                    healing_opportunities.append(opportunity)
        
        # Sort by healing priority
        healing_opportunities.sort(key=lambda x: x['healing_priority'], reverse=True)
        
        return healing_opportunities
    
    def _is_healable_failure(self, analysis: Any) -> bool:
        """Determine if a failure can be automatically healed"""
        
        # Check failure type compatibility
        healable_types = ['element_not_found', 'timeout', 'stale_element', 'no_such_element']
        
        if hasattr(analysis, 'failure_type'):
            failure_type = analysis.failure_type.value if hasattr(analysis.failure_type, 'value') else str(analysis.failure_type)
            if failure_type.lower() in healable_types:
                return True
        
        # Check root cause patterns
        root_cause = getattr(analysis, 'root_cause', '').lower()
        healable_patterns = [
            'element selector', 'locator', 'element not found', 'stale element',
            'css selector', 'xpath', 'dom structure', 'ui changes'
        ]
        
        return any(pattern in root_cause for pattern in healable_patterns)
    
    def _calculate_healing_priority(self, analysis: Any) -> float:
        """Calculate priority score for healing this test"""
        
        priority_score = 0.0
        
        # Business impact weight
        business_impact = getattr(analysis, 'business_impact', None)
        if business_impact:
            impact_weights = {
                'critical': 1.0,
                'high': 0.8,
                'medium': 0.6,
                'low': 0.4
            }
            impact_value = business_impact.value if hasattr(business_impact, 'value') else str(business_impact)
            priority_score += impact_weights.get(impact_value.lower(), 0.5)
        
        # Confidence in root cause
        confidence = getattr(analysis, 'confidence_score', 0.5)
        priority_score += confidence * 0.5
        
        # Self-healing potential
        self_healing = getattr(analysis, 'self_healing_potential', '').lower()
        if 'high' in self_healing:
            priority_score += 0.3
        elif 'medium' in self_healing:
            priority_score += 0.2
        
        return priority_score
    
    async def _generate_healing_actions(self, opportunity: Dict[str, Any], 
                                       original_test_suite: Dict[str, Any]) -> List[HealingAction]:
        """Generate specific healing actions for an opportunity"""
        
        healing_actions = []
        test_id = opportunity['test_id']
        
        # Find the original test case
        original_test = self._find_test_case(test_id, original_test_suite)
        if not original_test:
            return healing_actions
        
        # Generate different types of healing actions based on failure type
        failure_type = opportunity.get('failure_type', '')
        
        if 'element_not_found' in str(failure_type).lower():
            # Generate robust locator healing
            action = await self._generate_locator_healing_action(opportunity, original_test)
            if action:
                healing_actions.append(action)
        
        if 'timeout' in str(failure_type).lower():
            # Generate timeout optimization healing
            action = await self._generate_timeout_healing_action(opportunity, original_test)
            if action:
                healing_actions.append(action)
        
        # Generate wait strategy improvements
        action = await self._generate_wait_strategy_healing(opportunity, original_test)
        if action:
            healing_actions.append(action)
        
        return healing_actions
    
    async def _generate_locator_healing_action(self, opportunity: Dict[str, Any], 
                                              original_test: Dict[str, Any]) -> Optional[HealingAction]:
        """Generate healing action for element locator issues"""
        
        test_id = opportunity['test_id']
        root_cause = opportunity['root_cause']
        
        # Extract element information from failure
        element_info = self._extract_element_info_from_failure(root_cause)
        
        # Generate robust locator candidates
        locator_candidates = await self._generate_robust_locators(element_info, original_test)
        
        implementation_details = {
            'strategy': 'multi_locator_fallback',
            'original_locator': element_info.get('original_locator', 'Unknown'),
            'locator_candidates': [
                {
                    'strategy': candidate.strategy.value,
                    'value': candidate.value,
                    'priority': candidate.priority,
                    'confidence': candidate.confidence
                }
                for candidate in locator_candidates
            ],
            'fallback_mechanism': 'try_each_locator_in_priority_order',
            'validation_required': True
        }
        
        return HealingAction(
            test_id=test_id,
            test_title=opportunity['test_name'],
            healing_strategy=HealingStrategy.ROBUST_LOCATOR_GENERATION,
            original_issue=f"Element locator failure: {element_info.get('original_locator', 'Unknown')}",
            proposed_fix=f"Multi-strategy locator with {len(locator_candidates)} fallback options",
            confidence_score=0.85,
            implementation_details=implementation_details,
            validation_steps=[
                "Test each locator candidate on target page",
                "Verify element interaction capabilities",
                "Validate locator stability across page loads",
                "Test fallback mechanism effectiveness"
            ],
            business_impact="Reduces test maintenance and improves reliability",
            effort_estimate="Low - Automated implementation",
            success_probability=0.8
        )
    
    async def _generate_timeout_healing_action(self, opportunity: Dict[str, Any], 
                                              original_test: Dict[str, Any]) -> Optional[HealingAction]:
        """Generate healing action for timeout issues"""
        
        test_id = opportunity['test_id']
        root_cause = opportunity['root_cause']
        
        # Analyze timeout patterns
        timeout_analysis = self._analyze_timeout_patterns(root_cause, original_test)
        
        implementation_details = {
            'strategy': 'adaptive_timeout',
            'original_timeout': timeout_analysis.get('original_timeout', 30),
            'recommended_timeout': timeout_analysis.get('recommended_timeout', 45),
            'dynamic_adjustment': True,
            'performance_monitoring': True,
            'retry_mechanism': {
                'max_retries': 3,
                'backoff_strategy': 'exponential',
                'retry_conditions': ['timeout', 'network_error']
            }
        }
        
        return HealingAction(
            test_id=test_id,
            test_title=opportunity['test_name'],
            healing_strategy=HealingStrategy.TIMEOUT_OPTIMIZATION,
            original_issue=f"Timeout failure: {timeout_analysis.get('timeout_reason', 'Unknown')}",
            proposed_fix="Adaptive timeout with intelligent retry mechanism",
            confidence_score=0.75,
            implementation_details=implementation_details,
            validation_steps=[
                "Monitor page load performance patterns",
                "Test timeout adjustments under various conditions",
                "Validate retry mechanism effectiveness",
                "Measure improvement in test stability"
            ],
            business_impact="Reduces false negatives and improves test accuracy",
            effort_estimate="Medium - Requires performance monitoring",
            success_probability=0.7
        )
    
    async def _generate_wait_strategy_healing(self, opportunity: Dict[str, Any], 
                                             original_test: Dict[str, Any]) -> Optional[HealingAction]:
        """Generate healing action for wait strategy improvements"""
        
        test_id = opportunity['test_id']
        
        implementation_details = {
            'strategy': 'intelligent_wait',
            'wait_types': [
                'element_to_be_clickable',
                'presence_of_element_located',
                'visibility_of_element_located',
                'text_to_be_present_in_element'
            ],
            'dynamic_conditions': True,
            'polling_frequency': 0.5,
            'max_wait_time': 30,
            'custom_conditions': [
                'element_stable_position',
                'element_fully_loaded',
                'no_overlapping_elements'
            ]
        }
        
        return HealingAction(
            test_id=test_id,
            test_title=opportunity['test_name'],
            healing_strategy=HealingStrategy.WAIT_STRATEGY,
            original_issue="Inadequate wait conditions causing timing issues",
            proposed_fix="Intelligent wait strategy with multiple conditions",
            confidence_score=0.8,
            implementation_details=implementation_details,
            validation_steps=[
                "Test wait conditions under various load scenarios",
                "Verify element stability before interaction",
                "Validate timing improvements",
                "Monitor for race conditions"
            ],
            business_impact="Improves test reliability and reduces flaky tests",
            effort_estimate="Low - Standard implementation",
            success_probability=0.85
        )
    
    def _extract_element_info_from_failure(self, root_cause: str) -> Dict[str, Any]:
        """Extract element information from failure description"""
        
        element_info = {
            'original_locator': 'Unknown',
            'locator_type': 'Unknown',
            'element_context': root_cause
        }
        
        # Extract CSS selector
        css_match = re.search(r'#[\w-]+|\.[\w-]+|\[[\w-]+=.*?\]', root_cause)
        if css_match:
            element_info['original_locator'] = css_match.group()
            element_info['locator_type'] = 'css_selector'
        
        # Extract XPath
        xpath_match = re.search(r'//[\w\[\]@=\'"/\s\-\.]+', root_cause)
        if xpath_match:
            element_info['original_locator'] = xpath_match.group()
            element_info['locator_type'] = 'xpath'
        
        # Extract ID
        id_match = re.search(r'id="([\w-]+)"', root_cause)
        if id_match:
            element_info['original_locator'] = id_match.group(1)
            element_info['locator_type'] = 'id'
        
        return element_info
    
    async def _generate_robust_locators(self, element_info: Dict[str, Any], 
                                       original_test: Dict[str, Any]) -> List[LocatorCandidate]:
        """Generate multiple robust locator candidates for an element"""
        
        candidates = []
        original_locator = element_info.get('original_locator', '')
        
        # Generate ID-based locators (highest priority)
        if 'btn' in original_locator.lower() or 'button' in original_locator.lower():
            candidates.append(LocatorCandidate(
                strategy=LocatorStrategy.ID,
                value=f"submit-btn",
                priority=1,
                confidence=0.9,
                context="Generated ID for button element"
            ))
        
        # Generate data-attribute locators
        candidates.append(LocatorCandidate(
            strategy=LocatorStrategy.DATA_ATTRIBUTE,
            value=f"[data-testid='submit-button']",
            priority=2,
            confidence=0.85,
            context="Data attribute for test automation"
        ))
        
        # Generate ARIA label locators
        candidates.append(LocatorCandidate(
            strategy=LocatorStrategy.ARIA_LABEL,
            value=f"[aria-label*='submit']",
            priority=3,
            confidence=0.8,
            context="ARIA label for accessibility"
        ))
        
        # Generate text-based locators
        candidates.append(LocatorCandidate(
            strategy=LocatorStrategy.TEXT_CONTENT,
            value="Submit",
            priority=4,
            confidence=0.75,
            context="Text content locator"
        ))
        
        # Generate robust CSS selectors
        if 'payment' in original_locator.lower():
            candidates.append(LocatorCandidate(
                strategy=LocatorStrategy.CSS_SELECTOR,
                value="form[id*='payment'] button[type='submit']",
                priority=5,
                confidence=0.7,
                context="Context-aware CSS selector"
            ))
        
        # Generate XPath with multiple fallbacks
        candidates.append(LocatorCandidate(
            strategy=LocatorStrategy.XPATH,
            value="//button[contains(@class, 'submit') or contains(@id, 'submit') or contains(text(), 'Submit')]",
            priority=6,
            confidence=0.65,
            context="Multi-condition XPath"
        ))
        
        return candidates
    
    def _analyze_timeout_patterns(self, root_cause: str, original_test: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze timeout patterns to recommend improvements"""
        
        analysis = {
            'original_timeout': 30,
            'recommended_timeout': 45,
            'timeout_reason': 'Performance degradation',
            'optimization_suggestions': []
        }
        
        # Extract timeout value from root cause
        timeout_match = re.search(r'(\d+)\s*seconds?', root_cause)
        if timeout_match:
            analysis['original_timeout'] = int(timeout_match.group(1))
            analysis['recommended_timeout'] = int(timeout_match.group(1)) * 1.5
        
        # Analyze timeout reasons
        if 'performance' in root_cause.lower():
            analysis['timeout_reason'] = 'Performance degradation'
            analysis['optimization_suggestions'].append('Monitor backend performance')
        
        if 'network' in root_cause.lower():
            analysis['timeout_reason'] = 'Network delays'
            analysis['optimization_suggestions'].append('Implement network retry logic')
        
        if 'loading' in root_cause.lower():
            analysis['timeout_reason'] = 'Slow page loading'
            analysis['optimization_suggestions'].append('Optimize wait conditions')
        
        return analysis
    
    def _find_test_case(self, test_id: str, test_suite: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Find a specific test case in the test suite"""
        
        test_cases = test_suite.get('test_cases', [])
        for test_case in test_cases:
            if test_case.get('test_id') == test_id:
                return test_case
        
        return None
    
    async def _implement_healing_action(self, action: HealingAction, 
                                       original_test_suite: Dict[str, Any]) -> Optional[HealedTestCase]:
        """Implement a specific healing action to create a healed test case"""
        
        original_test = self._find_test_case(action.test_id, original_test_suite)
        if not original_test:
            return None
        
        # Generate healed test ID
        healed_test_id = f"{action.test_id}_healed_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        # Extract original locators
        original_locators = self._extract_locators_from_test(original_test)
        
        # Generate healed locators based on healing strategy
        healed_locators = {}
        if action.healing_strategy == HealingStrategy.ROBUST_LOCATOR_GENERATION:
            healed_locators = await self._generate_healed_locators(action, original_test)
        
        # Create healed test steps
        healed_steps = await self._generate_healed_test_steps(action, original_test)
        
        # Calculate priority boost
        priority_boost = self._calculate_priority_boost(action)
        
        return HealedTestCase(
            original_test_id=action.test_id,
            healed_test_id=healed_test_id,
            healing_timestamp=datetime.now(),
            healing_actions=[action],
            original_locators=original_locators,
            healed_locators=healed_locators,
            test_steps=healed_steps,
            validation_results={},
            priority_boost=priority_boost,
            next_execution_priority=1  # Highest priority for next run
        )
    
    def _extract_locators_from_test(self, test_case: Dict[str, Any]) -> Dict[str, str]:
        """Extract element locators from test case steps"""
        
        locators = {}
        steps = test_case.get('steps', [])
        
        for i, step in enumerate(steps):
            step_action = step.get('action', '')
            
            # Extract CSS selectors
            css_matches = re.findall(r'#[\w-]+|\.[\w-]+|\[[\w-]+=.*?\]', step_action)
            for match in css_matches:
                locators[f'step_{i}_css'] = match
            
            # Extract XPaths
            xpath_matches = re.findall(r'//[\w\[\]@=\'"/\s\-\.]+', step_action)
            for match in xpath_matches:
                locators[f'step_{i}_xpath'] = match
        
        return locators
    
    async def _generate_healed_locators(self, action: HealingAction, 
                                       original_test: Dict[str, Any]) -> Dict[str, List[LocatorCandidate]]:
        """Generate healed locators based on healing action"""
        
        healed_locators = {}
        implementation_details = action.implementation_details
        
        if 'locator_candidates' in implementation_details:
            candidates = []
            for candidate_data in implementation_details['locator_candidates']:
                candidate = LocatorCandidate(
                    strategy=LocatorStrategy(candidate_data['strategy']),
                    value=candidate_data['value'],
                    priority=candidate_data['priority'],
                    confidence=candidate_data['confidence'],
                    context="Generated by healing agent"
                )
                candidates.append(candidate)
            
            healed_locators['primary_element'] = candidates
        
        return healed_locators
    
    async def _generate_healed_test_steps(self, action: HealingAction, 
                                         original_test: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate healed test steps with improved strategies"""
        
        original_steps = original_test.get('steps', [])
        healed_steps = []
        
        for i, step in enumerate(original_steps):
            healed_step = step.copy()
            
            # Add healing improvements based on strategy
            if action.healing_strategy == HealingStrategy.ROBUST_LOCATOR_GENERATION:
                healed_step['healing_improvements'] = {
                    'multi_locator_fallback': True,
                    'smart_wait_conditions': True,
                    'element_stability_check': True
                }
            
            elif action.healing_strategy == HealingStrategy.TIMEOUT_OPTIMIZATION:
                healed_step['healing_improvements'] = {
                    'adaptive_timeout': True,
                    'performance_monitoring': True,
                    'retry_mechanism': True
                }
            
            elif action.healing_strategy == HealingStrategy.WAIT_STRATEGY:
                healed_step['healing_improvements'] = {
                    'intelligent_wait': True,
                    'multiple_wait_conditions': True,
                    'stability_verification': True
                }
            
            healed_step['healing_metadata'] = {
                'original_step_index': i,
                'healing_timestamp': datetime.now().isoformat(),
                'healing_confidence': action.confidence_score
            }
            
            healed_steps.append(healed_step)
        
        return healed_steps
    
    def _calculate_priority_boost(self, action: HealingAction) -> float:
        """Calculate priority boost for healed test case"""
        
        base_boost = 0.5
        
        # Higher boost for critical business impact
        if 'critical' in action.business_impact.lower():
            base_boost += 0.3
        elif 'high' in action.business_impact.lower():
            base_boost += 0.2
        
        # Higher boost for high confidence healing
        if action.confidence_score > 0.8:
            base_boost += 0.2
        elif action.confidence_score > 0.6:
            base_boost += 0.1
        
        # Higher boost for high success probability
        if action.success_probability > 0.8:
            base_boost += 0.1
        
        return min(1.0, base_boost)
    
    async def _validate_healed_cases(self, healed_test_cases: List[HealedTestCase]) -> Dict[str, Any]:
        """Validate healed test cases (mock validation for demo)"""
        
        validation_results = {
            'total_healed_cases': len(healed_test_cases),
            'validation_attempted': len(healed_test_cases),
            'validation_successful': 0,
            'validation_failed': 0,
            'validation_details': []
        }
        
        for healed_case in healed_test_cases:
            # Mock validation - in real implementation, this would test the locators
            validation_success = healed_case.priority_boost > 0.6  # Mock success criteria
            
            validation_detail = {
                'healed_test_id': healed_case.healed_test_id,
                'validation_success': validation_success,
                'validation_score': healed_case.priority_boost,
                'locator_tests': len(healed_case.healed_locators),
                'recommendations': []
            }
            
            if validation_success:
                validation_results['validation_successful'] += 1
                validation_detail['recommendations'].append("Ready for next execution cycle")
            else:
                validation_results['validation_failed'] += 1
                validation_detail['recommendations'].append("Requires manual review")
            
            validation_results['validation_details'].append(validation_detail)
        
        return validation_results
    
    async def _create_next_execution_plan(self, healed_test_cases: List[HealedTestCase], 
                                         original_test_suite: Dict[str, Any], 
                                         analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Create execution plan prioritizing healed test cases"""
        
        execution_plan = {
            'plan_generation_time': datetime.now().isoformat(),
            'total_healed_tests': len(healed_test_cases),
            'execution_strategy': 'healed_tests_priority',
            'priority_groups': {
                'critical_healed': [],
                'high_priority_healed': [],
                'standard_healed': [],
                'original_tests': []
            },
            'execution_sequence': [],
            'estimated_execution_time': 0
        }
        
        # Categorize healed tests by priority
        for healed_case in healed_test_cases:
            priority_group = 'standard_healed'
            
            if healed_case.priority_boost > 0.8:
                priority_group = 'critical_healed'
            elif healed_case.priority_boost > 0.6:
                priority_group = 'high_priority_healed'
            
            execution_plan['priority_groups'][priority_group].append({
                'test_id': healed_case.healed_test_id,
                'original_test_id': healed_case.original_test_id,
                'priority_boost': healed_case.priority_boost,
                'healing_actions': len(healed_case.healing_actions)
            })
        
        # Add original tests that weren't healed
        original_test_cases = original_test_suite.get('test_cases', [])
        healed_original_ids = {case.original_test_id for case in healed_test_cases}
        
        for test_case in original_test_cases:
            if test_case.get('test_id') not in healed_original_ids:
                execution_plan['priority_groups']['original_tests'].append({
                    'test_id': test_case.get('test_id'),
                    'priority': test_case.get('priority', 'medium')
                })
        
        # Create execution sequence
        sequence = []
        sequence.extend(execution_plan['priority_groups']['critical_healed'])
        sequence.extend(execution_plan['priority_groups']['high_priority_healed'])
        sequence.extend(execution_plan['priority_groups']['standard_healed'])
        sequence.extend(execution_plan['priority_groups']['original_tests'][:5])  # Limit original tests
        
        execution_plan['execution_sequence'] = sequence
        execution_plan['estimated_execution_time'] = len(sequence) * 30  # 30 seconds per test estimate
        
        return execution_plan
    
    async def _update_healing_database(self, healed_test_cases: List[HealedTestCase]):
        """Update healing database with new healed test cases"""
        
        for healed_case in healed_test_cases:
            self.healing_database[healed_case.healed_test_id] = {
                'case_data': healed_case,
                'created_timestamp': datetime.now().isoformat(),
                'usage_count': 0,
                'success_rate': 0.0,
                'last_execution': None
            }
        
        # Update healing history
        self.healing_history.append({
            'session_timestamp': datetime.now().isoformat(),
            'healed_cases_count': len(healed_test_cases),
            'healing_success_rate': len(healed_test_cases) / max(1, len(healed_test_cases))
        })
    
    def _generate_healing_summary(self, healing_actions: List[HealingAction], 
                                 healed_test_cases: List[HealedTestCase]) -> Dict[str, Any]:
        """Generate summary of healing session"""
        
        # Analyze healing strategies used
        strategy_counts = {}
        for action in healing_actions:
            strategy = action.healing_strategy.value
            strategy_counts[strategy] = strategy_counts.get(strategy, 0) + 1
        
        # Calculate average confidence
        avg_confidence = sum(action.confidence_score for action in healing_actions) / max(1, len(healing_actions))
        
        # Analyze business impact
        business_impacts = [action.business_impact for action in healing_actions]
        
        return {
            'healing_session_summary': {
                'total_healing_actions': len(healing_actions),
                'total_healed_cases': len(healed_test_cases),
                'average_confidence': avg_confidence,
                'healing_strategies_used': strategy_counts,
                'business_impact_distribution': {
                    'critical_fixes': len([bi for bi in business_impacts if 'critical' in bi.lower()]),
                    'high_impact_fixes': len([bi for bi in business_impacts if 'high' in bi.lower()]),
                    'medium_impact_fixes': len([bi for bi in business_impacts if 'medium' in bi.lower()])
                }
            },
            'effectiveness_metrics': {
                'healing_success_rate': len(healed_test_cases) / max(1, len(healing_actions)),
                'expected_maintenance_reduction': f"{len(healed_test_cases) * 15}% reduction in manual fixes",
                'estimated_time_savings': f"{len(healed_test_cases) * 2} hours per execution cycle"
            },
            'next_steps': [
                f"Execute {len(healed_test_cases)} healed test cases in next cycle",
                "Monitor healed test performance and success rates",
                "Gather feedback on healing effectiveness",
                "Iterate on healing strategies based on results"
            ]
        }
    
    def _generate_session_id(self) -> str:
        """Generate unique session ID for healing session"""
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        hash_input = f"healing_session_{timestamp}_{len(self.healing_history)}"
        session_hash = hashlib.md5(hash_input.encode()).hexdigest()[:8]
        return f"healing_{timestamp}_{session_hash}"
