import os
from dotenv import load_dotenv
from browser_manager import BrowserManager
from screenshot_capture import ScreenshotCapture
from vision_navigator import VisionNavigator
from action_executor import ActionExecutor
from workflow_session import WorkflowSession
import time

load_dotenv()

class WorkflowCaptureSystem:
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.max_steps = 20
    
    def setup_authenticated_session(self, app_name: str) -> tuple[BrowserManager, any]:
        """
        Setup browser with persistent session for apps requiring login
        This maintains cookies/session across runs
        """
        print(f"\n🔐 Setting up authenticated session for {app_name}...")
        
        # Use persistent context - this will save login state
        browser = BrowserManager(headless=self.headless)
        page = browser.start(use_persistent_context=True, user_data_dir=f"./browser_data_{app_name}")
        
        return browser, page
    
    def handle_notion_onboarding(self, page) -> bool:
        """Handle Notion onboarding flow if present"""
        if '/onboarding' not in page.url:
            return True  # Not on onboarding, nothing to do
        
        print("📋 Detected Notion onboarding page, attempting to complete...")
        
        try:
            # Step 1: Click "For work" option
            print("   Selecting 'For work'...")
            try:
                page.click('text="For work"', timeout=5000)
                time.sleep(2)
            except:
                # Try alternative selectors
                try:
                    page.click('[role="button"]:has-text("For work")', timeout=5000)
                    time.sleep(2)
                except:
                    print("   ⚠️  Could not find 'For work' button")
                    return False
            
            # Wait for next step
            try:
                page.wait_for_load_state('networkidle', timeout=10000)
            except:
                pass
            
            # Step 2: Handle any subsequent onboarding steps
            max_attempts = 5
            attempts = 0
            
            while '/onboarding' in page.url and attempts < max_attempts:
                attempts += 1
                print(f"   Onboarding step {attempts}...")
                
                # Look for common continue/skip buttons
                clicked = False
                for selector in [
                    'text="Continue"',
                    'text="Skip"', 
                    'text="Get started"',
                    'text="Next"',
                    '[aria-label="Continue"]',
                    'button:has-text("Continue")',
                    'button:has-text("Skip")'
                ]:
                    try:
                        page.click(selector, timeout=2000)
                        time.sleep(2)
                        clicked = True
                        break
                    except:
                        continue
                
                if not clicked:
                    # No button found, might be on a different type of step
                    print("   ⚠️  No continue button found")
                    break
                
                # Wait for navigation
                try:
                    page.wait_for_load_state('networkidle', timeout=5000)
                except:
                    pass
            
            # Check if we're out of onboarding
            if '/onboarding' not in page.url:
                print("   ✅ Completed onboarding automatically!\n")
                return True
            else:
                print("   ⚠️  Still on onboarding page")
                return False
                
        except Exception as e:
            print(f"   ❌ Error during onboarding: {e}")
            return False
    
    def login_notion(self, page) -> bool:
        """Handle Notion login"""
        print("🔐 Setting up Notion...")
        
        # Go directly to login page
        page.goto("https://www.notion.so/login")
        time.sleep(3)
        
        # Check if already logged in (might be redirected)
        current_url = page.url
        
        # If we're already past login, check if we need to handle onboarding
        if '/login' not in current_url:
            print("✅ Already logged in!")
            
            # Handle onboarding if present
            if '/onboarding' in current_url:
                if self.handle_notion_onboarding(page):
                    return True
                else:
                    print("\n⚠️  Please complete onboarding manually")
                    print("Press Enter when you're in your workspace...")
                    input()
                    time.sleep(2)
                    return '/onboarding' not in page.url
            
            # Already in workspace
            return True
        
        # Need to log in
        print("\n" + "="*60)
        print("NOTION LOGIN AND SETUP")
        print("="*60)
        print("\nPlease complete these steps in the browser window:")
        print("")
        print("1. 📧 Log in to Notion")
        print("   - Use Email/Password (recommended)")
        print("   - Or use SSO if you prefer")
        print("")
        print("2. 📂 Complete any onboarding steps")
        print("   - The script will try to auto-complete onboarding")
        print("   - Or you can click through manually")
        print("")
        print("3. 📄 Reach your workspace")
        print("   - Wait until you see your workspace/pages")
        print("")
        print("4. ✅ Confirm you're ready")
        print("   - Type 'ready' and press Enter")
        print("="*60)
        print("\nWaiting for you to complete login...")
        print("Type 'ready' when done: ", end='')
        
        user_input = input().strip().lower()
        
        if user_input != 'ready':
            print("\n❌ Setup cancelled\n")
            return False
        
        # Give a moment for any pending navigation to complete
        print("\n🔄 Checking current page state...")
        time.sleep(2)
        
        # Force a page state refresh
        try:
            page.wait_for_load_state('networkidle', timeout=3000)
        except:
            pass
        
        current_url = page.url
        print(f"   Current URL: {current_url}")
        
        # Check if on onboarding
        if '/onboarding' in current_url:
            print("   📋 Detected onboarding page")
            
            if self.handle_notion_onboarding(page):
                print("   ✅ Onboarding completed!")
                return True
            else:
                print("\n⚠️  Could not auto-complete onboarding")
                print("Please complete it manually and press Enter...")
                input()
                time.sleep(2)
                
                current_url = page.url
                if '/onboarding' not in current_url:
                    print("   ✅ Onboarding completed!\n")
                    return True
                else:
                    print("   ❌ Still on onboarding\n")
                    return False
        
        # Check if successfully logged in
        success_indicators = [
            "/login" not in current_url,
            len(current_url.split('/')[-1]) > 20,  # Has a page ID
            "notion.so/" in current_url and current_url != "https://www.notion.so/login"
        ]
        
        if any(success_indicators):
            print("   ✅ Login successful!")
            
            # Double check with page content
            try:
                has_notion_ui = (
                    page.query_selector('[data-block-id]') is not None or
                    page.query_selector('[class*="notion"]') is not None or
                    page.query_selector('button, input, div[role]') is not None
                )
                
                if has_notion_ui:
                    print("   ✅ Workspace loaded")
            except:
                pass
            
            print("\n✅ Ready to start!\n")
            return True
        
        print(f"\n❌ Could not verify login")
        print(f"   Current URL: {current_url}\n")
        return False
    
    def login_linear(self, page) -> bool:
        """Handle Linear login with better detection"""
        print("🔐 Checking Linear authentication...")
        page.goto("https://linear.app")
        time.sleep(3)
        
        # Check if already logged in
        current_url = page.url
        if "linear.app/team/" in current_url or "linear.app/workspace" in current_url:
            print("✅ Already logged in to Linear!\n")
            return True
        
        # Need to log in
        print("\n" + "="*60)
        print("⚠️  MANUAL LOGIN REQUIRED FOR LINEAR")
        print("="*60)
        print("\nOptions:")
        print("1. Log in using Email/Password")
        print("2. Log in using Google (might still block - use Email instead)")
        print("3. Log in using other SSO options")
        print("\nRecommendation: Use Email/Password to avoid automation detection")
        print("\nOnce logged in and you see your Linear workspace,")
        print("press Enter here to continue...")
        print("="*60 + "\n")
        
        input()
        
        # Verify login
        try:
            time.sleep(2)
            current_url = page.url
            if "linear.app" in current_url and "/login" not in current_url:
                print("✅ Login successful!\n")
                return True
            else:
                print("❌ Still on login page. Please try again.\n")
                return False
        except:
            print("❌ Login verification failed\n")
            return False
    
    def capture_workflow(
        self, 
        task_description: str, 
        app_url: str, 
        requires_login: str = None,
        browser: BrowserManager = None,
        page = None
    ) -> str:
        """
        Main workflow capture logic
        """
        # Use provided browser/page or create new one
        close_browser = False
        if browser is None:
            browser = BrowserManager(headless=self.headless)
            page = browser.start()
            close_browser = True
        
        screenshot_capture = ScreenshotCapture()
        vision_navigator = VisionNavigator()
        
        session = WorkflowSession(task_description, app_url)
        
        try:
            # Navigate to starting point
            print(f"\n🚀 Starting workflow: {task_description}")
            
            # For Notion, we're already in the workspace after login, don't navigate away
            if 'notion' in app_url.lower():
                print(f"📍 Starting from current Notion workspace page\n")
                current_url = page.url
                session.app_url = current_url  # Update session with actual URL
            else:
                print(f"📍 URL: {app_url}\n")
                if page.url != app_url:
                    browser.navigate(app_url)
            
            browser.wait_for_stability()
            
            action_executor = ActionExecutor(page)
            
            step_number = 0
            consecutive_failures = 0
            last_action = None
            
            while step_number < self.max_steps:
                step_number += 1
                
                # Detect UI changes
                ui_state = session.detect_ui_change(page)
                active_elements = [k for k, v in ui_state.items() if v]
                
                if active_elements:
                    step_name = f"step_{step_number}_with_{','.join(active_elements)}"
                    print(f"🎯 Detected UI elements: {', '.join(active_elements)}")
                else:
                    step_name = f"step_{step_number}"
                
                print(f"📸 Step {step_number}: Capturing screenshot...")
                
                # Capture current state
                screenshot_path, screenshot_b64 = screenshot_capture.capture(
                    page, step_name, session.workflow_id
                )
                
                # Analyze and decide next action
                print(f"🤔 Analyzing with Claude Vision...")
                decision = vision_navigator.analyze_and_decide(
                    task_description=task_description,
                    current_step=step_name,
                    screenshot_base64=screenshot_b64,
                    previous_actions=session.actions_taken,
                    ui_state=ui_state
                )
                
                print(f"💡 Decision: {decision['action']} - {decision['reasoning']}")
                
                # Check if done
                if decision['action'] == 'done':
                    session.add_step(
                        step_number, step_name, screenshot_path,
                        decision, True, "Workflow completed"
                    )
                    break
                
                # Check if repeating same failed action
                current_action_sig = f"{decision['action']}:{decision['selector']}"
                if current_action_sig == last_action:
                    consecutive_failures += 1
                    if consecutive_failures >= 3:
                        print(f"⚠️  Same action failed 3 times, inserting wait step...")
                        decision = {
                            'action': 'wait',
                            'selector': '',
                            'value': '',
                            'reasoning': 'Waiting for UI to settle after repeated failures'
                        }
                        consecutive_failures = 0
                else:
                    consecutive_failures = 0
                
                last_action = current_action_sig
                
                # Execute action
                print(f"⚡ Executing: {decision['action']} on {decision['selector']}")
                success, message = action_executor.execute(decision)
                
                print(f"{'✅' if success else '❌'} {message}\n")
                
                # Record step
                session.add_step(
                    step_number, step_name, screenshot_path,
                    decision, success, message
                )
                
                if not success:
                    print(f"⚠️  Action failed, but continuing...")
                else:
                    # If action succeeded, give extra time for UI to update
                    if decision['action'] in ['click', 'press']:
                        print(f"⏱️  Waiting for UI to update after {decision['action']}...")
                        time.sleep(2)  # Extra wait after clicks/presses
                
                # Brief pause between steps
                browser.wait_for_stability(timeout=1500)
            
            if step_number >= self.max_steps:
                print(f"⚠️  Reached maximum steps ({self.max_steps})")
            
            # Save session
            session_file = session.save()
            session.print_summary()
            
            return session_file
        
        finally:
            # Only close if we created the browser
            if close_browser:
                browser.close()

