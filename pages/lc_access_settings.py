from playwright.sync_api import Page

from pages.base_page import BasePage


class AccessSettings(BasePage):

    ACCESS_OPTIONS = {
        "invite": "player-card-invite-via-code",
        "invite via code": "player-card-invite-via-code",
        "code": "player-card-invite-via-code",

        "pool": "player-card-pick-player-pool",
        "player pool": "player-card-pick-player-pool",
        "pick from player pool": "player-card-pick-player-pool",

        "manual": "player-card-add-manually",
        "add manually": "player-card-add-manually",

        "unrestricted": "player-card-unrestricted-access",
        "unrestricted access": "player-card-unrestricted-access",
        "provide unrestricted access": "player-card-unrestricted-access",
    }

    NEXT_BUTTON = "setup-next"

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

    def select_access_option(self, option: str):
        option = option.lower().strip()

        if option not in self.ACCESS_OPTIONS:
            raise ValueError(f"Unsupported access option: {option}")

        self.logger.info(f"Selecting access option: {option}")

        self.page.get_by_test_id(
            self.ACCESS_OPTIONS[option]
        ).click()

    def click_next(self):
        self.logger.info("Clicking Next")
        self.page.get_by_test_id(self.NEXT_BUTTON).click()

    def configure_access(self, option: str):
        self.select_access_option(option)
        self.click_next()