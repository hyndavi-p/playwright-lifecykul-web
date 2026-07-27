from playwright.sync_api import Page

from pages.base_page import BasePage


class GameSetupPage(BasePage):

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

        # =====================================================
        # Game Mode
        # =====================================================

        self.independent_btn = self.page.get_by_test_id("game-mode-independent")

        self.townhall_btn = self.page.get_by_test_id("game-mode-townhall")

        # =====================================================
        # Scoring
        # =====================================================

        self.correct_marks_txt = self.page.get_by_test_id("correct-answer-input")

        self.correct_up_btn = self.page.get_by_test_id("correct-answer-increase")

        self.correct_down_btn = self.page.get_by_test_id("correct-answer-decrease")

        self.wrong_marks_txt = self.page.get_by_test_id("wrong-answer-input")

        self.wrong_up_btn = self.page.get_by_test_id("wrong-answer-increase")

        self.wrong_down_btn = self.page.get_by_test_id("wrong-answer-decrease")

        # =====================================================
        # Question Settings
        # =====================================================

        self.shuffle_toggle = self.page.get_by_test_id("shuffle-toggle")

        # =====================================================
        # Question Time
        # =====================================================

        self.question_minutes = self.page.get_by_test_id("question-minutes")

        self.question_seconds = self.page.get_by_test_id("question-seconds")

        self.question_minutes_up = self.page.get_by_test_id("question-minutes-up")

        self.question_minutes_down = self.page.get_by_test_id("question-minutes-down")

        self.question_seconds_up = self.page.get_by_test_id("question-seconds-up")

        self.question_seconds_down = self.page.get_by_test_id("question-seconds-down")

        self.question_toggle = self.page.get_by_test_id("question-time-toggle")

        # =====================================================
        # Overall Round Time
        # =====================================================

        self.overall_minutes = self.page.get_by_test_id("overall-minutes")

        self.overall_seconds = self.page.get_by_test_id("overall-seconds")

        self.overall_minutes_up = self.page.get_by_test_id("overall-minutes-up")

        self.overall_minutes_down = self.page.get_by_test_id("overall-minutes-down")

        self.overall_seconds_up = self.page.get_by_test_id("overall-seconds-up")

        self.overall_seconds_down = self.page.get_by_test_id("overall-seconds-down")

        self.overall_toggle = self.page.get_by_test_id("overall-time-toggle")

        # =====================================================
        # Navigation
        # =====================================================

        self.next_btn = self.page.get_by_test_id("setup-next")

        self.back_btn = self.page.get_by_test_id("setup-back")

    # =====================================================
    # Game Mode
    # =====================================================

    def select_independent(self):
        self.click(self.independent_btn)

    def select_townhall(self):
        self.click(self.townhall_btn)

    # =====================================================
    # Scoring
    # =====================================================

    def set_correct_marks(self, marks):
        self.clear(self.correct_marks_txt)
        self.fill(self.correct_marks_txt, str(marks))

    def increase_correct_marks(self):
        self.click(self.correct_up_btn)

    def decrease_correct_marks(self):
        self.click(self.correct_down_btn)

    def set_wrong_marks(self, marks):
        self.clear(self.wrong_marks_txt)
        self.fill(self.wrong_marks_txt, str(marks))

    def increase_wrong_marks(self):
        self.click(self.wrong_up_btn)

    def decrease_wrong_marks(self):
        self.click(self.wrong_down_btn)

    def configure_scoring(self, correct_marks=None, wrong_marks=None):
        from config import DEFAULT_CORRECT_MARKS, DEFAULT_WRONG_MARKS
        if correct_marks is None:
            correct_marks = DEFAULT_CORRECT_MARKS
        if wrong_marks is None:
            wrong_marks = DEFAULT_WRONG_MARKS

        self.logger.info(f"Configuring scoring: Correct = +{correct_marks}, Wrong = -{wrong_marks}")
        self.set_correct_marks(correct_marks)
        self.set_wrong_marks(wrong_marks)

    # =====================================================
    # Shuffle
    # =====================================================

    def is_shuffle_enabled(self) -> bool:
        class_attr = self.shuffle_toggle.get_attribute("class") or ""
        return "active" in class_attr

    def enable_shuffle(self):
        if not self.is_shuffle_enabled():
            self.click(self.shuffle_toggle)

    def disable_shuffle(self):
        if self.is_shuffle_enabled():
            self.click(self.shuffle_toggle)

    # =====================================================
    # Question Time
    # =====================================================

    def is_question_timer_enabled(self) -> bool:
        class_attr = self.question_toggle.get_attribute("class") or ""
        return "active" in class_attr

    def enable_question_timer(self):
        if not self.is_question_timer_enabled():
            self.click(self.question_toggle)

    def disable_question_timer(self):
        if self.is_question_timer_enabled():
            self.click(self.question_toggle)

    def set_question_time(self, minutes, seconds):
        self.enable_question_timer()
        self.clear(self.question_minutes)
        self.fill(self.question_minutes, f"{minutes:02}")

        self.clear(self.question_seconds)
        self.fill(self.question_seconds, f"{seconds:02}")

    def increase_question_minutes(self):
        self.click(self.question_minutes_up)

    def decrease_question_minutes(self):
        self.click(self.question_minutes_down)

    def increase_question_seconds(self):
        self.click(self.question_seconds_up)

    def decrease_question_seconds(self):
        self.click(self.question_seconds_down)

    # =====================================================
    # Overall Time
    # =====================================================

    def is_overall_timer_enabled(self) -> bool:
        class_attr = self.overall_toggle.get_attribute("class") or ""
        return "active" in class_attr

    def enable_overall_timer(self):
        if not self.is_overall_timer_enabled():
            self.click(self.overall_toggle)

    def disable_overall_timer(self):
        if self.is_overall_timer_enabled():
            self.click(self.overall_toggle)

    def set_overall_time(self, minutes, seconds):
        self.enable_overall_timer()
        self.clear(self.overall_minutes)
        self.fill(self.overall_minutes, f"{minutes:02}")

        self.clear(self.overall_seconds)
        self.fill(self.overall_seconds, f"{seconds:02}")

    def increase_overall_minutes(self):
        self.click(self.overall_minutes_up)

    def decrease_overall_minutes(self):
        self.click(self.overall_minutes_down)

    def increase_overall_seconds(self):
        self.click(self.overall_seconds_up)

    def decrease_overall_seconds(self):
        self.click(self.overall_seconds_down)

    # =====================================================
    # Navigation
    # =====================================================

    def click_next(self):
        self.click(self.next_btn)

    def click_back(self):
        self.click(self.back_btn)
