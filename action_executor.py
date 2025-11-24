# from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout
# import time
# import re

# class ActionExecutor:
#     def __init__(self, page: Page):
#         self.page = page
    
#     def execute(self, action: dict) -> tuple[bool, str]:
#         """
#         Execute action and return (success, message)
        
#         Supported action formats:
#         - click:selector
#         - fill:selector:value
#         - press:selector:key
#         - wait
#         - done
#         """
#         action_type = action['action']
#         selector = action['selector']
#         value = action.get('value', '')
        
#         try:
#             if action_type == 'click':
#                 return self._click(selector)
#             elif action_type == 'fill':
#                 return self._fill(selector, value)
#             elif action_type == 'press':
#                 return self._press(selector, value)
#             elif action_type == 'wait':
#                 return self._wait()
#             elif action_type == 'done':
#                 return True, "Workflow complete"
#             else:
#                 return False, f"Unknown action type: {action_type}"
        
#         except PlaywrightTimeout as e:
#             return False, f"Timeout: {str(e)}"
#         except Exception as e:
#             return False, f"Error: {str(e)}"
    
#     def _click(self, selector: str) -> tuple[bool, str]:
#         """Click element with multiple fallback strategies"""
#         # Try direct click
#         try:
#             self.page.click(selector, timeout=5000)
#         except:
#             # Fallback: wait for element and force click
#             self.page.wait_for_selector(selector, timeout=5000)
#             self.page.eval_on_selector(selector, "el => el.click()")
        
#         time.sleep(1)
#         try:
#             self.page.wait_for_load_state('domcontentloaded', timeout=3000)
#         except:
#             pass
        
#         return True, f"Clicked: {selector}"
    
#     def _fill(self, selector: str, value: str) -> tuple[bool, str]:
#         """Fill input field with proper focus handling"""
#         # Clear first, then fill
#         self.page.click(selector, timeout=5000)
#         self.page.fill(selector, "", timeout=5000)
#         self.page.fill(selector, value, timeout=5000)
#         time.sleep(0.5)
#         return True, f"Filled {selector} with: {value}"
    
#     def _press(self, selector: str, key: str) -> tuple[bool, str]:
#         """Press key on element"""
#         # Focus element first
#         self.page.click(selector, timeout=5000)
#         self.page.press(selector, key, timeout=5000)
#         time.sleep(1)
#         try:
#             self.page.wait_for_load_state('domcontentloaded', timeout=3000)
#         except:
#             pass
#         return True, f"Pressed {key} on: {selector}"
    
#     def _wait(self) -> tuple[bool, str]:
#         """Wait for page stability"""
#         time.sleep(2)
#         try:
#             self.page.wait_for_load_state('networkidle', timeout=5000)
#         except:
#             pass
#         return True, "Waited for page to stabilize"



from playwright.sync_api import Page, TimeoutError as PlaywrightTimeout
import time
import re

