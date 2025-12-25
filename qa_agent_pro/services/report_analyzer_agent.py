"""
Report Analyzer Agent
AI-powered analysis agent for comprehensive test result analysis
Performs root cause analysis, generates business reports, and identifies self-healing opportunities
"""

import asyncio
import logging
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime, timedelta
import json
import re
from dataclasses import dataclass, asdict
from enum import Enum
import statistics
from collections import Counter, defaultdict

# AI/ML imports for root cause analysis
try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False

try:
    from anthropic import Anthropic
    ANTHROPIC_AVAILABLE = True
except ImportError:
    ANTHROPIC_AVAILABLE = False

class AnalysisType(Enum):
    """Types of analysis performed"""
    ROOT_CAUSE = "root_cause"
    PERFORMANCE = "performance"
    BUSINESS_IMPACT = "business_impact"
    SELF_HEALING = "self_healing"
    TREND = "trend"
    PATTERN = "pattern"

class SeverityLevel(Enum):
    """Severity levels for issues"""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"

class BusinessImpact(Enum):
    """Business impact levels"""
    BLOCKING = "blocking"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    MINIMAL = "minimal"

@dataclass
class RootCauseAnalysis:
    """Root cause analysis result"""
    failure_id: str
    test_name: str
    failure_type: str
    root_cause: str
    contributing_factors: List[str]
    confidence_score: float
    recommended_actions: List[str]
    self_healing_potential: str
    business_impact: BusinessImpact
    technical_details: Dict[str, Any]
    similar_failures: List[str]

@dataclass
class BusinessSummary:
    """Business-focused summary"""
    execution_date: str
    total_tests: int
    pass_rate: float
    critical_failures: int
    business_risks: List[Dict[str, Any]]
    affected_features: List[str]
    user_impact_assessment: Dict[str, Any]
    recommendations: List[str]
    next_actions: List[str]
    quality_score: float

@dataclass
class TechnicalReport:
    """Detailed technical QA report"""
    execution_summary: Dict[str, Any]
    test_results_breakdown: Dict[str, Any]
    failure_analysis: Dict[str, Any]
    performance_analysis: Dict[str, Any]
    environment_analysis: Dict[str, Any]
    defect_analysis: Dict[str, Any]
    coverage_analysis: Dict[str, Any]
    recommendations: List[str]

