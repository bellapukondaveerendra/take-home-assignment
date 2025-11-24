# # from anthropic import Anthropic
# # from typing import Optional
# # import os

# # class VisionNavigator:
# #     def __init__(self, api_key: Optional[str] = None):
# #         self.client = Anthropic(api_key=api_key or os.getenv('ANTHROPIC_API_KEY'))
# #         self.model = "claude-sonnet-4-20250514"
    
# #     def analyze_and_decide(
# #         self,
# #         task_description: str,
# #         current_step: str,
# #         screenshot_base64: str,
# #         previous_actions: list[str]
# #     ) -> dict:
# #         """
# #         Analyze screenshot and decide next action
# #         """
        
# #         prompt = f"""You are navigating a web application to complete this task: "{task_description}"

# # Current step: {current_step}

# # Previous actions taken:
# # {chr(10).join(f"- {action}" for action in previous_actions) if previous_actions else "None yet"}

# # Analyze the screenshot and decide the NEXT SINGLE ACTION to take.

# # IMPORTANT GUIDELINES:
# # - Look for visible modals, dropdowns, forms, or popups in the current state
# # - Prioritize interactions with newly appeared UI elements
# # - Use specific CSS selectors: #id, .class, button[data-test="create"]
# # - For text-based selection: button:has-text("Create"), a:has-text("New Project")
# # - For input fields that need Enter key: use ACTION: press with VALUE: Enter
# # - If you see a modal or dialog, interact with it before moving to other elements
# # - Common patterns:
# #   * Todo apps: fill input, then press Enter (not click submit)
# #   * Modals: look for primary action buttons
# #   * Forms: fill all fields before submitting

# # Respond in this exact format:
# # ACTION: <click|fill|press|wait|done>
# # SELECTOR: <css selector>
# # VALUE: <value for fill, or key name for press (like "Enter", "Escape", "Tab")>
# # REASONING: <brief explanation>

# # Examples:
# # ACTION: fill
# # SELECTOR: input.new-todo
# # VALUE: Buy groceries
# # REASONING: Need to enter todo text in the input field

# # ACTION: press
# # SELECTOR: input.new-todo
# # VALUE: Enter
# # REASONING: Submit the todo by pressing Enter key

# # ACTION: click
# # SELECTOR: button:has-text("Create Project")
# # REASONING: Click the create button to open project creation dialog
# # """

# #         response = self.client.messages.create(
# #             model=self.model,
# #             max_tokens=1000,
# #             messages=[{
# #                 "role": "user",
# #                 "content": [
# #                     {
# #                         "type": "image",
# #                         "source": {
# #                             "type": "base64",
# #                             "media_type": "image/png",
# #                             "data": screenshot_base64
# #                         }
# #                     },
# #                     {
# #                         "type": "text",
# #                         "text": prompt
# #                     }
# #                 ]
# #             }]
# #         )
        
# #         return self._parse_response(response.content[0].text)
    
# #     def _parse_response(self, response_text: str) -> dict:
# #         """Parse Claude's response into structured format"""
# #         lines = response_text.strip().split('\n')
# #         result = {
# #             'action': 'wait',
# #             'selector': '',
# #             'value': '',
# #             'reasoning': ''
# #         }
        
# #         for line in lines:
# #             line = line.strip()
# #             if line.startswith('ACTION:'):
# #                 result['action'] = line.split(':', 1)[1].strip().lower()
# #             elif line.startswith('SELECTOR:'):
# #                 result['selector'] = line.split(':', 1)[1].strip()
# #             elif line.startswith('VALUE:'):
# #                 result['value'] = line.split(':', 1)[1].strip()
# #             elif line.startswith('REASONING:'):
# #                 result['reasoning'] = line.split(':', 1)[1].strip()
        
# #         return result



# from anthropic import Anthropic
# from typing import Optional
# import os

# class VisionNavigator:
#     def __init__(self, api_key: Optional[str] = None):
#         self.client = Anthropic(api_key=api_key or os.getenv('ANTHROPIC_API_KEY'))
#         self.model = "claude-sonnet-4-20250514"
    
#     def analyze_and_decide(
#         self,
#         task_description: str,
#         current_step: str,
#         screenshot_base64: str,
#         previous_actions: list[str],
#         ui_state: dict = None
#     ) -> dict:
#         """
#         Analyze screenshot and decide next action
#         """
        