def main():
    """Run example workflows"""
    system = WorkflowCaptureSystem(headless=False)
    
    # Test cases organized by app
    test_cases = {
        'todomvc': [
            {
                "task": "Add a todo item 'Buy groceries'",
                "url": "https://todomvc.com/examples/react/dist/",
            },
        ],
        'linear': [
            {
                "task": "Create a new issue with title 'Fix navigation bug'",
                "url": "https://linear.app",
            },
            {
                "task": "View all issues and filter by 'In Progress'",
                "url": "https://linear.app",
            },
        ],
        'notion': [
            {
                "task": "Create a new page called 'Meeting Notes'",
                "url": "https://www.notion.so",
            },
            {
                "task": "Add a heading and some text to the page",
                "url": "https://www.notion.so",
            },
        ]
    }
    
    # Choose which app to test
    print("\n" + "="*60)
    print("Available test apps:")
    print("1. todomvc (no login required)")
    print("2. linear (requires login once)")
    print("3. notion (requires login once)")
    print("="*60)
    
    choice = input("\nEnter number (1-3) or 'all': ").strip()
    
    if choice == '1':
        apps_to_test = ['todomvc']
    elif choice == '2':
        apps_to_test = ['linear']
    elif choice == '3':
        apps_to_test = ['notion']
    elif choice == 'all':
        apps_to_test = ['todomvc', 'linear', 'notion']
    else:
        print("Invalid choice, running todomvc only")
        apps_to_test = ['todomvc']
    
    # Run tests for each app
    for app in apps_to_test:
        tests = test_cases.get(app, [])
        if not tests:
            continue
        
        print(f"\n{'='*80}")
        print(f"TESTING: {app.upper()}")
        print(f"{'='*80}\n")
        
        # For apps requiring login, use persistent session
        if app in ['linear', 'notion']:
            browser, page = system.setup_authenticated_session(app)
            
            # Do login once
            if app == 'linear':
                if not system.login_linear(page):
                    print(f"❌ Failed to login to {app}, skipping...\n")
                    browser.close()
                    continue
            elif app == 'notion':
                if not system.login_notion(page):
                    print(f"❌ Failed to login to {app}, skipping...\n")
                    browser.close()
                    continue
            
            # Run all tests for this app with same browser session
            for i, test in enumerate(tests, 1):
                print(f"\n{'-'*60}")
                print(f"Test {i}/{len(tests)} for {app}")
                print(f"{'-'*60}\n")
                
                try:
                    session_file = system.capture_workflow(
                        task_description=test['task'],
                        app_url=test['url'],
                        browser=browser,
                        page=page
                    )
                    print(f"✅ Workflow saved to: {session_file}\n")
                except Exception as e:
                    print(f"❌ Error: {str(e)}\n")
                    import traceback
                    traceback.print_exc()
                
                if i < len(tests):
                    time.sleep(2)
            
            browser.close()
        
        else:
            # For apps without login (like todomvc), run normally
            for i, test in enumerate(tests, 1):
                print(f"\n{'-'*60}")
                print(f"Test {i}/{len(tests)} for {app}")
                print(f"{'-'*60}\n")
                
                try:
                    session_file = system.capture_workflow(
                        task_description=test['task'],
                        app_url=test['url']
                    )
                    print(f"✅ Workflow saved to: {session_file}\n")
                except Exception as e:
                    print(f"❌ Error: {str(e)}\n")
                    import traceback
                    traceback.print_exc()

if __name__ == "__main__":
    main()