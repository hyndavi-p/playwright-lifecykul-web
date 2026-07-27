import os
import logging
from playwright.sync_api import sync_playwright
from pages.lc_login import LoginPage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("SessionSaver")

def run():
    print("Launching browser for authentication...")
    with sync_playwright() as p:
        # Launch browser in headed mode so you can interact with it
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        login = LoginPage(page, logger)
        
        # 1. Navigate to the login page using the LoginPage class
        print("Navigating to login page...")
        login.open()
        
        # 2. Enter credentials using centralized login config
        print("Submitting login form...")
        login.login_with_config()
        
        # 3. Detect if OTP is required or if it navigates directly
        try:
            # Wait up to 10 seconds to see if we land directly on Dashboard
            page.get_by_text("My Leagues").wait_for(state="visible", timeout=10000)
            print("Logged in directly (no OTP prompt shown).")
        except Exception:
            # If dashboard didn't appear, ask for OTP in the terminal
            print("\n-----------------------------------------------------")
            print("OTP verification screen detected.")
            print("Please check your email/device for the code.")
            print("-----------------------------------------------------\n")
            
            otp_code = input("Enter OTP code: ")
            
            # Fill the OTP using centralized method
            login.enter_otp(otp_code)
            
            # Wait up to 1 minute for you to complete any manual validation steps
            print("Waiting for login completion...")
            page.get_by_text("My Leagues").wait_for(state="visible", timeout=60000)
            
        # 4. Save storage state
        os.makedirs("reports/latest", exist_ok=True)
        state_file = "reports/latest/auth_state.json"
        context.storage_state(path=state_file)
        print(f"\nSuccess! Session saved to: {os.path.abspath(state_file)}")
        print("You can now run your test suite without logging in again.")
        
        browser.close()

if __name__ == "__main__":
    run()