#         ui_context = ""
#         if ui_state:
#             active_elements = [k for k, v in ui_state.items() if v]
#             if active_elements:
#                 ui_context = f"\n\nDETECTED UI ELEMENTS: {', '.join(active_elements)}\n- These elements are currently visible and may need interaction"
        
#         prompt = f"""You are navigating a web application to complete this task: "{task_description}"

# Current step: {current_step}

# Previous actions taken:
# {chr(10).join(f"- {action}" for action in previous_actions) if previous_actions else "None yet"}
# {ui_context}

# Analyze the screenshot and decide the NEXT SINGLE ACTION to take.

# IMPORTANT GUIDELINES:
# - Look for visible modals, dropdowns, forms, or popups in the current state
# - Prioritize interactions with newly appeared UI elements
# - Use specific CSS selectors when possible:
#   * IDs: #project-name, #issue-title
#   * Classes: .create-button, .modal-content
#   * Data attributes: [data-testid="create-project"], [aria-label="New Issue"]
#   * Text matching: button:has-text("Create"), a:has-text("New Project")
#   * Combination: button.primary:has-text("Save")
  
# - For different app types:
#   * Linear: Look for command palette (Cmd+K), create buttons, filter dropdowns
#   * Notion: Look for + buttons, slash commands, database headers
#   * Todo apps: Look for input fields, checkboxes, filters
  
# - Common interaction patterns:
#   * Forms: fill all required fields before submitting
#   * Modals: look for primary action buttons (usually bottom-right)
#   * Dropdowns: click trigger, then click option
#   * Text input: fill, then either press Enter or click submit
#   * Navigation: click buttons/links to open new screens

# - If stuck or unsure, use ACTION: wait to let page load

# Respond in this exact format:
# ACTION: <click|fill|press|wait|done>
# SELECTOR: <css selector or text description>
# VALUE: <value for fill, or key name for press (Enter, Escape, Tab, etc)>
# REASONING: <brief explanation of why this action>

# Examples:
# ACTION: fill
# SELECTOR: input[placeholder="Issue title"]
# VALUE: Fix navigation bug
# REASONING: Enter the issue title in the input field

# ACTION: click
# SELECTOR: button:has-text("Create Issue")
# REASONING: Click the create button to open issue creation dialog

# ACTION: press
# SELECTOR: input.search
# VALUE: Enter
# REASONING: Submit search query by pressing Enter

# ACTION: done
# SELECTOR: 
# VALUE: 
# REASONING: Task completed - new project is visible in the list
# """

#         response = self.client.messages.create(
#             model=self.model,
#             max_tokens=1500,
#             messages=[{
#                 "role": "user",
#                 "content": [
#                     {
#                         "type": "image",
#                         "source": {
#                             "type": "base64",
#                             "media_type": "image/png",
#                             "data": screenshot_base64
#                         }
#                     },
#                     {
#                         "type": "text",
#                         "text": prompt
#                     }
#                 ]
#             }]
#         )
        
#         return self._parse_response(response.content[0].text)
    
#     def _parse_response(self, response_text: str) -> dict:
#         """Parse Claude's response into structured format"""
#         lines = response_text.strip().split('\n')
#         result = {
#             'action': 'wait',
#             'selector': '',
#             'value': '',
#             'reasoning': ''
#         }
        
#         for line in lines:
#             line = line.strip()
#             if line.startswith('ACTION:'):
#                 result['action'] = line.split(':', 1)[1].strip().lower()
#             elif line.startswith('SELECTOR:'):
#                 result['selector'] = line.split(':', 1)[1].strip()
#             elif line.startswith('VALUE:'):
#                 result['value'] = line.split(':', 1)[1].strip()
#             elif line.startswith('REASONING:'):
#                 result['reasoning'] = line.split(':', 1)[1].strip()
        
#         return result





# from anthropic import Anthropic
# from typing import Optional
# import os

# class VisionNavigator:
#     def __init__(self, api_key: Optional[str] = None):
#         self.client = Anthropic(api_key=api_key or os.getenv('ANTHROPIC_API_KEY'))
#         self.model = "claude-sonnet-4-20250514"
    
#     def analyze_and_decide(
#         self,
#         task_description: str,
#         current_step: str,
#         screenshot_base64: str,
#         previous_actions: list[str],
#         ui_state: dict = None
#     ) -> dict:
#         """
#         Analyze screenshot and decide next action
#         """
        
#         ui_context = ""
#         if ui_state:
#             active_elements = [k for k, v in ui_state.items() if v]
#             if active_elements:
#                 ui_context = f"\n\nDETECTED UI ELEMENTS: {', '.join(active_elements)}\n- These elements are currently visible and may need interaction"
        