class ActionExecutor:
    def __init__(self, page: Page):
        self.page = page
    
    def execute(self, action: dict) -> tuple[bool, str]:
        """
        Execute action and return (success, message)
        """
        action_type = action['action']
        selector = action['selector']
        value = action.get('value', '')
        
        try:
            if action_type == 'click':
                return self._click(selector)
            elif action_type == 'fill':
                return self._fill(selector, value)
            elif action_type == 'press':
                return self._press(selector, value)
            elif action_type == 'wait':
                return self._wait()
            elif action_type == 'done':
                return True, "Workflow complete"
            else:
                return False, f"Unknown action type: {action_type}"
        
        except PlaywrightTimeout as e:
            return False, f"Timeout: {str(e)}"
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def _click(self, selector: str) -> tuple[bool, str]:
        """Click element with multiple fallback strategies"""
        
        # Strategy 1: Try direct click
        try:
            self.page.click(selector, timeout=5000)
            time.sleep(1)
            try:
                self.page.wait_for_load_state('domcontentloaded', timeout=3000)
            except:
                pass
            return True, f"Clicked: {selector}"
        except:
            pass
        
        # Strategy 2: If it's a text selector, try variations
        if 'text=' in selector or ':has-text(' in selector:
            try:
                # Extract the text from the selector
                text_match = re.search(r':has-text\("([^"]+)"\)|:has-text\(\'([^\']+)\'\)|text="([^"]+)"|text=\'([^\']+)\'|text=([^\s]+)', selector)
                if text_match:
                    text = next((g for g in text_match.groups() if g), None)
                    
                    if text:
                        # Try exact text match
                        try:
                            self.page.click(f'text="{text}"', timeout=5000)
                            time.sleep(1)
                            return True, f"Clicked (exact text): {text}"
                        except:
                            pass
                        
                        # Try partial text match
                        try:
                            self.page.click(f'text={text}', timeout=5000)
                            time.sleep(1)
                            return True, f"Clicked (partial text): {text}"
                        except:
                            pass
                        
                        # Try case-insensitive
                        try:
                            self.page.click(f':text-is("{text}")', timeout=5000)
                            time.sleep(1)
                            return True, f"Clicked (text-is): {text}"
                        except:
                            pass
            except:
                pass
        
        # Strategy 3: Try finding by role and text (for Linear dropdowns)
        if 'text=' in selector or ':has-text(' in selector:
            try:
                text_match = re.search(r'text="([^"]+)"|text=\'([^\']+)\'|:has-text\("([^"]+)"\)', selector)
                if text_match:
                    text = next((g for g in text_match.groups() if g), None)
                    if text:
                        # Try finding by role="option" with text
                        self.page.click(f'[role="option"]:has-text("{text}")', timeout=5000)
                        time.sleep(1)
                        return True, f"Clicked (role option): {text}"
            except:
                pass
        
        # Strategy 4: Try getting element and forcing click
        try:
            element = self.page.wait_for_selector(selector, timeout=5000, state='attached')
            element.click(force=True, timeout=5000)
            time.sleep(1)
            try:
                self.page.wait_for_load_state('domcontentloaded', timeout=3000)
            except:
                pass
            return True, f"Clicked (forced): {selector}"
        except:
            pass
        
        # Strategy 5: Try JavaScript click on any matching element
        try:
            # For text-based selectors, find element containing text
            if 'text=' in selector or ':has-text(' in selector:
                text_match = re.search(r'text="([^"]+)"|:has-text\("([^"]+)"\)', selector)
                if text_match:
                    text = next((g for g in text_match.groups() if g), None)
                    if text:
                        # Find element by text content and click it
                        self.page.evaluate(f'''() => {{
                            const elements = Array.from(document.querySelectorAll('*'));
                            const element = elements.find(el => el.textContent.includes("{text}"));
                            if (element) element.click();
                        }}''')
                        time.sleep(1)
                        return True, f"Clicked (JS text search): {text}"
            
            # Otherwise try direct JS click
            self.page.eval_on_selector(selector, "el => el.click()")
            time.sleep(1)
            return True, f"Clicked (JS): {selector}"
        except:
            pass
        
        # All strategies failed
        return False, f"Could not click: {selector} (tried multiple strategies)"
    
    def _fill(self, selector: str, value: str) -> tuple[bool, str]:
        """Fill input field with proper focus handling"""
        try:
            # Wait for element
            self.page.wait_for_selector(selector, timeout=5000, state='visible')
            
            # Clear first, then fill
            self.page.click(selector, timeout=5000)
            self.page.fill(selector, "", timeout=5000)
            self.page.fill(selector, value, timeout=5000)
            time.sleep(0.5)
            return True, f"Filled {selector} with: {value}"
        except Exception as e:
            return False, f"Could not fill {selector}: {str(e)}"
    
    def _press(self, selector: str, key: str) -> tuple[bool, str]:
        """Press key on element"""
        try:
            # Special case: if selector is 'body', press on page directly
            if selector.lower() == 'body':
                # Handle modifier keys
                if key in ['Meta+k', 'Cmd+k', 'Command+k']:
                    self.page.keyboard.press('Meta+k')
                elif key in ['Ctrl+k']:
                    self.page.keyboard.press('Control+k')
                else:
                    self.page.keyboard.press(key)
            else:
                # Focus element first
                self.page.click(selector, timeout=5000)
                self.page.press(selector, key, timeout=5000)
            
            time.sleep(1)
            try:
                self.page.wait_for_load_state('domcontentloaded', timeout=3000)
            except:
                pass
            return True, f"Pressed {key} on: {selector}"
        except Exception as e:
            return False, f"Could not press {key} on {selector}: {str(e)}"
    
    def _wait(self) -> tuple[bool, str]:
        """Wait for page stability"""
        time.sleep(2)
        try:
            self.page.wait_for_load_state('networkidle', timeout=5000)
        except:
            pass
        return True, "Waited for page to stabilize"