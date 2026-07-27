from playwright.sync_api import Page

from pages.base_page import BasePage


class TopicSelectionPage(BasePage):

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

        self.suggest_topic_txt = self.page.get_by_test_id("suggest-topic-input")

        self.submit_btn = self.page.get_by_test_id("suggest-topic-submit")

        self.create_channel_yes_btn = self.page.get_by_test_id("create-channel-yes")

        self.next_btn = self.page.get_by_test_id("setup-next")

        self.back_btn = self.page.get_by_test_id("setup-back")

    def select_topic(self, topic_name):

        topic = self.page.locator(
            f'[data-testid^="topic-card-{topic_name.lower().replace(" ", "-")}"]'
        ).first

        self.click(topic)

    def suggest_topic(self, topic):

        self.fill(self.suggest_topic_txt, topic)

        self.click(self.submit_btn)

    def remove_suggested_topic(self, topic_name):

        self.click(
            self.page.get_by_test_id(
                f"suggested-topic-remove-{topic_name.lower().replace(' ', '-')}"
            )
        )

    def click_create_channel_yes(self):

        self.click(self.create_channel_yes_btn)

    def click_next(self):

        self.click(self.next_btn)

    def click_back(self):

        self.click(self.back_btn)