#         prompt = f"""You are navigating a web application to complete this task: "{task_description}"

# Current step: {current_step}

# Previous actions taken:
# {chr(10).join(f"- {action}" for action in previous_actions) if previous_actions else "None yet"}
# {ui_context}

# Analyze the screenshot and decide the NEXT SINGLE ACTION to take.

# IMPORTANT GUIDELINES:
# - Look for visible modals, dropdowns, forms, or popups in the current state
# - Prioritize interactions with newly appeared UI elements
# - Use TEXT-BASED selectors for better reliability:
#   * text="exact text" - for exact text match
#   * text=/pattern/i - for regex match
#   * For clickable text, just use: text="Create new issue"
  
# - Backup CSS selectors:
#   * IDs: #project-name, #issue-title
#   * Data attributes: [data-testid="create"], [aria-label="New Issue"]
#   * Classes only as last resort: .create-button
  
# - For Linear specifically:
#   * Command palette opens with Cmd+K (Meta+k)
#   * Menu items are usually clickable text, not buttons
#   * After command palette opens, you can type to search OR click visible options
#   * Use text="..." selectors for menu items
  
# - For Notion:
#   * Look for + buttons, slash commands
#   * Most actions are via text or icons
  
# - Common interaction patterns:
#   * Dropdown menus: items are often clickable divs/spans, not buttons
#   * Use text="..." to click on visible text options
#   * If previous action was press Meta+k, next action should interact with the opened menu

# - After certain actions, UI may take time to update:
#   * After clicking "Create new issue", wait for modal/form to appear
#   * After opening command palette, wait for menu to fully render
#   * If an action just succeeded but can't find next element, use ACTION: wait
  
# - Detection of failure patterns:
#   * If you tried to fill an input but it's not visible, maybe the form hasn't loaded yet
#   * Use ACTION: wait to let the UI catch up
#   * After wait, the input field should be visible

# - If the same action fails 3+ times, the system will auto-insert a wait

# - If the same action fails 3+ times, try a different approach

# Respond in this exact format:
# ACTION: <click|fill|press|wait|done>
# SELECTOR: <text="..." or css selector>
# VALUE: <value for fill, or key name for press (Enter, Escape, Tab, Meta+k, etc)>
# REASONING: <brief explanation of why this action>

# Examples:
# ACTION: press
# SELECTOR: body
# VALUE: Meta+k
# REASONING: Open Linear's command palette to access commands

# ACTION: click
# SELECTOR: text="Create new issue"
# REASONING: Click the create option that appeared in the dropdown

# ACTION: fill
# SELECTOR: input[placeholder="Issue title"]
# VALUE: Fix navigation bug
# REASONING: Enter the issue title

# ACTION: click
# SELECTOR: [aria-label="Create issue"]
# REASONING: Submit the new issue form
# """

#         response = self.client.messages.create(
#             model=self.model,
#             max_tokens=1500,
#             messages=[{
#                 "role": "user",
#                 "content": [
#                     {
#                         "type": "image",
#                         "source": {
#                             "type": "base64",
#                             "media_type": "image/png",
#                             "data": screenshot_base64
#                         }
#                     },
#                     {
#                         "type": "text",
#                         "text": prompt
#                     }
#                 ]
#             }]
#         )
        
#         return self._parse_response(response.content[0].text)
    
#     def _parse_response(self, response_text: str) -> dict:
#         """Parse Claude's response into structured format"""
#         lines = response_text.strip().split('\n')
#         result = {
#             'action': 'wait',
#             'selector': '',
#             'value': '',
#             'reasoning': ''
#         }
        
#         for line in lines:
#             line = line.strip()
#             if line.startswith('ACTION:'):
#                 result['action'] = line.split(':', 1)[1].strip().lower()
#             elif line.startswith('SELECTOR:'):
#                 result['selector'] = line.split(':', 1)[1].strip()
#             elif line.startswith('VALUE:'):
#                 result['value'] = line.split(':', 1)[1].strip()
#             elif line.startswith('REASONING:'):
#                 result['reasoning'] = line.split(':', 1)[1].strip()
        
#         return result



from anthropic import Anthropic
from typing import Optional
import os

