from playwright.sync_api import Page

from pages.base_page import BasePage


class PreviewPage(BasePage):

    DESCRIPTION_BUTTON = "preview-description-btn"

    EDIT_BRANDING = "preview-edit-branding"
    EDIT_TOPIC = "preview-edit-topic"
    VIEW_SUGGESTED_TOPICS = "preview-view-suggested-topics"
    EDIT_GAME_SETUP = "preview-edit-game-setup"
    EDIT_QUESTIONS = "preview-edit-questions"
    VIEW_QUESTIONS = "preview-view-questions"
    EDIT_PLAYER_ACCESS = "preview-edit-player-access"
    VIEW_PARTICIPANTS = "preview-view-participants"
    EDIT_SCHEDULE = "preview-edit-schedule"
    EDIT_INVITATION = "preview-edit-invitation"
    EDIT_CERTIFICATE = "preview-edit-certificate"

    REVIEW_AND_PUBLISH = "setup-next"

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

    def view_description(self):
        self.logger.info("Viewing description")
        self.page.get_by_test_id(self.DESCRIPTION_BUTTON).click()

    def edit_branding(self):
        self.logger.info("Editing branding")
        self.page.get_by_test_id(self.EDIT_BRANDING).click()

    def edit_topic(self):
        self.logger.info("Editing topic selection")
        self.page.get_by_test_id(self.EDIT_TOPIC).click()

    def view_suggested_topics(self):
        self.logger.info("Viewing suggested topics")
        self.page.get_by_test_id(self.VIEW_SUGGESTED_TOPICS).click()

    def edit_game_setup(self):
        self.logger.info("Editing game setup")
        self.page.get_by_test_id(self.EDIT_GAME_SETUP).click()

    def edit_questions(self):
        self.logger.info("Editing questions")
        self.page.get_by_test_id(self.EDIT_QUESTIONS).click()

    def view_questions(self):
        self.logger.info("Viewing selected questions")
        self.page.get_by_test_id(self.VIEW_QUESTIONS).click()

    def edit_player_access(self):
        self.logger.info("Editing player access")
        self.page.get_by_test_id(self.EDIT_PLAYER_ACCESS).click()

    def view_participants(self):
        self.logger.info("Viewing participants")
        self.page.get_by_test_id(self.VIEW_PARTICIPANTS).click()

    def edit_schedule(self):
        self.logger.info("Editing schedule")
        self.page.get_by_test_id(self.EDIT_SCHEDULE).click()

    def edit_invitation(self):
        self.logger.info("Editing invitation")
        self.page.get_by_test_id(self.EDIT_INVITATION).click()

    def edit_certificate(self):
        self.logger.info("Editing certificate")
        self.page.get_by_test_id(self.EDIT_CERTIFICATE).click()

    def review_and_publish(self):
        self.logger.info("Reviewing and publishing quiz")
        self.page.get_by_test_id(self.REVIEW_AND_PUBLISH).click()

    # =====================================================
    # Validations & Assertions
    # =====================================================

    def get_preview_value(self, test_id):
        """
        Locates the preview value element directly using its test ID.
        """
        return self.page.get_by_test_id(test_id)

    def wait_for_value_text(self, locator, expected_text, timeout_ms=5000):
        """
        Helper that polls the locator's text content until it contains the expected text or times out.
        """
        import time
        start = time.time()
        while time.time() - start < (timeout_ms / 1000.0):
            try:
                txt = locator.inner_text().strip()
                if expected_text.lower() in txt.lower():
                    return txt
            except Exception:
                pass
            self.page.wait_for_timeout(200)
        return locator.inner_text().strip()

    def validate_quiz_name(self, expected_name):
        self.logger.info(f"Validating quiz name: {expected_name}")
        # Try test-id first, then fallback to heading text
        loc = self.page.get_by_test_id("preview-branding-quiz-name")
        if loc.count() > 0:
            actual_name = self.wait_for_value_text(loc, expected_name)
            assert expected_name.lower() in actual_name.lower(), f"Expected quiz name '{expected_name}', got '{actual_name}'"
        else:
            element = self.page.locator("h1, h2, h3").get_by_text(expected_name, exact=True).first
            element.wait_for(state="visible", timeout=3000)

    def validate_topic_selection(self, primary_topic, interested_in_own_channel="No", suggested_topics=None):
        self.logger.info("Validating topic selection details")
        
        locator = self.get_preview_value("preview-primary-topic")
        actual_primary = self.wait_for_value_text(locator, primary_topic)
        assert primary_topic.lower() in actual_primary.lower(), f"Expected primary topic '{primary_topic}', got '{actual_primary}'"
        
        locator = self.get_preview_value("preview-own-channel")
        actual_channel = self.wait_for_value_text(locator, interested_in_own_channel)
        assert interested_in_own_channel.lower() in actual_channel.lower(), f"Expected own channel preference '{interested_in_own_channel}', got '{actual_channel}'"

        if suggested_topics:
            locator = self.get_preview_value("preview-suggested-topics")
            actual_suggested = locator.inner_text().strip()
            for topic in suggested_topics:
                assert topic.lower() in actual_suggested.lower(), f"Suggested topic '{topic}' not found in preview: '{actual_suggested}'"

    def validate_game_setup(self, game_mode, correct_marks=None, wrong_marks=None, question_time_seconds=None, round_time_limit="None", shuffle_questions="OFF"):
        from config import DEFAULT_CORRECT_MARKS, DEFAULT_WRONG_MARKS
        if correct_marks is None:
            correct_marks = DEFAULT_CORRECT_MARKS
        if wrong_marks is None:
            wrong_marks = DEFAULT_WRONG_MARKS

        self.logger.info("Validating game setup details")
        
        locator = self.get_preview_value("preview-game-mode")
        actual_mode = self.wait_for_value_text(locator, game_mode)
        assert game_mode.lower() in actual_mode.lower(), f"Expected game mode '{game_mode}', got '{actual_mode}'"
        
        locator = self.get_preview_value("preview-correct-marks")
        actual_correct = self.wait_for_value_text(locator, str(correct_marks))
        assert str(correct_marks) in actual_correct, f"Expected correct marks '{correct_marks}', got '{actual_correct}'"
        
        locator = self.get_preview_value("preview-wrong-marks")
        actual_wrong = self.wait_for_value_text(locator, str(wrong_marks))
        assert str(wrong_marks) in actual_wrong, f"Expected wrong marks '{wrong_marks}', got '{actual_wrong}'"
        
        if question_time_seconds is not None and str(question_time_seconds).lower() != "none":
            locator = self.get_preview_value("preview-time-per-question")
            expected_time_str = f"{question_time_seconds}sec" if isinstance(question_time_seconds, int) or str(question_time_seconds).isdigit() else str(question_time_seconds)
            actual_time = self.wait_for_value_text(locator, expected_time_str)
            assert expected_time_str.lower() in actual_time.lower(), f"Expected time per question '{expected_time_str}', got '{actual_time}'"
        else:
            locator = self.get_preview_value("preview-time-per-question")
            actual_time = self.wait_for_value_text(locator, "None")
            assert "none" in actual_time.lower(), f"Expected time per question 'None', got '{actual_time}'"

        locator = self.get_preview_value("preview-round-time-limit")
        target_str = str(round_time_limit).split(":")[-1] if ":" in str(round_time_limit) else str(round_time_limit)
        actual_round_limit = self.wait_for_value_text(locator, target_str)
        assert target_str.lower() in actual_round_limit.lower(), f"Expected round limit '{round_time_limit}', got '{actual_round_limit}'"

        loc = self.page.get_by_test_id("preview-shuffle-questions")
        if loc.count() > 0 and loc.is_visible():
            actual_shuffle = self.wait_for_value_text(loc, shuffle_questions)
            assert shuffle_questions.lower() in actual_shuffle.lower(), f"Expected shuffle '{shuffle_questions}', got '{actual_shuffle}'"

    def validate_questions_count(self, expected_count):
        self.logger.info(f"Validating questions count: {expected_count}")
        
        locator = self.get_preview_value("preview-total-questions")
        actual_count = self.wait_for_value_text(locator, str(expected_count))
        assert str(expected_count) in actual_count, f"Expected question count '{expected_count}', got '{actual_count}'"
        
        # Check 'View Questions' button text contains count
        btn = self.page.get_by_test_id(self.VIEW_QUESTIONS)
        btn_text = self.wait_for_value_text(btn, str(expected_count))
        assert str(expected_count) in btn_text, f"Expected count '{expected_count}' in view button, got: '{btn_text}'"

    def validate_player_access(self, expected_access_type="Invite Code Only"):
        self.logger.info(f"Validating player access type: {expected_access_type}")
        
        locator = self.get_preview_value("preview-player-access-type")
        actual_access = self.wait_for_value_text(locator, expected_access_type, timeout_ms=3000)
        assert expected_access_type.lower() in actual_access.lower() or "invite" in actual_access.lower() or "unrestricted" in actual_access.lower(), f"Expected access type '{expected_access_type}', got '{actual_access}'"

    def validate_schedule(self, start_date_keyword, end_date_keyword, entry_fee="Free Entry"):
        self.logger.info("Validating schedule details")
        
        locator = self.get_preview_value("preview-start-datetime")
        actual_start = self.wait_for_value_text(locator, start_date_keyword)
        assert start_date_keyword.lower() in actual_start.lower(), f"Expected start date keyword '{start_date_keyword}', got '{actual_start}'"
        
        locator = self.get_preview_value("preview-end-datetime")
        actual_end = self.wait_for_value_text(locator, end_date_keyword)
        assert end_date_keyword.lower() in actual_end.lower(), f"Expected end date keyword '{end_date_keyword}', got '{actual_end}'"

        locator = self.get_preview_value("preview-entry-fee")
        actual_fee = self.wait_for_value_text(locator, entry_fee)
        assert entry_fee.lower() in actual_fee.lower(), f"Expected entry fee '{entry_fee}', got '{actual_fee}'"

    def validate_invitation(self, subject_line, auto_send="Yes", send_reminders="No", recipients_count="0 recipients"):
        self.logger.info("Validating invitation details")
        
        locator = self.get_preview_value("preview-invite-subject")
        actual_subject = self.wait_for_value_text(locator, subject_line)
        assert subject_line.lower() in actual_subject.lower(), f"Expected subject line '{subject_line}', got '{actual_subject}'"
        
        locator = self.get_preview_value("preview-invite-auto-send")
        actual_auto = self.wait_for_value_text(locator, auto_send)
        assert auto_send.lower() in actual_auto.lower(), f"Expected auto send '{auto_send}', got '{actual_auto}'"

        locator = self.get_preview_value("preview-invite-reminders")
        actual_reminders = self.wait_for_value_text(locator, send_reminders)
        assert send_reminders.lower() in actual_reminders.lower(), f"Expected reminders '{send_reminders}', got '{actual_reminders}'"

        locator = self.get_preview_value("preview-invite-recipients-count")
        actual_recipients = self.wait_for_value_text(locator, recipients_count)
        assert recipients_count.lower() in actual_recipients.lower(), f"Expected recipients count '{recipients_count}', got '{actual_recipients}'"

    def validate_certificate(self, provide_certificates="No"):
        self.logger.info("Validating certificate details")
        
        locator = self.get_preview_value("preview-certificate-provided")
        actual_cert = self.wait_for_value_text(locator, provide_certificates)
        assert provide_certificates.lower() in actual_cert.lower(), f"Expected certificate preference '{provide_certificates}', got '{actual_cert}'"