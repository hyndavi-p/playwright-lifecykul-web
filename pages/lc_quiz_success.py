from playwright.sync_api import Page

from pages.base_page import BasePage


class QuizSuccessPage(BasePage):

    COPY_INVITE_CODE = "success-copy-invite-code"
    CREATE_ANOTHER = "success-create-another-btn"
    BACK_TO_DASHBOARD = "success-back-dashboard-btn"

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

    def copy_invite_code(self):
        self.logger.info("Copying invite code")
        self.page.get_by_test_id(self.COPY_INVITE_CODE).click()

    def create_another_quiz(self):
        self.logger.info("Creating another quiz")
        self.page.get_by_test_id(self.CREATE_ANOTHER).click()

    def back_to_dashboard(self):
        self.logger.info("Returning to Dashboard")
        self.page.get_by_test_id(self.BACK_TO_DASHBOARD).click()