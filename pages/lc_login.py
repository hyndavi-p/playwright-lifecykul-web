from playwright.sync_api import Page

from pages.base_page import BasePage

from config import LOGIN_METHOD, USER_EMAIL, USER_PASSWORD, BASE_URL


class LoginPage(BasePage):

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

        self.login_link = self.page.get_by_role("link", name="Login / Signup")
        self.email_txt = self.page.get_by_role("textbox", name="Enter here")
        self.password_txt = self.page.get_by_role("textbox", name="Enter your password")
        self.signin_btn = self.page.get_by_role("button", name="Sign In")

    def open(self):
        
        self.page.goto(BASE_URL)

    def login(self, email, password):

        self.click(self.login_link)
        self.fill(self.email_txt, email)
        self.fill(self.password_txt, password)
        self.click(self.signin_btn)

    def login_with_config(self):
        self.logger.info(f"Logging in via method: {LOGIN_METHOD}")
        self.click(self.login_link)
        self.fill(self.email_txt, USER_EMAIL)
        
        if LOGIN_METHOD.lower() == "password":
            self.fill(self.password_txt, USER_PASSWORD)
            self.click(self.signin_btn)
        else:
            # OTP login: Click the OTP dispatch button
            self.click(self.page.get_by_role("button", name="Send OTP to Email"))

    def enter_otp(self, otp_code):
        self.logger.info(f"Entering OTP code: {otp_code}")
        
        # Click the first digit box as requested
        first_otp_input = self.page.locator("#otp-0")
        first_otp_input.click()
        
        # Fill each digit
        for idx, digit in enumerate(otp_code):
            self.page.locator(f"#otp-{idx}").fill(digit)

        # Click the Verify & Sign In button
        self.click(self.page.get_by_role("button", name="Verify & Sign In"))
