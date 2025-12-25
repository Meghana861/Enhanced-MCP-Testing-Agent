"""
Test Scheduler
Advanced test scheduling and execution management system
"""

import asyncio
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Callable
import json
from enum import Enum
import schedule
import time
from concurrent.futures import ThreadPoolExecutor
import uuid

class ScheduleType(Enum):
    """Test schedule types"""
    IMMEDIATE = "immediate"
    DELAYED = "delayed"
    RECURRING = "recurring"
    CONDITIONAL = "conditional"

class TestPriority(Enum):
    """Test execution priorities"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    CRITICAL = 4

class TestStatus(Enum):
    """Test execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    PAUSED = "paused"

class TestScheduler:
    """
    Advanced test scheduler for managing test execution workflows
    """
    
    def __init__(self, max_concurrent_tests: int = 5):
        """
        Initialize the test scheduler
        
        Args:
            max_concurrent_tests: Maximum number of concurrent test executions
        """
        self.max_concurrent_tests = max_concurrent_tests
        self.scheduled_tests = {}
        self.running_tests = {}
        self.completed_tests = {}
        self.test_queue = []
        self.executor = ThreadPoolExecutor(max_workers=max_concurrent_tests)
        self.is_running = False
        
    async def schedule_test(self, test_config: Dict[str, Any], schedule_config: Dict[str, Any]) -> str:
        """
        Schedule a test for execution
        
        Args:
            test_config: Test configuration
            schedule_config: Schedule configuration
            
        Returns:
            Test execution ID
        """
        test_id = str(uuid.uuid4())
        
        scheduled_test = {
            'test_id': test_id,
            'test_config': test_config,
            'schedule_config': schedule_config,
            'status': TestStatus.PENDING.value,
            'priority': schedule_config.get('priority', TestPriority.MEDIUM.value),
            'scheduled_time': self._calculate_schedule_time(schedule_config),
            'created_at': datetime.now().isoformat(),
            'attempts': 0,
            'max_attempts': schedule_config.get('max_attempts', 3),
            'dependencies': schedule_config.get('dependencies', []),
            'timeout': schedule_config.get('timeout', 3600)  # 1 hour default
        }
        
        self.scheduled_tests[test_id] = scheduled_test
        logging.info(f"Test scheduled: {test_id} for {scheduled_test['scheduled_time']}")
        
        return test_id
    
    async def schedule_test_suite(self, test_suite_config: Dict[str, Any]) -> List[str]:
        """
        Schedule a suite of tests
        
        Args:
            test_suite_config: Test suite configuration
            
        Returns:
            List of test execution IDs
        """
        suite_id = str(uuid.uuid4())
        test_ids = []
        
        tests = test_suite_config.get('tests', [])
        suite_schedule = test_suite_config.get('schedule', {})
        execution_strategy = test_suite_config.get('execution_strategy', 'parallel')
        
        for i, test_config in enumerate(tests):
            # Create individual test schedule
            test_schedule = suite_schedule.copy()
            
            if execution_strategy == 'sequential':
                # Add dependencies for sequential execution
                if i > 0:
                    test_schedule['dependencies'] = [test_ids[i-1]]
                    # Delay subsequent tests
                    base_time = test_schedule.get('scheduled_time', datetime.now())
                    if isinstance(base_time, str):
                        base_time = datetime.fromisoformat(base_time)
                    test_schedule['scheduled_time'] = (base_time + timedelta(minutes=i * 5)).isoformat()
            
            test_schedule['suite_id'] = suite_id
            test_schedule['suite_position'] = i
            
            test_id = await self.schedule_test(test_config, test_schedule)
            test_ids.append(test_id)
        
        logging.info(f"Test suite scheduled: {suite_id} with {len(test_ids)} tests")
        return test_ids
    
    async def start_scheduler(self):
        """Start the test scheduler"""
        self.is_running = True
        logging.info("Test scheduler started")
        
        while self.is_running:
            try:
                await self._process_scheduled_tests()
                await self._check_running_tests()
                await asyncio.sleep(10)  # Check every 10 seconds
                
            except Exception as e:
                logging.error(f"Scheduler error: {str(e)}")
                await asyncio.sleep(30)  # Wait before retrying
    
    async def stop_scheduler(self):
        """Stop the test scheduler"""
        self.is_running = False
        
        # Cancel running tests gracefully
        for test_id in list(self.running_tests.keys()):
            await self.cancel_test(test_id)
        
        self.executor.shutdown(wait=True)
        logging.info("Test scheduler stopped")
    
    async def cancel_test(self, test_id: str) -> bool:
        """
        Cancel a scheduled or running test
        
        Args:
            test_id: Test execution ID
            
        Returns:
            True if successfully cancelled
        """
        try:
            if test_id in self.scheduled_tests:
                self.scheduled_tests[test_id]['status'] = TestStatus.CANCELLED.value
                logging.info(f"Scheduled test cancelled: {test_id}")
                return True
            
            elif test_id in self.running_tests:
                test_info = self.running_tests[test_id]
                future = test_info.get('future')
                if future and not future.done():
                    future.cancel()
                
                test_info['status'] = TestStatus.CANCELLED.value
                test_info['end_time'] = datetime.now().isoformat()
                
                # Move to completed tests
                self.completed_tests[test_id] = self.running_tests.pop(test_id)
                logging.info(f"Running test cancelled: {test_id}")
                return True
            
        except Exception as e:
            logging.error(f"Failed to cancel test {test_id}: {str(e)}")
        
        return False
    
    async def pause_test(self, test_id: str) -> bool:
        """
        Pause a running test
        
        Args:
            test_id: Test execution ID
            
        Returns:
            True if successfully paused
        """
        if test_id in self.running_tests:
            self.running_tests[test_id]['status'] = TestStatus.PAUSED.value
            logging.info(f"Test paused: {test_id}")
            return True
        
        return False
    
    async def resume_test(self, test_id: str) -> bool:
        """
        Resume a paused test
        
        Args:
            test_id: Test execution ID
            
        Returns:
            True if successfully resumed
        """
        if test_id in self.running_tests and self.running_tests[test_id]['status'] == TestStatus.PAUSED.value:
            self.running_tests[test_id]['status'] = TestStatus.RUNNING.value
            logging.info(f"Test resumed: {test_id}")
            return True
        
        return False
    
    def get_test_status(self, test_id: str) -> Dict[str, Any]:
        """
        Get the current status of a test
        
        Args:
            test_id: Test execution ID
            
        Returns:
            Test status information
        """
        if test_id in self.scheduled_tests:
            return self.scheduled_tests[test_id]
        elif test_id in self.running_tests:
            return self.running_tests[test_id]
        elif test_id in self.completed_tests:
            return self.completed_tests[test_id]
        else:
            return {'error': 'Test not found'}
    
    def get_scheduler_status(self) -> Dict[str, Any]:
        """
        Get the current scheduler status
        
        Returns:
            Scheduler status information
        """
        return {
            'is_running': self.is_running,
            'scheduled_tests': len(self.scheduled_tests),
            'running_tests': len(self.running_tests),
            'completed_tests': len(self.completed_tests),
            'max_concurrent_tests': self.max_concurrent_tests,
            'available_slots': self.max_concurrent_tests - len(self.running_tests)
        }
    
    async def _process_scheduled_tests(self):
        """Process scheduled tests that are ready to run"""
        current_time = datetime.now()
        ready_tests = []
        
        # Find tests ready for execution
        for test_id, test_info in self.scheduled_tests.items():
            if test_info['status'] != TestStatus.PENDING.value:
                continue
            
            scheduled_time = datetime.fromisoformat(test_info['scheduled_time'])
            if current_time >= scheduled_time:
                # Check dependencies
                if self._are_dependencies_satisfied(test_info):
                    ready_tests.append((test_id, test_info))
        
        # Sort by priority and schedule time
        ready_tests.sort(key=lambda x: (x[1]['priority'], x[1]['scheduled_time']), reverse=True)
        
        # Execute tests up to the concurrent limit
        available_slots = self.max_concurrent_tests - len(self.running_tests)
        
        for test_id, test_info in ready_tests[:available_slots]:
            await self._start_test_execution(test_id, test_info)
    
    async def _start_test_execution(self, test_id: str, test_info: Dict[str, Any]):
        """Start executing a test"""
        try:
            # Move from scheduled to running
            test_info['status'] = TestStatus.RUNNING.value
            test_info['start_time'] = datetime.now().isoformat()
            test_info['attempts'] += 1
            
            self.running_tests[test_id] = self.scheduled_tests.pop(test_id)
            
            # Submit test execution to thread pool
            future = self.executor.submit(self._execute_test, test_id, test_info)
            self.running_tests[test_id]['future'] = future
            
            logging.info(f"Test execution started: {test_id}")
            
        except Exception as e:
            logging.error(f"Failed to start test execution {test_id}: {str(e)}")
            test_info['status'] = TestStatus.FAILED.value
            test_info['error'] = str(e)
    
    def _execute_test(self, test_id: str, test_info: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a test (runs in thread pool)
        
        Args:
            test_id: Test execution ID
            test_info: Test information
            
        Returns:
            Test execution result
        """
        try:
            # This is a placeholder for actual test execution
            # In a real implementation, this would call the appropriate test executor
            
            test_config = test_info['test_config']
            test_type = test_config.get('type', 'unknown')
            
            # Simulate test execution
            execution_result = {
                'test_id': test_id,
                'status': 'completed',
                'start_time': test_info['start_time'],
                'end_time': datetime.now().isoformat(),
                'result': 'passed',  # This would be actual test result
                'details': f"Test {test_type} executed successfully"
            }
            
            # Simulate test duration
            import time
            time.sleep(random.randint(5, 30))  # 5-30 seconds
            
            return execution_result
            
        except Exception as e:
            return {
                'test_id': test_id,
                'status': 'failed',
                'error': str(e),
                'end_time': datetime.now().isoformat()
            }
    
    async def _check_running_tests(self):
        """Check status of running tests"""
        completed_test_ids = []
        
        for test_id, test_info in self.running_tests.items():
            future = test_info.get('future')
            
            if future and future.done():
                try:
                    result = future.result()
                    test_info.update(result)
                    test_info['status'] = result.get('status', TestStatus.COMPLETED.value)
                    
                except Exception as e:
                    test_info['status'] = TestStatus.FAILED.value
                    test_info['error'] = str(e)
                    test_info['end_time'] = datetime.now().isoformat()
                
                completed_test_ids.append(test_id)
            
            # Check for timeout
            elif self._is_test_timeout(test_info):
                await self.cancel_test(test_id)
                test_info['status'] = TestStatus.FAILED.value
                test_info['error'] = 'Test execution timeout'
                completed_test_ids.append(test_id)
        
        # Move completed tests
        for test_id in completed_test_ids:
            if test_id in self.running_tests:
                self.completed_tests[test_id] = self.running_tests.pop(test_id)
                
                # Handle retries for failed tests
                test_info = self.completed_tests[test_id]
                if (test_info['status'] == TestStatus.FAILED.value and 
                    test_info['attempts'] < test_info['max_attempts']):
                    await self._retry_test(test_id, test_info)
    
    async def _retry_test(self, test_id: str, test_info: Dict[str, Any]):
        """Retry a failed test"""
        retry_delay = test_info.get('retry_delay', 300)  # 5 minutes default
        
        # Reset test info for retry
        test_info['status'] = TestStatus.PENDING.value
        test_info['scheduled_time'] = (datetime.now() + timedelta(seconds=retry_delay)).isoformat()
        
        # Move back to scheduled tests
        self.scheduled_tests[test_id] = self.completed_tests.pop(test_id)
        
        logging.info(f"Test scheduled for retry: {test_id} (attempt {test_info['attempts']})")
    
    def _calculate_schedule_time(self, schedule_config: Dict[str, Any]) -> str:
        """Calculate when a test should be scheduled"""
        schedule_type = schedule_config.get('type', ScheduleType.IMMEDIATE.value)
        
        if schedule_type == ScheduleType.IMMEDIATE.value:
            return datetime.now().isoformat()
        
        elif schedule_type == ScheduleType.DELAYED.value:
            delay_seconds = schedule_config.get('delay_seconds', 0)
            return (datetime.now() + timedelta(seconds=delay_seconds)).isoformat()
        
        elif schedule_type == ScheduleType.RECURRING.value:
            # For recurring tests, schedule the first run
            return schedule_config.get('start_time', datetime.now().isoformat())
        
        else:
            return datetime.now().isoformat()
    
    def _are_dependencies_satisfied(self, test_info: Dict[str, Any]) -> bool:
        """Check if test dependencies are satisfied"""
        dependencies = test_info.get('dependencies', [])
        
        for dep_test_id in dependencies:
            if dep_test_id in self.completed_tests:
                dep_status = self.completed_tests[dep_test_id]['status']
                if dep_status != TestStatus.COMPLETED.value:
                    return False
            else:
                return False  # Dependency not completed
        
        return True
    
    def _is_test_timeout(self, test_info: Dict[str, Any]) -> bool:
        """Check if a test has timed out"""
        timeout = test_info.get('timeout', 3600)  # 1 hour default
        start_time = datetime.fromisoformat(test_info['start_time'])
        
        return (datetime.now() - start_time).total_seconds() > timeout
    
    def generate_schedule_report(self) -> Dict[str, Any]:
        """Generate a comprehensive schedule report"""
        report = {
            'timestamp': datetime.now().isoformat(),
            'scheduler_status': self.get_scheduler_status(),
            'scheduled_tests': list(self.scheduled_tests.values()),
            'running_tests': list(self.running_tests.values()),
            'completed_tests': list(self.completed_tests.values()),
            'statistics': {
                'total_tests': len(self.scheduled_tests) + len(self.running_tests) + len(self.completed_tests),
                'success_rate': self._calculate_success_rate(),
                'average_execution_time': self._calculate_average_execution_time()
            }
        }
        
        return report
    
    def _calculate_success_rate(self) -> float:
        """Calculate test success rate"""
        if not self.completed_tests:
            return 0.0
        
        passed_tests = sum(1 for test in self.completed_tests.values() 
                          if test.get('status') == TestStatus.COMPLETED.value)
        
        return (passed_tests / len(self.completed_tests)) * 100
    
    def _calculate_average_execution_time(self) -> float:
        """Calculate average test execution time"""
        if not self.completed_tests:
            return 0.0
        
        total_time = 0
        count = 0
        
        for test in self.completed_tests.values():
            start_time = test.get('start_time')
            end_time = test.get('end_time')
            
            if start_time and end_time:
                start = datetime.fromisoformat(start_time)
                end = datetime.fromisoformat(end_time)
                total_time += (end - start).total_seconds()
                count += 1
        
        return total_time / count if count > 0 else 0.0
