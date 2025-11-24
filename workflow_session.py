# from datetime import datetime
# import json
# from pathlib import Path
# from typing import List, Dict

# class WorkflowSession:
#     def __init__(self, task_description: str, app_url: str):
#         self.task_description = task_description
#         self.app_url = app_url
#         self.workflow_id = datetime.now().strftime("%Y%m%d_%H%M%S")
#         self.steps: List[Dict] = []
#         self.screenshots: List[str] = []
#         self.actions_taken: List[str] = []
        
        
#     def add_step(
#         self,
#         step_number: int,
#         step_name: str,
#         screenshot_path: str,
#         action: dict,
#         success: bool,
#         message: str
#     ) -> None:
#         """Record a workflow step"""
#         step_data = {
#             'step_number': step_number,
#             'step_name': step_name,
#             'screenshot': screenshot_path,
#             'action': action,
#             'success': success,
#             'message': message,
#             'timestamp': datetime.now().isoformat()
#         }
#         self.steps.append(step_data)
#         self.screenshots.append(screenshot_path)
        
#         if success and action['action'] != 'wait':
#             self.actions_taken.append(f"{action['action']}: {action['selector']}")
    
#     def save(self) -> str:
#         """Save workflow session to JSON"""
#         output_dir = Path("workflows")
#         output_dir.mkdir(exist_ok=True)
        
#         output_file = output_dir / f"{self.workflow_id}_session.json"
        
#         session_data = {
#             'workflow_id': self.workflow_id,
#             'task_description': self.task_description,
#             'app_url': self.app_url,
#             'total_steps': len(self.steps),
#             'steps': self.steps,
#             'screenshots': self.screenshots,
#             'actions_taken': self.actions_taken
#         }
        
#         with open(output_file, 'w') as f:
#             json.dump(session_data, f, indent=2)
        
#         return str(output_file)
    
#     def print_summary(self) -> None:
#         """Print workflow summary"""
#         print(f"\n{'='*60}")
#         print(f"WORKFLOW COMPLETE: {self.task_description}")
#         print(f"{'='*60}")
#         print(f"Workflow ID: {self.workflow_id}")
#         print(f"Total Steps: {len(self.steps)}")
#         print(f"Screenshots: {len(self.screenshots)}")
#         print(f"\nActions Taken:")
#         for i, action in enumerate(self.actions_taken, 1):
#             print(f"  {i}. {action}")
#         print(f"\nSession saved")
#         print(f"{'='*60}\n")



from datetime import datetime
import json
from pathlib import Path
from typing import List, Dict
from playwright.sync_api import Page

class WorkflowSession:
    def __init__(self, task_description: str, app_url: str):
        self.task_description = task_description
        self.app_url = app_url
        self.workflow_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.steps: List[Dict] = []
        self.screenshots: List[str] = []
        self.actions_taken: List[str] = []
    
    def detect_ui_change(self, page: Page) -> dict:
        """
        Detect if significant UI change occurred (modal, dropdown, etc.)
        Returns dict of detected UI element types
        """
        indicators = {}
        
        try:
            indicators['modal'] = page.query_selector('[role="dialog"], .modal, .overlay, [aria-modal="true"]') is not None
        except:
            indicators['modal'] = False
        
        try:
            indicators['dropdown'] = page.query_selector('[role="menu"], .dropdown-menu, [aria-expanded="true"]') is not None
        except:
            indicators['dropdown'] = False
        
        try:
            indicators['toast'] = page.query_selector('[role="alert"], .toast, .notification') is not None
        except:
            indicators['toast'] = False
        
        try:
            indicators['form'] = page.query_selector('form') is not None
        except:
            indicators['form'] = False
        
        return indicators
        
    def add_step(
        self,
        step_number: int,
        step_name: str,
        screenshot_path: str,
        action: dict,
        success: bool,
        message: str
    ) -> None:
        """Record a workflow step"""
        step_data = {
            'step_number': step_number,
            'step_name': step_name,
            'screenshot': screenshot_path,
            'action': action,
            'success': success,
            'message': message,
            'timestamp': datetime.now().isoformat()
        }
        self.steps.append(step_data)
        self.screenshots.append(screenshot_path)
        
        if success and action['action'] != 'wait':
            self.actions_taken.append(f"{action['action']}: {action['selector']}")
    
    def save(self) -> str:
        """Save workflow session to JSON"""
        output_dir = Path("workflows")
        output_dir.mkdir(exist_ok=True)
        
        output_file = output_dir / f"{self.workflow_id}_session.json"
        
        session_data = {
            'workflow_id': self.workflow_id,
            'task_description': self.task_description,
            'app_url': self.app_url,
            'total_steps': len(self.steps),
            'steps': self.steps,
            'screenshots': self.screenshots,
            'actions_taken': self.actions_taken
        }
        
        with open(output_file, 'w') as f:
            json.dump(session_data, f, indent=2)
        
        return str(output_file)
    
    def print_summary(self) -> None:
        """Print workflow summary"""
        print(f"\n{'='*60}")
        print(f"WORKFLOW COMPLETE: {self.task_description}")
        print(f"{'='*60}")
        print(f"Workflow ID: {self.workflow_id}")
        print(f"Total Steps: {len(self.steps)}")
        print(f"Screenshots: {len(self.screenshots)}")
        print(f"\nActions Taken:")
        for i, action in enumerate(self.actions_taken, 1):
            print(f"  {i}. {action}")
        print(f"\nSession saved")
        print(f"{'='*60}\n")