"""
Enhanced Debug Logger for QA Agent Pro
Provides comprehensive logging for all backend operations
"""
import logging
import json
import traceback
from datetime import datetime
from typing import Dict, Any, List
from threading import Lock
import os

class LiveLogHandler(logging.Handler):
    """Custom log handler for live log streaming"""
    
    def __init__(self, debug_logger):
        super().__init__()
        self.debug_logger = debug_logger
    
    def emit(self, record):
        """Emit log record to live logs"""
        try:
            # Format the record
            log_entry = {
                'id': f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
                'timestamp': datetime.now().isoformat(),
                'formatted_time': datetime.now().strftime('%H:%M:%S'),
                'level': record.levelname,
                'component': getattr(record, 'component', 'General'),
                'message': record.getMessage(),
                'data': getattr(record, 'data', {})
            }
            
            # Add to live logs
            self.debug_logger.add_live_log(log_entry)
            
        except Exception:
            self.handleError(record)

class EnhancedDebugLogger:
    """
    Comprehensive debug logger for tracking all backend operations
    """
    
    def __init__(self, log_level=logging.DEBUG):
        self.log_level = log_level
        self.live_logs = []
        self.log_lock = Lock()
        self.max_logs = 1000
        
        # Setup logging
        self.setup_logging()
        
    def setup_logging(self):
        """Setup comprehensive logging configuration"""
        # Create logs directory
        logs_dir = "logs"
        os.makedirs(logs_dir, exist_ok=True)
        
        # Configure main logger
        self.logger = logging.getLogger('qa_agent_pro')
        self.logger.setLevel(self.log_level)
        
        # Clear existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # File handler for persistent logs
        file_handler = logging.FileHandler(
            os.path.join(logs_dir, f'qa_agent_pro_{datetime.now().strftime("%Y%m%d")}.log'),
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        
        # Console handler for development
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # Custom handler for live logs
        live_handler = LiveLogHandler(self)
        live_handler.setLevel(logging.DEBUG)
        
        # Custom formatter
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        self.logger.addHandler(live_handler)
        
        # Specific loggers for different components
        self.website_analyzer_logger = logging.getLogger('qa_agent_pro.website_analyzer')
        self.test_generator_logger = logging.getLogger('qa_agent_pro.test_generator')
        self.selenium_executor_logger = logging.getLogger('qa_agent_pro.selenium_executor')
        self.api_logger = logging.getLogger('qa_agent_pro.api')
        
        # Add live handler to component loggers
        for logger in [self.website_analyzer_logger, self.test_generator_logger, 
                      self.selenium_executor_logger, self.api_logger]:
            logger.addHandler(live_handler)
            logger.setLevel(logging.DEBUG)
    
    def add_live_log(self, log_entry: Dict[str, Any]):
        """Add log entry to live logs"""
        with self.log_lock:
            self.live_logs.append(log_entry)
            # Keep only recent logs
            if len(self.live_logs) > self.max_logs:
                self.live_logs = self.live_logs[-self.max_logs:]
        
    def log_debug(self, component: str, message: str, data: Dict[str, Any] = None):
        """Log debug information"""
        log_entry = self._create_log_entry('DEBUG', component, message, data)
        self._add_to_live_logs(log_entry)
        self.logger.debug(f"[{component}] {message} {json.dumps(data) if data else ''}")
        
    def log_info(self, component: str, message: str, data: Dict[str, Any] = None):
        """Log info information"""
        log_entry = self._create_log_entry('INFO', component, message, data)
        self._add_to_live_logs(log_entry)
        self.logger.info(f"[{component}] {message} {json.dumps(data) if data else ''}")
        
    def log_warning(self, component: str, message: str, data: Dict[str, Any] = None):
        """Log warning information"""
        log_entry = self._create_log_entry('WARNING', component, message, data)
        self._add_to_live_logs(log_entry)
        self.logger.warning(f"[{component}] {message} {json.dumps(data) if data else ''}")
        
    def log_error(self, component: str, message: str, error: Exception = None, data: Dict[str, Any] = None):
        """Log error information"""
        error_data = data or {}
        if error:
            error_data.update({
                'error_type': type(error).__name__,
                'error_message': str(error),
                'traceback': traceback.format_exc()
            })
        
        log_entry = self._create_log_entry('ERROR', component, message, error_data)
        self._add_to_live_logs(log_entry)
        self.logger.error(f"[{component}] {message} {json.dumps(error_data)}")
        
    def log_execution_start(self, component: str, operation: str, parameters: Dict[str, Any] = None):
        """Log the start of an operation"""
        message = f"Starting {operation}"
        data = {'operation': operation, 'parameters': parameters or {}}
        self.log_info(component, message, data)
        
    def log_execution_complete(self, component: str, operation: str, result: Dict[str, Any] = None, duration: float = None):
        """Log the completion of an operation"""
        message = f"Completed {operation}"
        data = {'operation': operation, 'result': result or {}, 'duration_seconds': duration}
        self.log_info(component, message, data)
        
    def log_step(self, component: str, step: str, step_data: Dict[str, Any] = None):
        """Log individual steps in a process"""
        message = f"Step: {step}"
        data = {'step': step, 'step_data': step_data or {}}
        self.log_debug(component, message, data)
        
    def log_website_analysis(self, url: str, phase: str, data: Dict[str, Any] = None):
        """Specific logging for website analysis"""
        component = "WebsiteAnalyzer"
        message = f"Analysis phase: {phase} for {url}"
        analysis_data = {'url': url, 'phase': phase, 'data': data or {}}
        self.log_info(component, message, analysis_data)
        
    def log_test_generation(self, test_count: int, test_types: List[str], data: Dict[str, Any] = None):
        """Specific logging for test generation"""
        component = "TestGenerator"
        message = f"Generated {test_count} test cases"
        gen_data = {'test_count': test_count, 'test_types': test_types, 'data': data or {}}
        self.log_info(component, message, gen_data)
        
    def log_selenium_execution(self, test_name: str, status: str, data: Dict[str, Any] = None):
        """Specific logging for Selenium execution"""
        component = "SeleniumExecutor"
        message = f"Test '{test_name}' {status}"
        exec_data = {'test_name': test_name, 'status': status, 'data': data or {}}
        
        if status in ['failed', 'error']:
            self.log_error(component, message, data=exec_data)
        else:
            self.log_info(component, message, exec_data)
        
    def log_api_request(self, endpoint: str, method: str, params: Dict[str, Any] = None):
        """Log API requests"""
        component = "API"
        message = f"{method} {endpoint}"
        api_data = {'endpoint': endpoint, 'method': method, 'params': params or {}}
        self.log_debug(component, message, api_data)
        
    def log_api_response(self, endpoint: str, status_code: int, response_data: Dict[str, Any] = None):
        """Log API responses"""
        component = "API"
        message = f"Response {status_code} for {endpoint}"
        resp_data = {'endpoint': endpoint, 'status_code': status_code, 'response': response_data or {}}
        self.log_debug(component, message, resp_data)
        
    def _create_log_entry(self, level: str, component: str, message: str, data: Dict[str, Any] = None) -> Dict[str, Any]:
        """Create a structured log entry"""
        return {
            'id': f"{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}",
            'timestamp': datetime.now().isoformat(),
            'level': level,
            'component': component,
            'message': message,
            'data': data or {},
            'formatted_time': datetime.now().strftime('%H:%M:%S')
        }
        
    def _add_to_live_logs(self, log_entry: Dict[str, Any]):
        """Add log entry to live logs for real-time display"""
        with self.log_lock:
            self.live_logs.insert(0, log_entry)
            # Keep only the most recent logs
            if len(self.live_logs) > self.max_logs:
                self.live_logs = self.live_logs[:self.max_logs]
                
    def get_live_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Get recent live logs for real-time display"""
        with self.log_lock:
            return self.live_logs[:limit]
            
    def get_logs_by_component(self, component: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get logs filtered by component"""
        with self.log_lock:
            return [log for log in self.live_logs if log['component'] == component][:limit]
            
    def get_logs_by_level(self, level: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get logs filtered by level"""
        with self.log_lock:
            return [log for log in self.live_logs if log['level'] == level][:limit]
    
    def get_logs(self, component: str = None, level: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get logs with optional filtering by component and level"""
        with self.log_lock:
            filtered_logs = self.live_logs
            
            if component:
                filtered_logs = [log for log in filtered_logs if log['component'] == component]
            
            if level:
                filtered_logs = [log for log in filtered_logs if log['level'] == level]
                
            return filtered_logs[:limit]
    
    def get_components(self) -> List[str]:
        """Get list of all components that have logged messages"""
        with self.log_lock:
            components = set()
            for log in self.live_logs:
                components.add(log['component'])
            return sorted(list(components))
            
    def clear_logs(self):
        """Clear all live logs"""
        with self.log_lock:
            self.live_logs.clear()
            
    def get_summary(self) -> Dict[str, Any]:
        """Get logging summary"""
        with self.log_lock:
            total_logs = len(self.live_logs)
            level_counts = {}
            component_counts = {}
            
            for log in self.live_logs:
                level = log['level']
                component = log['component']
                
                level_counts[level] = level_counts.get(level, 0) + 1
                component_counts[component] = component_counts.get(component, 0) + 1
                
            return {
                'total_logs': total_logs,
                'level_counts': level_counts,
                'component_counts': component_counts,
                'latest_log': self.live_logs[0] if self.live_logs else None
            }

# Global logger instance
debug_logger = EnhancedDebugLogger()
