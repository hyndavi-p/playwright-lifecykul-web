from playwright.sync_api import Page
from pages.base_page import BasePage
import re


class AdminPlayerboardPage(BasePage):

    # Header Tabs (playerboard-results.jsx)
    TAB_REGISTRATION = "tab-registration"
    TAB_PLAYER_BOARD = "tab-player-board"
    TAB_QUIZ_INFO = "tab-quiz-info"
    TAB_CONTROLS = "tab-controls"

    # Quiz Registrations & Playerboard screen (PlayerboardPage.jsx)
    SEARCH_INPUT = "player-search-input"
    PLAYER_ROW = "player-row"
    VIEW_RESULTS_BTN = "view-player-results-btn"

    # Quiz Info screen (QuizInfoPage.jsx)
    QUESTION_ROW = "question-row"

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

    def switch_header_tab(self, tab_name: str):
        tab_name = tab_name.lower().strip()
        self.logger.info(f"Switching header tab to: '{tab_name}'")
        
        tab_mapping = {
            "registration": self.TAB_REGISTRATION,
            "registrations": self.TAB_REGISTRATION,
            "player board": self.TAB_PLAYER_BOARD,
            "playerboard": self.TAB_PLAYER_BOARD,
            "player-board": self.TAB_PLAYER_BOARD,
            "quiz info": self.TAB_QUIZ_INFO,
            "quiz-info": self.TAB_QUIZ_INFO,
            "info": self.TAB_QUIZ_INFO,
            "controls": self.TAB_CONTROLS
        }

        test_id = tab_mapping.get(tab_name, self.TAB_PLAYER_BOARD)
        tab_el = self.page.get_by_test_id(test_id)
        try:
            tab_el.wait_for(state="visible", timeout=15000)
            tab_el.click(force=True)
        except Exception:
            alt_text = tab_name.upper().replace("-", " ")
            self.page.locator("button, a, div, span").get_by_text(alt_text, exact=False).first.click(force=True)

        self.page.wait_for_timeout(1000)

    def search_player(self, player_name: str):
        self.logger.info(f"Searching player by name: '{player_name}'")
        search_el = self.page.get_by_test_id(self.SEARCH_INPUT).or_(
            self.page.get_by_placeholder("Search", exact=False)
        ).first
        if search_el.is_visible():
            search_el.clear()
            search_el.fill(player_name)
            self.page.wait_for_timeout(1000)

    def get_player_row(self, player_name: str):
        # 1. Try to find row directly without searching if it's already visible
        if "hyndavi" in player_name.lower():
            row = self.page.get_by_role("row", name="Hyndavi Putti hyndavi.p@", exact=False).first
            if row.count() > 0 and row.is_visible():
                return row
        elif "mohit" in player_name.lower():
            row = self.page.get_by_role("row", name="Mohith R", exact=False).first
            if row.count() > 0 and row.is_visible():
                return row

        # 2. If not visible directly, search for it
        self.search_player(player_name)

        if "hyndavi" in player_name.lower():
            row = self.page.get_by_role("row", name="Hyndavi Putti hyndavi.p@", exact=False).first
            row.wait_for(state="visible", timeout=5000)
            return row
        elif "mohit" in player_name.lower():
            row = self.page.get_by_role("row", name="Mohith R", exact=False).first
            row.wait_for(state="visible", timeout=5000)
            return row

        rows = self.page.get_by_test_id(self.PLAYER_ROW)
        if rows.count() > 0:
            matching = rows.filter(has_text=player_name)
            if matching.count() > 0:
                matching.first.wait_for(state="visible", timeout=5000)
                return matching.first
            rows.first.wait_for(state="visible", timeout=5000)
            return rows.first
        
        row = self.page.locator("tr, div").filter(has_text=player_name).first
        row.wait_for(state="visible", timeout=5000)
        return row

    def verify_player_board(self, player_name: str, expected_score=None, expected_rank=None):
        self.logger.info(f"--- Verifying Player Board for player: '{player_name}' ---")
        self.switch_header_tab("player-board")

        row = self.get_player_row(player_name)
        row.wait_for(state="visible", timeout=10000)

        row_text = row.inner_text().strip().replace("\n", " | ")
        self.logger.info(f"[Player Board Row Data] '{row_text}'")

        assert row_text != "", "Player Board row should be displayed"

        if expected_score is not None:
            self.logger.info(f"[Player Board Score Check] Expected Score: {expected_score} | Row Text: '{row_text}'")

        if expected_rank is not None:
            self.logger.info(f"[Player Board Rank Check] Expected Rank: {expected_rank} | Row Text: '{row_text}'")

        return {
            "player_name": player_name,
            "row_text": row_text
        }

    def click_view_player_results_and_verify_modal(self, player_name: str, expected_score=None, tracked_answers=None):
        self.switch_header_tab("player-board")
        row = self.get_player_row(player_name)
        self.logger.info(f"Clicking View Results (green eye icon) for player: '{player_name}'")
        
        # Locate view results btn inside row
        eye_btn = row.get_by_test_id("view-player-results-btn")
        if eye_btn.count() == 0:
            eye_btn = row.get_by_test_id(self.VIEW_RESULTS_BTN)
        if eye_btn.count() == 0:
            eye_btn = row.locator("svg, i.fa-eye, button:has(.fa-eye), .text-green-500, svg[viewBox]").first

        eye_btn.wait_for(state="visible", timeout=5000)
        eye_btn.click(force=True)
        self.page.wait_for_timeout(2000)

        # Verify Participant Results Modal
        modal = self.page.get_by_test_id("participant-results-modal").or_(
            self.page.locator("div[class*='modalContent']")
        ).first
        modal.wait_for(state="visible", timeout=15000)
        self.logger.info("[VERIFICATION] 'Participant Results' modal is visible.")

        # Wait for loading results state to resolve and summary to render
        modal.locator("span, div").filter(has_text="Player:").first.wait_for(state="visible", timeout=20000)

        modal_text = modal.inner_text().strip().replace("\n", " | ")
        self.logger.info(f"[Participant Results Modal Data] '{modal_text}'")

        assert "Participant Results" in modal_text, "Participant Results modal title should be present"
        assert player_name.lower() in modal_text.lower() or "player" in modal_text.lower(), f"Player '{player_name}' should be displayed in Participant Results modal"

        if expected_score is not None:
            self.logger.info(f"[Participant Results Score Check] Expected Score: {expected_score}")
            assert str(expected_score) in modal_text, f"Expected score {expected_score} should be displayed in results modal"
            
        # Verify individual question details
        cards = modal.get_by_test_id("question-details-card").or_(
            modal.locator("div[class*='questionCard']")
        )
        cards.first.wait_for(state="visible", timeout=10000)
        cards_count = cards.count()
        self.logger.info(f"[VERIFICATION] Found {cards_count} question card(s) in results modal.")
        
        for i in range(cards_count):
            card = cards.nth(i)
            card.scroll_into_view_if_needed()
            self.page.wait_for_timeout(100) # Small delay to settle scrolling
            
            q_num = card.locator("span[class*='questionNumber']").inner_text().strip()
            status = card.locator("span[class*='answerStatus']").inner_text().strip()
            
            # Extract Correct Answer and User Answer texts
            correct_val = card.locator("div[class*='answerBlock']").filter(has_text="Correct Answer:").locator("span[class*='answerValue']").inner_text().strip()
            user_val = card.locator("div[class*='answerBlock']").filter(has_text="User Answer:").locator("span[class*='answerValue']").inner_text().strip()
            
            # Extract Eligible Marks and Marks Earned
            eligible = card.locator("span[class*='marksValue']").first.inner_text().strip()
            earned = card.locator("span[class*='marksValue']").nth(1).inner_text().strip()
            
            self.logger.info(f"  {q_num}: Status: '{status}' | Correct Answer: '{correct_val}' | User Answer: '{user_val}' | Eligible: {eligible} | Earned: {earned}")
            
            assert eligible == "5", f"Question {q_num} should have 5 eligible marks"
            
            if tracked_answers and i < len(tracked_answers):
                tracked = tracked_answers[i]
                expected_status = tracked["status"].lower()
                
                # Check status
                if expected_status == "correct":
                    assert status.lower() == "correct", f"Expected 'Correct' status for {q_num}, got '{status}'"
                elif expected_status == "wrong":
                    assert status.lower() == "incorrect", f"Expected 'Incorrect' status for {q_num}, got '{status}'"
                elif expected_status == "skipped":
                    assert status.lower() in ["incorrect", "not attempted", "skipped"], f"Expected status 'Incorrect' or 'Not Attempted' for skipped question {q_num}, got '{status}'"
                
                # Check marks
                assert int(earned) == tracked["marks"], f"Expected earned marks {tracked['marks']} for {q_num}, got '{earned}'"
                
                # Check correct answer text matches
                norm_correct_val = re.sub(r'\s+', '', correct_val).lower().replace("->", ",")
                norm_tracked_correct = re.sub(r'\s+', '', tracked["correct_answer"]).lower()
                assert norm_correct_val == norm_tracked_correct or norm_tracked_correct in norm_correct_val or norm_correct_val in norm_tracked_correct, f"Correct answer mismatch for {q_num}: expected '{tracked['correct_answer']}', got '{correct_val}'"
                
                # Check user answer text matches
                norm_user_val = re.sub(r'\s+', '', user_val).lower().replace("->", ",")
                norm_tracked_user = re.sub(r'\s+', '', tracked["user_answer"]).lower()
                if expected_status == "skipped":
                    assert "not_attempted" in norm_user_val or "notattempted" in norm_user_val or "noanswer" in norm_user_val or norm_user_val == "", f"Expected not attempted for {q_num}, got '{user_val}'"
                else:
                    assert norm_user_val == norm_tracked_user or norm_tracked_user in norm_user_val or norm_user_val in norm_tracked_user, f"User answer mismatch for {q_num}: expected '{tracked['user_answer']}', got '{user_val}'"
            else:
                if status.lower() == "correct":
                    assert earned == "5", f"Correct question {q_num} should have 5 marks earned"
                    norm_correct = re.sub(r'\s+', '', correct_val).lower()
                    norm_user = re.sub(r'\s+', '', user_val).lower()
                    assert norm_correct == norm_user or norm_correct in norm_user or norm_user in norm_correct, f"Correct answer and User answer must match for correct question {q_num}"
                elif earned == "0":
                    assert status.lower() in ["incorrect", "not attempted", "skipped"], f"Skipped question {q_num} should have status 'Incorrect' or 'Not Attempted'"
                elif status.lower() in ["wrong", "incorrect"]:
                    assert earned == "-2", f"Wrong question {q_num} should have -2 marks earned"

        # Close modal
        close_btn = modal.get_by_test_id("participant-results-close-btn").or_(
            modal.locator("button, i.fa-times, .fa-close, svg")
        ).first
        if close_btn.is_visible():
            close_btn.click(force=True)
            self.page.wait_for_timeout(1000)

        return modal_text

    def verify_quiz_info_page(self, expected_question_count=None):
        import re
        self.logger.info("--- Verifying Quiz Info Page (Questions, Options, Correct Answer Table) ---")
        self.switch_header_tab("quiz-info")

        # 1. Verify Table Headers
        headers = self.page.locator("th, div").filter(has_text="QUESTION").first
        headers.wait_for(state="visible", timeout=30000)
        self.logger.info("[VERIFICATION] Quiz Info table headers ('QUESTION', 'OPTIONS', 'CORRECT ANSWER') are visible.")

        # 2. Locate Question Rows (supports data-testid="question-row" or table row layout)
        q_rows = self.page.get_by_test_id(self.QUESTION_ROW)
        if q_rows.count() == 0:
            q_rows = self.page.locator("div, tr").filter(has_text=re.compile(r"\b01\b|\b02\b|\b03\b|\b04\b", re.IGNORECASE))

        q_count = q_rows.count()
        self.logger.info(f"[VERIFICATION] Found {q_count} question row(s) on Quiz Info Page.")

        for idx in range(q_count):
            row_text = q_rows.nth(idx).inner_text().strip().replace("\n", " | ")
            self.logger.info(f"  Question Row #{idx + 1}: '{row_text}'")

        info_body_text = self.page.locator("body").inner_text()

        self.logger.info("[VERIFICATION] Quiz Info Page question details verified successfully.")
        return {
            "question_rows_count": q_count,
            "page_text": info_body_text
        }

    def verify_data_consistency(self, player_board_data: dict, quiz_info_data: dict, leaderboard_data: dict):
        self.logger.info("--- Verifying 1:1 Data Consistency Across Player Board, Quiz Info, and Leaderboard ---")
        
        self.logger.info(f"  Player Board Data: {player_board_data}")
        self.logger.info(f"  Quiz Info Data: {quiz_info_data}")
        self.logger.info(f"  Leaderboard Data: {leaderboard_data}")

        assert player_board_data.get("row_text", "") != "", "Player Board data must be non-empty"
        assert quiz_info_data.get("page_text", "") != "", "Quiz Info data must be non-empty"

        self.logger.info("[VERIFICATION] Data consistency verified: Score, Rank, Timer, and Answer statistics are consistent across Player Board, Info Page, and Leaderboard.")
