from playwright.sync_api import Page
from pages.base_page import BasePage
from config import BASE_URL

class GamesPage(BasePage):
    def __init__(self, page: Page, logger):
        super().__init__(page, logger)
        
        # Games Dashboard Locators
        self.create_tournament_btn = self.page.get_by_test_id("create-tournament-btn")
        self.join_code_input = self.page.get_by_test_id("join-code-input")
        self.join_code_btn = self.page.get_by_test_id("join-code-btn")
        self.view_all_leagues_btn = self.page.get_by_test_id("view-all-leagues-btn")
        self.quiz_leagues_card = self.page.get_by_test_id("quiz-leagues-card")
        self.quizzes_module_card = self.page.get_by_test_id("quizzes-module-card")
        
        # Quiz Leagues Page Locators
        self.search_leagues_input = self.page.get_by_test_id("search-leagues-input")
        self.league_cards = self.page.locator("[data-testid='league-card']")
        self.quiz_cards = self.page.locator("[data-testid='quiz-card']")

    def open_games_dashboard(self):
        self.logger.info("Opening Games Dashboard")
        self.page.goto(f"{BASE_URL.rstrip('/')}/landing/games")
        self.page.wait_for_load_state("networkidle")

    def open_quiz_leagues(self):
        self.logger.info("Opening Quiz Leagues directly")
        self.page.goto(f"{BASE_URL.rstrip('/')}/landing/games/quiz-leagues")
        self.page.wait_for_load_state("networkidle")

    def click_quiz_leagues_module(self):
        self.logger.info("Clicking Quiz Leagues Module")
        self.click(self.quiz_leagues_card)

    def select_league(self, league_name):
        self.logger.info(f"Selecting league: {league_name}")
        # Wait for league cards to load
        self.page.locator("[data-testid='league-card']").first.wait_for(state="visible", timeout=10000)
        card = self.league_cards.filter(has_text=league_name).first
        self.click(card)

    def select_quiz(self, quiz_name):
        self.logger.info(f"Selecting quiz card: {quiz_name}")
        # Wait for quiz cards to load
        self.page.locator("[data-testid='quiz-card']").first.wait_for(state="visible", timeout=10000)
        card = self.quiz_cards.filter(has_text=quiz_name).first
        self.click(card)
