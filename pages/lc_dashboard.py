from playwright.sync_api import Page
from pages.base_page import BasePage


class DashboardPage(BasePage):

    STATUS_TABS = {
        "all": "tab-all",
        "live": "tab-live",
        "upcoming": "tab-upcoming",
        "completed": "tab-completed"
    }

    QUIZ_CARD = "quiz-card"
    ACTIVATE_BTN = "activate-quiz-btn"
    DEACTIVATE_BTN = "deactivate-quiz-btn"
    EDIT_BTN = "edit-quiz-btn"

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)
        self.create_btn = self.page.get_by_role("button", name="Create Create")

    def open_landing_dashboard(self):
        from config import BASE_URL
        landing_url = f"{BASE_URL.rstrip('/')}/admin/tournament-result"
        self.logger.info(f"Navigating to Admin Landing Dashboard: {landing_url}")
        try:
            self.page.goto(landing_url)
        except Exception:
            self.page.goto("/admin/tournament-result")
        self.page.wait_for_timeout(2000)

    def open_quiz_list(self):
        from config import BASE_URL
        target_url = f"{BASE_URL.rstrip('/')}/admin/quiz-list"
        self.logger.info(f"Navigating from landing dashboard to Admin Quiz List: {target_url}")
        try:
            self.page.goto(target_url)
        except Exception:
            self.page.goto("/admin/quiz-list")
        self.page.wait_for_timeout(2000)

        # Click Quiz tab pill if available
        quiz_pill = self.page.locator("button, div").filter(has_text="Quiz").first
        if quiz_pill.is_visible():
            try:
                quiz_pill.click(force=True)
                self.page.wait_for_timeout(1000)
            except Exception:
                pass

    def click_create(self):
        self.logger.info("Clicking Create button on Dashboard")
        self.click(self.create_btn)

    def switch_tab(self, status: str):
        status = status.lower().strip()
        if status in self.STATUS_TABS:
            test_id = self.STATUS_TABS[status]
            self.logger.info(f"Switching Dashboard tab to '{status}' (data-testid='{test_id}')")
            tab_el = self.page.get_by_test_id(test_id)
            if tab_el.is_visible(timeout=3000):
                tab_el.click(force=True)
            else:
                self.page.get_by_text(status, exact=False).first.click(force=True)

    def get_quiz_card(self, quiz_name: str):
        self.logger.info(f"Locating quiz card with name: '{quiz_name}'")
        card = self.page.get_by_test_id(self.QUIZ_CARD).filter(
            has=self.page.locator("h1, h2, h3, h4, h5, h6, span, div").get_by_text(quiz_name, exact=True)
        ).first
        return card

    def open_quiz_playerboard(self, quiz_name: str):
        self.logger.info(f"Opening Playerboard from card for quiz: '{quiz_name}'")
        card = self.get_quiz_card(quiz_name)
        card.wait_for(state="visible", timeout=10000)

        # Click quiz name title or card element
        title_link = card.locator("h1, h2, h3, h4, h5, h6, a, span, p").filter(has_text=quiz_name).first
        if title_link.is_visible():
            title_link.click(force=True)
        else:
            card.click(force=True)

        self.page.wait_for_timeout(2000)

    def toggle_activate_deactivate(self, quiz_name: str, action="activate"):
        card = self.get_quiz_card(quiz_name)
        action_tid = self.ACTIVATE_BTN if action.lower() == "activate" else self.DEACTIVATE_BTN
        self.logger.info(f"Toggling {action} for quiz '{quiz_name}' (data-testid='{action_tid}')")
        btn = card.get_by_test_id(action_tid)
        if btn.is_visible(timeout=3000):
            btn.click(force=True)
        else:
            alt_btn = card.locator("button").filter(has_text=action).first
            if alt_btn.is_visible():
                alt_btn.click(force=True)
