from playwright.sync_api import Page

from pages.base_page import BasePage


class InviteConfig(BasePage):

    SUBJECT_INPUT = "invite-subject-input"
    MESSAGE_TEXTAREA = "invite-message-textarea"

    EMAIL_INPUT = "invite-email-input"
    ADD_EMAIL_BUTTON = "invite-email-add-btn"

    AUTO_SEND_TOGGLE = "invite-auto-send-toggle"
    REMINDERS_TOGGLE = "invite-reminders-toggle"
    REMINDER_MINUTES_INPUT = "invite-reminder-minutes-input"

    NEXT_BUTTON = "setup-next"

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

    def enter_subject(self, subject: str):
        self.logger.info("Entering invitation subject")
        self.page.get_by_test_id(self.SUBJECT_INPUT).fill(subject)

    def enter_message(self, message: str):
        self.logger.info("Entering invitation message")
        self.page.get_by_test_id(self.MESSAGE_TEXTAREA).fill(message)

    def enter_email(self, email: str):
        self.logger.info(f"Entering recipient email: {email}")
        self.page.get_by_test_id(self.EMAIL_INPUT).fill(email)

    def add_email(self):
        self.logger.info("Adding recipient email")
        self.page.get_by_test_id(self.ADD_EMAIL_BUTTON).click()

    def remove_email(self, email: str):
        self.logger.info(f"Removing recipient email: {email}")
        self.page.get_by_test_id(
            f"invite-email-remove-{email}"
        ).click()

    def toggle_auto_send(self):
        self.logger.info("Toggling Auto Send")
        self.page.get_by_test_id(self.AUTO_SEND_TOGGLE).click()

    def toggle_reminders(self):
        self.logger.info("Toggling Send Reminders")
        self.page.get_by_test_id(self.REMINDERS_TOGGLE).click()

    def enter_reminder_minutes(self, minutes: int):
        self.logger.info(f"Setting reminder to {minutes} minutes")
        self.page.get_by_test_id(
            self.REMINDER_MINUTES_INPUT
        ).fill(str(minutes))

    def click_next(self):
        self.logger.info("Clicking Next on Invite step")
        btn = self.page.get_by_test_id(self.NEXT_BUTTON)
        btn.wait_for(state="visible", timeout=5000)
        btn.click()
        # Wait for navigation to certificate or preview step
        try:
            self.page.wait_for_url("**/certificate", timeout=5000)
        except Exception:
            # Retry click if navigation hasn't occurred yet
            if "invite" in self.page.url:
                self.logger.info("Retrying Next click on Invite step...")
                btn.click()
                self.page.wait_for_url("**/certificate", timeout=5000)