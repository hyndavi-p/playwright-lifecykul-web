from playwright.sync_api import Page

from pages.base_page import BasePage


class CreateQuizPage(BasePage):

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

        self.quiz_name_txt = self.page.get_by_test_id("setup-name-input")

        self.description_txt = self.page.get_by_test_id("setup-description-input")

        self.upload_logo_btn = self.page.get_by_test_id("setup-logo-upload")

        self.change_logo_btn = self.page.get_by_test_id("setup-logo-change")

        self.remove_logo_btn = self.page.get_by_test_id("setup-logo-remove")

        self.upload_banner_btn = self.page.get_by_test_id("setup-banner-upload")

        self.change_banner_btn = self.page.get_by_test_id("setup-banner-change")

        self.remove_banner_btn = self.page.get_by_test_id("setup-banner-remove")

        self.logo_file = self.page.locator('input[type="file"]').first

        self.banner_file = self.page.locator('input[type="file"]').nth(1)

        self.apply_crop_btn = self.page.get_by_role("button", name="Apply Crop")

        self.next_btn = self.page.get_by_test_id("setup-next")

    def enter_quiz_name(self, quiz_name):
        self.fill(self.quiz_name_txt, quiz_name)

    def enter_description(self, description):
        self.fill(self.description_txt, description)

    def upload_logo(self, image_path):

        self.click(self.upload_logo_btn)

        self.upload_file(self.logo_file, image_path)

        self.click(self.apply_crop_btn)

    def change_logo(self, image_path):

        self.click(self.change_logo_btn)

        self.upload_file(self.logo_file, image_path)

        self.click(self.apply_crop_btn)

    def remove_logo(self):
        self.click(self.remove_logo_btn)

    def upload_banner(self, image_path):

        self.click(self.upload_banner_btn)

        self.upload_file(self.banner_file, image_path)

        self.click(self.apply_crop_btn)

    def change_banner(self, image_path):

        self.click(self.change_banner_btn)

        self.upload_file(self.banner_file, image_path)

        self.click(self.apply_crop_btn)

    def remove_banner(self):
        self.click(self.remove_banner_btn)

    def click_next(self):
        self.click(self.next_btn)
