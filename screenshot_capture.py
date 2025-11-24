import os
from pathlib import Path
from datetime import datetime
from playwright.sync_api import Page
import base64

class ScreenshotCapture:
    def __init__(self, base_dir: str = "screenshots"):
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(exist_ok=True)
        self.screenshot_count = 0
    
    def capture(self, page: Page, step_name: str, workflow_id: str) -> tuple[str, str]:
        """
        Capture screenshot and return (file_path, base64_data)
        """
        self.screenshot_count += 1
        
        # Create workflow-specific directory
        workflow_dir = self.base_dir / workflow_id
        workflow_dir.mkdir(exist_ok=True)
        
        # Generate filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"step_{self.screenshot_count:02d}_{step_name}_{timestamp}.png"
        filepath = workflow_dir / filename
        
        # Capture screenshot
        screenshot_bytes = page.screenshot(path=str(filepath), full_page=False)
        
        # Convert to base64 for API
        base64_data = base64.b64encode(screenshot_bytes).decode('utf-8')
        
        return str(filepath), base64_data
    
    def reset_count(self) -> None:
        """Reset screenshot counter for new workflow"""
        self.screenshot_count = 0