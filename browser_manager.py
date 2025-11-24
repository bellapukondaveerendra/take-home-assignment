# from playwright.sync_api import sync_playwright, Page, Browser
# from typing import Optional

# class BrowserManager:
#     def __init__(self, headless: bool = False):
#         self.headless = headless
#         self.playwright = None
#         self.browser: Optional[Browser] = None
#         self.page: Optional[Page] = None
#         self.context = None
    
#     def start(self) -> Page:
#         """Initialize browser and return page object"""
#         self.playwright = sync_playwright().start()
#         self.browser = self.playwright.chromium.launch(
#             headless=self.headless,
#             args=['--start-maximized']
#         )
#         self.context = self.browser.new_context(
#             viewport={'width': 1920, 'height': 1080},
#             user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
#         )
#         self.page = self.context.new_page()
        
#         # Set reasonable timeouts
#         self.page.set_default_timeout(30000)
        
#         return self.page
    
#     def navigate(self, url: str, wait_until: str = 'networkidle') -> None:
#         """Navigate to URL and wait for page to load"""
#         self.page.goto(url, wait_until=wait_until)
    
#     def wait_for_stability(self, timeout: int = 2000) -> None:
#         """Wait for page to be stable (no network activity)"""
#         try:
#             self.page.wait_for_load_state('networkidle', timeout=timeout)
#         except:
#             pass  # Continue even if timeout
    
#     def close(self) -> None:
#         """Clean shutdown of browser resources"""
#         if self.context:
#             self.context.close()
#         if self.browser:
#             self.browser.close()
#         if self.playwright:
#             self.playwright.stop()



from playwright.sync_api import sync_playwright, Page, Browser
from typing import Optional

class BrowserManager:
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.playwright = None
        self.browser: Optional[Browser] = None
        self.page: Optional[Page] = None
        self.context = None
    
    def start(self, use_persistent_context: bool = False, user_data_dir: str = "./browser_data") -> Page:
        """
        Initialize browser and return page object
        
        use_persistent_context: If True, uses a persistent browser profile (recommended for login)
        user_data_dir: Directory to store browser profile data
        """
        self.playwright = sync_playwright().start()
        
        if use_persistent_context:
            # Use persistent context - this maintains cookies/session across runs
            self.context = self.playwright.chromium.launch_persistent_context(
                user_data_dir=user_data_dir,
                headless=self.headless,
                viewport={'width': 1920, 'height': 1080},
                args=[
                    '--disable-blink-features=AutomationControlled',  # Hide automation
                    '--start-maximized'
                ],
                # Make it look like a real browser
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                ignore_default_args=['--enable-automation'],
                chromium_sandbox=False
            )
            self.page = self.context.pages[0] if self.context.pages else self.context.new_page()
        else:
            # Regular context (for simple apps that don't need login)
            self.browser = self.playwright.chromium.launch(
                headless=self.headless,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--start-maximized'
                ]
            )
            self.context = self.browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
            self.page = self.context.new_page()
        
        # Hide webdriver property
        self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {
                get: () => false
            });
        """)
        
        # Set reasonable timeouts
        self.page.set_default_timeout(30000)
        
        return self.page
    
    def navigate(self, url: str, wait_until: str = 'networkidle') -> None:
        """Navigate to URL and wait for page to load"""
        self.page.goto(url, wait_until=wait_until)
    
    def wait_for_stability(self, timeout: int = 2000) -> None:
        """Wait for page to be stable (no network activity)"""
        try:
            self.page.wait_for_load_state('networkidle', timeout=timeout)
        except:
            pass  # Continue even if timeout
    
    def close(self) -> None:
        """Clean shutdown of browser resources"""
        if self.context:
            self.context.close()
        if self.browser:
            self.browser.close()
        if self.playwright:
            self.playwright.stop()