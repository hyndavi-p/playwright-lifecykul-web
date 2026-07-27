from playwright.sync_api import Page

from pages.base_page import BasePage


class QuizPublishPage(BasePage):

    CANCEL_BUTTON = "publish-cancel-btn"
    UPDATE_BUTTON = "publish-update-btn"
    BACK_TO_DASHBOARD = "publish-back-dashboard-btn"
    SAVE_AS_DRAFT = "publish-draft-btn"
    PAYMENT_BUTTON = "publish-pay-btn"
    PUBLISH_QUIZ = "publish-quiz-btn"

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

    def click_cancel(self):
        self.logger.info("Clicking Cancel")
        self.page.get_by_test_id(self.CANCEL_BUTTON).click()

    def click_update(self):
        self.logger.info("Clicking Update")
        self.page.get_by_test_id(self.UPDATE_BUTTON).click()

    def click_back_to_dashboard(self):
        self.logger.info("Navigating back to Dashboard")
        self.page.get_by_test_id(self.BACK_TO_DASHBOARD).click()

    def save_as_draft(self):
        self.logger.info("Saving quiz as Draft")
        self.page.get_by_test_id(self.SAVE_AS_DRAFT).click()

    def proceed_to_payment(self):
        self.logger.info("Proceeding to Payment")
        self.page.get_by_test_id(self.PAYMENT_BUTTON).click()

    def publish_quiz(self):
        self.logger.info("Publishing Quiz")
        self.page.get_by_test_id(self.PUBLISH_QUIZ).click()