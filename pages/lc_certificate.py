from playwright.sync_api import Page

from pages.base_page import BasePage


class CertificateConfig(BasePage):

    PROVIDE_CERTIFICATE = "certificate-provide-yes"
    NO_CERTIFICATE = "certificate-provide-no"

    NEXT_BUTTON = "setup-next"

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

    def select_provide_certificate(self):
        self.logger.info("Selecting Provide Certificate")
        btn = self.page.get_by_test_id(self.PROVIDE_CERTIFICATE)
        btn.wait_for(state="visible", timeout=10000)
        btn.click()

    def select_no_certificate(self):
        self.logger.info("Selecting No Certificate")
        btn = self.page.get_by_test_id(self.NO_CERTIFICATE)
        btn.wait_for(state="visible", timeout=10000)
        btn.click()

    def select_certificate_template(self, template_id: str):
        self.logger.info(f"Selecting Certificate Template: {template_id}")
        self.page.get_by_test_id(
            f"certificate-template-{template_id}"
        ).click()

    def click_next(self):
        self.logger.info("Clicking Next on Certificate step")
        btn = self.page.get_by_test_id(self.NEXT_BUTTON)
        btn.wait_for(state="visible", timeout=5000)
        btn.click()