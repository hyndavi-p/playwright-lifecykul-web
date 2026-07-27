from playwright.sync_api import Page

from pages.base_page import BasePage


class HomePage(BasePage):

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

        self.my_leagues_link = self.page.get_by_text("My Leagues")
        self.profile_icon = self.page.get_by_text("MR").first
        self.logout_btn = self.page.get_by_text("Logout")

    def open_my_leagues(self):
        self.click(self.my_leagues_link)

    def logout(self):
        self.click(self.profile_icon)

        self.click(self.logout_btn)
