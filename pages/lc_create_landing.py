from playwright.sync_api import Page

from pages.base_page import BasePage


class CreateLandingPage(BasePage):

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

        self.create_quiz_card = self.page.get_by_text("Create Quiz")

    def click_create_quiz(self):
        self.click(self.create_quiz_card)