class VisionNavigator:
    def __init__(self, api_key: Optional[str] = None):
        self.client = Anthropic(api_key=api_key or os.getenv('ANTHROPIC_API_KEY'))
        self.model = "claude-sonnet-4-20250514"
    
    def analyze_and_decide(
        self,
        task_description: str,
        current_step: str,
        screenshot_base64: str,
        previous_actions: list[str],
        ui_state: dict = None
    ) -> dict:
        """
        Analyze screenshot and decide next action
        """
        
        ui_context = ""
        if ui_state:
            active_elements = [k for k, v in ui_state.items() if v]
            if active_elements:
                ui_context = f"\n\nDETECTED UI ELEMENTS: {', '.join(active_elements)}\n- These elements are currently visible and may need interaction"
        
        # Check for recent action patterns
        recent_context = ""
        if previous_actions:
            last_action = previous_actions[-1] if previous_actions else ""
            if "click: text=" in last_action and "Create new issue" in last_action:
                recent_context = "\n\nRECENT ACTION: Just clicked 'Create new issue' - a modal/form should be opening. If you don't see input fields yet, use ACTION: wait."
        
        prompt = f"""You are navigating a web application to complete this task: "{task_description}"

Current step: {current_step}

Previous actions taken:
{chr(10).join(f"- {action}" for action in previous_actions) if previous_actions else "None yet"}
{ui_context}
{recent_context}

Analyze the screenshot and decide the NEXT SINGLE ACTION to take.

IMPORTANT GUIDELINES:
- Look CAREFULLY at what's actually visible in the screenshot
- Don't assume elements exist - only interact with what you can see
- If you just triggered an action (like clicking Create), the new UI might not be loaded yet

For Linear specifically:
* Command palette (Cmd+K) shows a dropdown with options
* Clicking "Create new issue" opens a NEW MODAL with input fields
* The modal takes a moment to appear - if you don't see input fields after clicking, use ACTION: wait
* The issue title input is usually an obvious text field in the modal
* Look for input fields with placeholders like "Issue title" or similar

Use TEXT-BASED selectors for better reliability:
* text="exact text" - for exact text match
* For clickable text: text="Create new issue"
* For input fields: input[placeholder="Issue title"], input[aria-label="Title"], or just input (if it's the obvious one)

Common interaction patterns:
* Dropdown menus: items are often clickable divs/spans, not buttons
* After clicking a menu item, WAIT for modal/form to appear
* If previous action was successful but you can't find the next element → use ACTION: wait
* Forms in modals: wait for them to fully load before trying to fill

Timing and waiting:
* If you just clicked "Create new issue" but don't see an input form → ACTION: wait
* If you tried to fill an input but it wasn't found → maybe the modal is still loading → ACTION: wait
* After ACTION: wait, the UI should be ready

Respond in this exact format:
ACTION: <click|fill|press|wait|done>
SELECTOR: <text="..." or css selector>
VALUE: <value for fill, or key name for press>
REASONING: <brief explanation - mention what you SEE in the screenshot>

Examples:
ACTION: wait
SELECTOR: 
VALUE: 
REASONING: Just clicked create button, waiting for modal to appear. I don't see input fields yet.

ACTION: fill
SELECTOR: input[placeholder="Issue title"]
VALUE: Fix navigation bug
REASONING: I can see the issue creation modal with a title input field

ACTION: click
SELECTOR: text="Create issue"
REASONING: I can see the submit button in the modal
"""

        response = self.client.messages.create(
            model=self.model,
            max_tokens=1500,
            messages=[{
                "role": "user",
                "content": [
                    {
                        "type": "image",
                        "source": {
                            "type": "base64",
                            "media_type": "image/png",
                            "data": screenshot_base64
                        }
                    },
                    {
                        "type": "text",
                        "text": prompt
                    }
                ]
            }]
        )
        
        return self._parse_response(response.content[0].text)
    
    def _parse_response(self, response_text: str) -> dict:
        """Parse Claude's response into structured format"""
        lines = response_text.strip().split('\n')
        result = {
            'action': 'wait',
            'selector': '',
            'value': '',
            'reasoning': ''
        }
        
        for line in lines:
            line = line.strip()
            if line.startswith('ACTION:'):
                result['action'] = line.split(':', 1)[1].strip().lower()
            elif line.startswith('SELECTOR:'):
                result['selector'] = line.split(':', 1)[1].strip()
            elif line.startswith('VALUE:'):
                result['value'] = line.split(':', 1)[1].strip()
            elif line.startswith('REASONING:'):
                result['reasoning'] = line.split(':', 1)[1].strip()
        
        return result