class ReportAnalyzerAgent:
    """
    Advanced report analyzer with AI-powered root cause analysis
    Generates business-focused summaries and detailed technical reports
    """
    
    def __init__(self, ai_config: Dict[str, Any] = None):
        """Initialize the Report Analyzer Agent"""
        self.ai_config = ai_config or {}
        self.analysis_history = []
        self.pattern_database = defaultdict(list)
        self.business_rules = self._load_business_rules()
        self.technical_patterns = self._load_technical_patterns()
        
        # Initialize AI clients if available
        self.openai_client = None
        self.anthropic_client = None
        
        if OPENAI_AVAILABLE and self.ai_config.get('openai_api_key'):
            openai.api_key = self.ai_config['openai_api_key']
            self.openai_client = openai
            
        if ANTHROPIC_AVAILABLE and self.ai_config.get('anthropic_api_key'):
            self.anthropic_client = Anthropic(api_key=self.ai_config['anthropic_api_key'])
    
    async def analyze_execution_results(self, execution_results: Dict[str, Any], 
                                      analysis_config: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Perform comprehensive analysis of test execution results
        
        Args:
            execution_results: Complete execution results from TestExecutorAgent
            analysis_config: Configuration for analysis depth and focus
            
        Returns:
            Complete analysis with business summary and technical report
        """
        config = analysis_config or self._get_default_analysis_config()
        
        analysis_result = {
            'analysis_timestamp': datetime.now().isoformat(),
            'session_id': execution_results.get('session_id'),
            'analysis_config': config,
            'root_cause_analyses': [],
            'business_summary': {},
            'technical_report': {},
            'self_healing_recommendations': [],
            'trend_analysis': {},
            'quality_metrics': {},
            'actionable_insights': []
        }
        
        try:
            logging.info("Starting comprehensive result analysis...")
            
            # Phase 1: Root Cause Analysis for Failures
            if config.get('perform_root_cause_analysis', True):
                analysis_result['root_cause_analyses'] = await self._perform_root_cause_analysis(
                    execution_results
                )
            
            # Phase 2: Business Impact Analysis
            if config.get('generate_business_summary', True):
                analysis_result['business_summary'] = await self._generate_business_summary(
                    execution_results, analysis_result['root_cause_analyses']
                )
            
            # Phase 3: Technical Report Generation
            if config.get('generate_technical_report', True):
                analysis_result['technical_report'] = await self._generate_technical_report(
                    execution_results, analysis_result['root_cause_analyses']
                )
            
            # Phase 4: Self-Healing Analysis
            if config.get('identify_self_healing', True):
                analysis_result['self_healing_recommendations'] = await self._identify_self_healing_opportunities(
                    execution_results, analysis_result['root_cause_analyses']
                )
            
            # Phase 5: Trend and Pattern Analysis
            if config.get('perform_trend_analysis', True):
                analysis_result['trend_analysis'] = await self._perform_trend_analysis(
                    execution_results
                )
            
            # Phase 6: Quality Metrics Calculation
            analysis_result['quality_metrics'] = self._calculate_quality_metrics(
                execution_results
            )
            
            # Phase 7: Generate Actionable Insights
            analysis_result['actionable_insights'] = self._generate_actionable_insights(
                analysis_result
            )
            
            # Store analysis for future pattern recognition
            self._store_analysis_for_learning(analysis_result)
            
            logging.info("Comprehensive analysis completed successfully")
            
        except Exception as e:
            logging.error(f"Analysis failed: {str(e)}")
            analysis_result['error'] = str(e)
        
        return analysis_result
    
    async def _perform_root_cause_analysis(self, execution_results: Dict[str, Any]) -> List[RootCauseAnalysis]:
        """Perform AI-powered root cause analysis on failed tests"""
        root_cause_analyses = []
        
        failed_tests = [
            result for result in execution_results.get('test_results', [])
            if hasattr(result, 'status') and result.status.value == 'failed'
        ]
        
        for failed_test in failed_tests:
            try:
                analysis = await self._analyze_single_failure(failed_test, execution_results)
                root_cause_analyses.append(analysis)
            except Exception as e:
                logging.warning(f"Failed to analyze test {getattr(failed_test, 'test_id', 'unknown')}: {str(e)}")
        
        return root_cause_analyses
    
    async def _analyze_single_failure(self, failed_test, execution_results: Dict[str, Any]) -> RootCauseAnalysis:
        """Perform detailed root cause analysis on a single failed test"""
        
        # Collect failure data
        failure_data = {
            'test_id': getattr(failed_test, 'test_id', 'unknown'),
            'test_title': getattr(failed_test, 'test_title', 'Unknown'),
            'error_message': getattr(failed_test, 'error_message', ''),
            'stack_trace': getattr(failed_test, 'stack_trace', ''),
            'failure_type': getattr(failed_test, 'failure_type', None),
            'screenshots': getattr(failed_test, 'screenshots', []),
            'logs': getattr(failed_test, 'logs', []),
            'performance_metrics': getattr(failed_test, 'performance_metrics', {}),
            'network_requests': getattr(failed_test, 'network_requests', []),
            'console_errors': getattr(failed_test, 'console_errors', []),
            'test_data_used': getattr(failed_test, 'test_data_used', {}),
            'steps_executed': getattr(failed_test, 'steps_executed', []),
            'browser_info': getattr(failed_test, 'browser_info', {}),
            'environment': getattr(failed_test, 'environment', {})
        }
        
        # Perform rule-based analysis
        rule_based_analysis = self._perform_rule_based_analysis(failure_data)
        
        # Perform AI-powered analysis if available
        ai_analysis = await self._perform_ai_analysis(failure_data, execution_results)
        
        # Combine analyses
        combined_analysis = self._combine_analyses(rule_based_analysis, ai_analysis, failure_data)
        
        # Identify similar failures
        similar_failures = self._find_similar_failures(failure_data)
        
        # Calculate confidence score
        confidence_score = self._calculate_confidence_score(combined_analysis, failure_data)
        
        # Assess business impact
        business_impact = self._assess_business_impact(failure_data, combined_analysis)
        
        return RootCauseAnalysis(
            failure_id=failure_data['test_id'],
            test_name=failure_data['test_title'],
            failure_type=str(failure_data['failure_type']) if failure_data['failure_type'] else 'unknown',
            root_cause=combined_analysis['root_cause'],
            contributing_factors=combined_analysis['contributing_factors'],
            confidence_score=confidence_score,
            recommended_actions=combined_analysis['recommended_actions'],
            self_healing_potential=combined_analysis['self_healing_potential'],
            business_impact=business_impact,
            technical_details=combined_analysis['technical_details'],
            similar_failures=similar_failures
        )
    
    def _perform_rule_based_analysis(self, failure_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform rule-based root cause analysis"""
        analysis = {
            'root_cause': 'Unknown',
            'contributing_factors': [],
            'recommended_actions': [],
            'self_healing_potential': 'low',
            'technical_details': {},
            'confidence': 0.5
        }
        
        error_message = failure_data.get('error_message', '').lower()
        stack_trace = failure_data.get('stack_trace', '').lower()
        console_errors = failure_data.get('console_errors', [])
        performance_metrics = failure_data.get('performance_metrics', {})
        
        # Element not found analysis
        if 'element not found' in error_message or 'no such element' in error_message:
            analysis.update({
                'root_cause': 'Element locator failure - target element not found on page',
                'contributing_factors': [
                    'Dynamic page loading',
                    'Changed element attributes',
                    'Timing issues',
                    'Page structure changes'
                ],
                'recommended_actions': [
                    'Update element locators',
                    'Add explicit waits',
                    'Use more robust locator strategies',
                    'Implement element retry logic'
                ],
                'self_healing_potential': 'high',
                'confidence': 0.9
            })
        
        # Timeout analysis
        elif 'timeout' in error_message:
            load_time = performance_metrics.get('execution_time', 0)
            if load_time > 10:
                analysis.update({
                    'root_cause': 'Performance timeout - operation exceeded time limits',
                    'contributing_factors': [
                        'Slow page loading',
                        'Network latency',
                        'Server performance issues',
                        'Large resource downloads'
                    ],
                    'recommended_actions': [
                        'Increase timeout values',
                        'Optimize page performance',
                        'Implement progressive loading',
                        'Add performance monitoring'
                    ],
                    'self_healing_potential': 'medium',
                    'confidence': 0.8
                })
            else:
                analysis.update({
                    'root_cause': 'Synchronization timeout - element state change timeout',
                    'contributing_factors': [
                        'AJAX loading delays',
                        'Animation timing',
                        'JavaScript execution delays'
                    ],
                    'recommended_actions': [
                        'Add dynamic waits',
                        'Monitor AJAX completion',
                        'Adjust wait conditions'
                    ],
                    'self_healing_potential': 'high',
                    'confidence': 0.85
                })
        
        # Network error analysis
        elif 'network' in error_message or 'connection' in error_message:
            analysis.update({
                'root_cause': 'Network connectivity issue',
                'contributing_factors': [
                    'Internet connectivity problems',
                    'Server downtime',
                    'DNS resolution issues',
                    'Firewall blocking'
                ],
                'recommended_actions': [
                    'Implement retry logic',
                    'Add network health checks',
                    'Use backup endpoints',
                    'Monitor network stability'
                ],
                'self_healing_potential': 'medium',
                'confidence': 0.75
            })
        
        # JavaScript error analysis
        elif console_errors or 'javascript' in error_message:
            analysis.update({
                'root_cause': 'JavaScript execution error affecting test functionality',
                'contributing_factors': [
                    'Client-side script errors',
                    'Browser compatibility issues',
                    'Missing JavaScript dependencies',
                    'Asynchronous loading issues'
                ],
                'recommended_actions': [
                    'Fix JavaScript errors',
                    'Update browser drivers',
                    'Add script loading verification',
                    'Implement error handling'
                ],
                'self_healing_potential': 'low',
                'confidence': 0.7
            })
        
        # Assertion failure analysis
        elif 'assertion' in error_message or 'expected' in error_message:
            analysis.update({
                'root_cause': 'Test assertion failure - actual result differs from expected',
                'contributing_factors': [
                    'Data inconsistency',
                    'Business logic changes',
                    'UI content changes',
                    'Test data issues'
                ],
                'recommended_actions': [
                    'Update test expectations',
                    'Verify test data validity',
                    'Review business logic changes',
                    'Add data validation'
                ],
                'self_healing_potential': 'medium',
                'confidence': 0.8
            })
        
        # Add technical details
        analysis['technical_details'] = {
            'error_pattern': self._extract_error_pattern(error_message),
            'failure_location': self._extract_failure_location(stack_trace),
            'performance_impact': self._assess_performance_impact(performance_metrics),
            'environment_factors': self._analyze_environment_factors(failure_data)
        }
        
        return analysis
    
    async def _perform_ai_analysis(self, failure_data: Dict[str, Any], 
                                 execution_results: Dict[str, Any]) -> Dict[str, Any]:
        """Perform AI-powered analysis using language models"""
        
        if not (self.openai_client or self.anthropic_client):
            return {
                'root_cause': 'AI analysis not available',
                'contributing_factors': [],
                'recommended_actions': [],
                'confidence': 0.0
            }
        
        # Prepare context for AI analysis
        context = self._prepare_ai_context(failure_data, execution_results)
        
        try:
            if self.openai_client:
                return await self._analyze_with_openai(context, failure_data)
            elif self.anthropic_client:
                return await self._analyze_with_anthropic(context, failure_data)
        except Exception as e:
            logging.warning(f"AI analysis failed: {str(e)}")
            return {
                'root_cause': 'AI analysis failed',
                'contributing_factors': [],
                'recommended_actions': [],
                'confidence': 0.0
            }
    
    async def _analyze_with_openai(self, context: str, failure_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform analysis using OpenAI GPT models"""
        
        prompt = f"""
        As an expert QA engineer and test automation specialist, analyze this test failure and provide detailed root cause analysis:

        Test Failure Context:
        {context}

        Please provide:
        1. Primary root cause (be specific and technical)
        2. Contributing factors (list all possible factors)
        3. Recommended actions (prioritized list of solutions)
        4. Self-healing potential (high/medium/low) with explanation
        5. Business impact assessment
        6. Similar failure patterns you recognize

        Format your response as JSON with the structure:
        {{
            "root_cause": "detailed explanation",
            "contributing_factors": ["factor1", "factor2", ...],
            "recommended_actions": ["action1", "action2", ...],
            "self_healing_potential": "high/medium/low",
            "self_healing_explanation": "explanation",
            "business_impact": "impact description",
            "similar_patterns": ["pattern1", "pattern2", ...],
            "confidence": 0.0-1.0
        }}
        """
        
        try:
            response = await self.openai_client.ChatCompletion.acreate(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "You are an expert QA engineer specializing in test automation and failure analysis."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1500
            )
            
            result = json.loads(response.choices[0].message.content)
            return result
            
        except Exception as e:
            logging.error(f"OpenAI analysis failed: {str(e)}")
            return {'root_cause': 'OpenAI analysis failed', 'confidence': 0.0}
    
    async def _analyze_with_anthropic(self, context: str, failure_data: Dict[str, Any]) -> Dict[str, Any]:
        """Perform analysis using Anthropic Claude"""
        
        prompt = f"""
        Analyze this test failure as an expert QA engineer:

        {context}

        Provide root cause analysis in JSON format:
        {{
            "root_cause": "specific technical explanation",
            "contributing_factors": ["list of factors"],
            "recommended_actions": ["prioritized solutions"],
            "self_healing_potential": "high/medium/low",
            "confidence": 0.0-1.0
        }}
        """
        
        try:
            response = await self.anthropic_client.messages.create(
                model="claude-3-sonnet-20240229",
                max_tokens=1000,
                messages=[{"role": "user", "content": prompt}]
            )
            
            result = json.loads(response.content[0].text)
            return result
            
        except Exception as e:
            logging.error(f"Anthropic analysis failed: {str(e)}")
            return {'root_cause': 'Anthropic analysis failed', 'confidence': 0.0}
    
    async def _generate_business_summary(self, execution_results: Dict[str, Any], 
                                       root_cause_analyses: List[RootCauseAnalysis]) -> BusinessSummary:
        """Generate business-focused summary"""
        
        test_results = execution_results.get('test_results', [])
        total_tests = len(test_results)
        passed_tests = len([r for r in test_results if hasattr(r, 'status') and r.status.value == 'passed'])
        failed_tests = len([r for r in test_results if hasattr(r, 'status') and r.status.value == 'failed'])
        
        pass_rate = (passed_tests / total_tests * 100) if total_tests > 0 else 0
        
        # Identify critical failures
        critical_failures = [
            analysis for analysis in root_cause_analyses
            if analysis.business_impact in [BusinessImpact.BLOCKING, BusinessImpact.HIGH]
        ]
        
        # Assess business risks
        business_risks = self._assess_business_risks(root_cause_analyses, execution_results)
        
        # Identify affected features
        affected_features = list(set([
            feature for analysis in root_cause_analyses
            for feature in getattr(analysis, 'affected_features', [])
        ]))
        
        # User impact assessment
        user_impact = self._assess_user_impact(root_cause_analyses, execution_results)
        
        # Generate recommendations
        business_recommendations = self._generate_business_recommendations(
            root_cause_analyses, execution_results
        )
        
        # Calculate quality score
        quality_score = self._calculate_quality_score(execution_results, root_cause_analyses)
        
        return BusinessSummary(
            execution_date=datetime.now().strftime('%Y-%m-%d'),
            total_tests=total_tests,
            pass_rate=pass_rate,
            critical_failures=len(critical_failures),
            business_risks=business_risks,
            affected_features=affected_features,
            user_impact_assessment=user_impact,
            recommendations=business_recommendations,
            next_actions=self._generate_next_actions(critical_failures),
            quality_score=quality_score
        )
    
    async def _generate_technical_report(self, execution_results: Dict[str, Any], 
                                       root_cause_analyses: List[RootCauseAnalysis]) -> TechnicalReport:
        """Generate detailed technical QA report"""
        
        return TechnicalReport(
            execution_summary=self._create_execution_summary(execution_results),
            test_results_breakdown=self._create_results_breakdown(execution_results),
            failure_analysis=self._create_failure_analysis(root_cause_analyses),
            performance_analysis=self._create_performance_analysis(execution_results),
            environment_analysis=self._create_environment_analysis(execution_results),
            defect_analysis=self._create_defect_analysis(root_cause_analyses),
            coverage_analysis=self._create_coverage_analysis(execution_results),
            recommendations=self._generate_technical_recommendations(root_cause_analyses)
        )
    
    async def _identify_self_healing_opportunities(self, execution_results: Dict[str, Any], 
                                                 root_cause_analyses: List[RootCauseAnalysis]) -> List[Dict[str, Any]]:
        """Identify opportunities for self-healing test automation"""
        
        self_healing_opportunities = []
        
        # Analyze element locator issues
        locator_issues = [
            analysis for analysis in root_cause_analyses
            if 'element' in analysis.root_cause.lower() and analysis.self_healing_potential == 'high'
        ]
        
        for issue in locator_issues:
            opportunity = {
                'type': 'element_locator_healing',
                'test_id': issue.failure_id,
                'description': 'Implement dynamic element locator strategies',
                'implementation': {
                    'strategy': 'multi_locator_fallback',
                    'techniques': [
                        'CSS selector variations',
                        'XPath alternatives',
                        'Text-based locators',
                        'Attribute-based locators'
                    ],
                    'confidence': 0.85
                },
                'business_value': 'Reduce test maintenance overhead by 60-80%',
                'effort_estimate': 'Medium (2-4 hours per test)'
            }
            self_healing_opportunities.append(opportunity)
        
        # Analyze timing issues
        timing_issues = [
            analysis for analysis in root_cause_analyses
            if 'timeout' in analysis.root_cause.lower() or 'timing' in analysis.root_cause.lower()
        ]
        
        for issue in timing_issues:
            opportunity = {
                'type': 'dynamic_wait_healing',
                'test_id': issue.failure_id,
                'description': 'Implement intelligent wait strategies',
                'implementation': {
                    'strategy': 'adaptive_waits',
                    'techniques': [
                        'Performance-based timeout adjustment',
                        'Element state monitoring',
                        'Network activity detection',
                        'Progressive timeout scaling'
                    ],
                    'confidence': 0.75
                },
                'business_value': 'Improve test reliability by 40-60%',
                'effort_estimate': 'Low (1-2 hours per test)'
            }
            self_healing_opportunities.append(opportunity)
        
        # Analyze data dependency issues
        data_issues = [
            analysis for analysis in root_cause_analyses
            if 'data' in analysis.root_cause.lower() or 'assertion' in analysis.root_cause.lower()
        ]
        
        for issue in data_issues:
            opportunity = {
                'type': 'data_validation_healing',
                'test_id': issue.failure_id,
                'description': 'Implement smart data validation and recovery',
                'implementation': {
                    'strategy': 'adaptive_validation',
                    'techniques': [
                        'Fuzzy string matching',
                        'Range-based assertions',
                        'Pattern-based validation',
                        'Auto-updating test data'
                    ],
                    'confidence': 0.65
                },
                'business_value': 'Reduce data-related failures by 50-70%',
                'effort_estimate': 'High (4-8 hours per test)'
            }
            self_healing_opportunities.append(opportunity)
        
        return self_healing_opportunities
    
    # Helper methods for various analysis functions
    def _prepare_ai_context(self, failure_data: Dict[str, Any], execution_results: Dict[str, Any]) -> str:
        """Prepare context string for AI analysis"""
        context = f"""
        Test ID: {failure_data['test_id']}
        Test Title: {failure_data['test_title']}
        Error Message: {failure_data['error_message']}
        Failure Type: {failure_data['failure_type']}
        
        Stack Trace:
        {failure_data['stack_trace'][:1000]}...
        
        Console Errors: {failure_data['console_errors'][:3]}
        
        Performance Metrics: {json.dumps(failure_data['performance_metrics'], indent=2)}
        
        Browser Info: {json.dumps(failure_data['browser_info'], indent=2)}
        
        Environment: {json.dumps(failure_data['environment'], indent=2)}
        
        Steps Executed: {len(failure_data['steps_executed'])} steps
        
        Test Data Used: {json.dumps(failure_data['test_data_used'], indent=2)[:500]}...
        """
        
        return context
    
    def _load_business_rules(self) -> Dict[str, Any]:
        """Load business rules for impact assessment"""
        return {
            'critical_features': [
                'login', 'payment', 'checkout', 'registration', 'authentication'
            ],
            'high_impact_areas': [
                'user_journey', 'core_functionality', 'data_integrity'
            ],
            'severity_mapping': {
                'blocking': ['login_failure', 'payment_failure', 'data_loss'],
                'high': ['performance_degradation', 'ui_broken', 'feature_unavailable'],
                'medium': ['cosmetic_issues', 'minor_functionality'],
                'low': ['edge_cases', 'rare_scenarios']
            }
        }
    
    def _get_default_analysis_config(self) -> Dict[str, bool]:
        """Get default analysis configuration"""
        return {
            'perform_root_cause_analysis': True,
            'generate_business_summary': True,
            'generate_technical_report': True,
            'identify_self_healing': True,
            'perform_trend_analysis': True,
            'use_ai_analysis': True,
            'include_screenshots_analysis': True,
            'analyze_performance_patterns': True,
            'assess_business_impact': True
        }
    
    # Additional helper methods would be implemented for:
    # - Pattern recognition and similarity analysis
    # - Business impact assessment algorithms
    # - Quality score calculations
    # - Trend analysis and historical comparisons
    # - Self-healing implementation strategies
    # - Report formatting and visualization
    # And more specialized analysis methods...
