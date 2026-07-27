from playwright.sync_api import Page
from pages.base_page import BasePage

from config import DEFAULT_CORRECT_MARKS, DEFAULT_WRONG_MARKS

class PlayerQuizPage(BasePage):
    def __init__(self, page: Page, logger):
        super().__init__(page, logger)
        
        # Lobby Locators
        self.lets_play_btn = self.page.get_by_test_id("lets-play-btn")
        self.right_panel = self.page.get_by_test_id("quiz-right-panel")
        
        # Quiz Play Controls Locators
        self.exit_quiz_btn = self.page.get_by_test_id("exit-quiz-btn")
        self.prev_question_btn = self.page.get_by_test_id("prev-question-btn")
        self.skip_question_btn = self.page.get_by_test_id("skip-question-btn")
        self.next_or_finish_btn = self.page.get_by_test_id("next-or-finish-btn")
        self.back_to_lobby_btn = self.page.get_by_test_id("back-to-lobby-btn")
        self.sync_back_to_lobby_btn = self.page.get_by_test_id("sync-back-to-lobby-btn")

    def switch_tab(self, tab_id):
        self.logger.info(f"Switching left panel tab to: {tab_id}")
        tab_locator = self.page.get_by_test_id(f"left-panel-tab-{tab_id}")
        self.click(tab_locator)

    def click_lets_play(self):
        import time
        self.logger.info("Clicking 'Let's Play' Start Button")
        self.start_play_time = time.time()
        self.click(self.lets_play_btn)
        self.page.wait_for_load_state("networkidle")

    def select_option(self, letter):
        self.logger.info(f"Selecting option: {letter.upper()}")
        opt_locator = self.page.get_by_test_id(f"option-btn-{letter.lower()}")
        self.click(opt_locator)

    def click_next_or_finish(self):
        self.logger.info("Clicking Next / Finish Button")
        self.click(self.next_or_finish_btn)

    def click_skip(self):
        self.logger.info("Clicking Skip Question Button")
        self.click(self.skip_question_btn)

    def click_prev(self):
        self.logger.info("Clicking Previous Question Button")
        self.click(self.prev_question_btn)

    def click_exit(self):
        self.logger.info("Clicking Exit Quiz Button")
        self.click(self.exit_quiz_btn)

    def click_back_to_lobby(self, is_sync=False):
        self.logger.info("Clicking Back to Lobby Button")
        if is_sync:
            self.click(self.sync_back_to_lobby_btn)
        else:
            self.click(self.back_to_lobby_btn)
        self.page.wait_for_load_state("networkidle")

    def get_question_text(self):
        text_el = self.page.get_by_test_id("player-question-text").or_(
            self.page.locator("[data-testid='player-question-text']")
        ).first
        if text_el.is_visible(timeout=3000):
            return text_el.inner_text().strip()
        return ""

    def get_question_type(self):
        container = self.page.locator("[data-testid='player-question-container']")
        container.wait_for(state="attached", timeout=5000)
        return container.get_attribute("data-question-type") or ""

    def rearrange_items(self, correct_order_str=None):
        self.logger.info("Rearranging drag-and-drop items")
        container = self.page.locator("[data-testid='player-question-container']")
        
        # If no correct order is provided, just do a dummy drag to make an attempt
        if not correct_order_str:
            items = container.locator("[draggable='true']").all()
            if len(items) >= 2:
                try:
                    items[0].drag_to(items[1], timeout=3000)
                    self.logger.info("Performed dummy drag of first ordering item onto the second")
                except Exception as e:
                    self.logger.warning(f"Dummy drag failed: {e}")
            return

        # Parse correct order list (comma separated, clean/lowercase)
        correct_list = [x.strip().lower() for x in correct_order_str.split(",") if x.strip()]
        self.logger.info(f"Target correct order: {correct_list}")

        # Drag loop to sort items correctly
        for attempt in range(6):
            items = container.locator("[draggable='true']").all()
            current_texts = [item.inner_text().strip().lower() for item in items]
            self.logger.info(f"Current items order: {current_texts}")
            
            # Find the first item that is out of place
            out_of_place_idx = -1
            target_idx = -1
            
            for i, text in enumerate(current_texts):
                # Find where this item should be in the target list
                target_pos = -1
                for idx, correct_text in enumerate(correct_list):
                    # Match by substring to be resilient to spaces/quotes
                    if correct_text in text or text in correct_text:
                        target_pos = idx
                        break
                if target_pos != -1 and target_pos != i:
                    out_of_place_idx = i
                    target_idx = target_pos
                    break
                    
            if out_of_place_idx != -1 and target_idx != -1:
                # Drag item out_of_place_idx to target_idx position
                source_item = items[out_of_place_idx]
                target_item = items[target_idx]
                self.logger.info(f"Dragging '{current_texts[out_of_place_idx]}' to target index {target_idx}")
                try:
                    source_item.drag_to(target_item, timeout=5000)
                    self.page.wait_for_timeout(1500)
                except Exception as e:
                    self.logger.warning(f"Drag failed: {e}")
            else:
                self.logger.info("Draggable items are now in the correct order.")
                break

    def play_video(self):
        video = self.page.get_by_test_id("player-video-player")
        if video.count() > 0 and video.is_visible():
            self.logger.info("Triggering Video Play action on player-video-player")
            video.click()

    def play_audio(self):
        audio = self.page.get_by_test_id("player-audio-player")
        if audio.count() > 0 and audio.is_visible():
            self.logger.info("Triggering Audio Play/Unmute action on player-audio-player")
            audio.click()

    def handle_media_if_present(self):
        video = self.page.get_by_test_id("player-video-player")
        if video.count() > 0 and video.is_visible():
            self.logger.info("Detected Video Player element. Running replay limit & timer pause verification...")
            self.verify_media_replay_limit_and_timer_pause("player-video-player", max_plays=3)

        audio = self.page.get_by_test_id("player-audio-player")
        if audio.count() > 0 and audio.is_visible():
            self.logger.info("Detected Audio Player element. Running replay limit & timer pause verification...")
            self.verify_media_replay_limit_and_timer_pause("player-audio-player", max_plays=3)

    def verify_media_replay_limit_and_timer_pause(self, media_test_id, max_plays=3):
        import time
        media_el = self.page.get_by_test_id(media_test_id)
        if not (media_el.count() > 0 and media_el.is_visible()):
            return

        self.logger.info(f"--- Verifying Replay Limit & Timer Pause for {media_test_id} ---")
        
        def get_media_time():
            try:
                return media_el.evaluate("""el => {
                    const m = (el.tagName === 'VIDEO' || el.tagName === 'AUDIO') ? el : el.querySelector('video, audio');
                    return m ? m.currentTime.toFixed(2) + 's' : '0.00s';
                }""")
            except Exception:
                return "0.00s"

        def get_elapsed_sec():
            if hasattr(self, "current_q_start_time") and self.current_q_start_time:
                return f"{time.time() - self.current_q_start_time:.2f}s"
            return "0.00s"

        def trigger_media_toggle(action_name="TOGGLE"):
            try:
                play_btn = media_el.locator("[data-testid*='play'], [data-testid*='control'], button.play-btn").first
                if play_btn.count() > 0 and play_btn.is_visible():
                    play_btn.click(force=True)
                else:
                    media_el.evaluate("""el => {
                        const media = (el.tagName === 'VIDEO' || el.tagName === 'AUDIO') ? el : el.querySelector('video, audio');
                        if (media) {
                            if (media.paused) {
                                media.play();
                            } else {
                                media.pause();
                            }
                        } else {
                            el.click();
                        }
                    }""")
            except Exception as e:
                self.logger.warning(f"Media toggle exception: {e}")

            m_time = get_media_time()
            e_sec = get_elapsed_sec()
            t_text = self.get_timer_text()
            self.logger.info(f"[{action_name}] Question Elapsed: {e_sec} | Media Position: {m_time} | Active Quiz Timer: '{t_text}'")

        # 1. Click Play (1st play)
        if media_el.is_enabled():
            trigger_media_toggle("PLAY #1")
            self.page.wait_for_timeout(500)

            # 2. Check if timer pauses while playing
            timer_t1 = self.get_timer_text()
            e1 = get_elapsed_sec()
            self.page.wait_for_timeout(2000)
            timer_t2 = self.get_timer_text()
            e2 = get_elapsed_sec()
            self.logger.info(f"[Timer Pause Verification] T1 (at {e1}): '{timer_t1}' | T2 after 2s playing (at {e2}): '{timer_t2}' (Timer Paused: {timer_t1 == timer_t2})")

            # 3. Pause media to check if timer resumes
            try:
                trigger_media_toggle("PAUSE #1")
            except Exception:
                pass
                
            self.page.wait_for_timeout(2000)
            timer_t3 = self.get_timer_text()
            e3 = get_elapsed_sec()
            self.logger.info(f"[Timer Resume Verification] T3 after pause (at {e3}): '{timer_t3}' (Timer Resumed: {timer_t2 != timer_t3 or not timer_t3})")

            # 4. Trigger remaining allowed plays up to max_plays
            for p in range(2, max_plays + 1):
                if media_el.is_enabled():
                    trigger_media_toggle(f"PLAY #{p}")
                    self.page.wait_for_timeout(500)
                    try:
                        trigger_media_toggle(f"PAUSE #{p}")
                    except Exception:
                        pass

            # 5. Verify replay limit is enforced (4th play attempted)
            self.logger.info(f"Attempting 4th play (exceeding limit) on {media_test_id} at {get_elapsed_sec()}...")
            is_disabled = not media_el.is_enabled() or media_el.get_attribute("disabled") is not None
            self.logger.info(f"[VERIFICATION] Replay limit reached ({media_test_id} disabled): {is_disabled}")

    def is_next_button_enabled(self):
        """
        Checks if the next or finish button is currently enabled.
        """
        btn = self.next_or_finish_btn
        if not btn.is_visible():
            return False
        is_disabled_attr = btn.get_attribute("disabled") is not None
        aria_disabled = btn.get_attribute("aria-disabled") == "true"
        classes = btn.get_attribute("class") or ""
        is_disabled_class = "disabled" in classes.lower()
        return not (is_disabled_attr or aria_disabled or is_disabled_class)

    def is_option_selected(self, letter):
        """
        Checks if the specified option button exhibits a selected state.
        """
        opt = self.page.get_by_test_id(f"option-btn-{letter.lower()}")
        if not opt.is_visible():
            return False
        aria_selected = opt.get_attribute("aria-selected") == "true"
        aria_checked = opt.get_attribute("aria-checked") == "true"
        classes = opt.get_attribute("class") or ""
        is_selected_class = "selected" in classes.lower() or "active" in classes.lower()
        return aria_selected or aria_checked or is_selected_class

    def get_question_counter_text(self):
        counter = self.page.get_by_test_id("player-question-counter")
        if counter.is_visible():
            return counter.inner_text().strip()
        return ""

    def get_timer_text(self):
        timer = self.page.get_by_test_id("player-quiz-timer")
        if timer.is_visible():
            return timer.inner_text().strip()
        return ""

    def verify_leaderboard_tab(self):
        self.logger.info("--- Starting Leaderboard Verification ---")
        self.page.wait_for_timeout(1000)

        leader_tab = self.page.get_by_test_id("left-panel-tab-leader").or_(
            self.page.get_by_text("League Leaderboard")
        ).first
        self.logger.info("Waiting for Leaderboard tab to be visible...")
        leader_tab.wait_for(state="visible", timeout=15000)
        self.logger.info("Clicking Leaderboard tab...")
        leader_tab.click(force=True)

        # 2. Wait for search input
        search_input = self.page.get_by_test_id("player-leaderboard-search").or_(
            self.page.get_by_placeholder("Search participants by name...")
        ).first
        search_input.wait_for(state="visible", timeout=15000)
        self.logger.info("[VERIFICATION] Leaderboard search input is visible.")

        # 3. Locate participant rows using new test IDs
        rows = self.page.get_by_test_id("player-leaderboard-row")
        rows.first.wait_for(state="visible", timeout=10000)

        # Select row matching player or top row
        my_row = rows.first

        rank = my_row.get_by_test_id("player-leaderboard-rank").inner_text().strip()
        name = my_row.get_by_test_id("player-leaderboard-name").inner_text().strip()
        score = my_row.get_by_test_id("player-leaderboard-score").inner_text().strip()
        time_taken = my_row.get_by_test_id("player-leaderboard-time").inner_text().strip()

        self.logger.info(f"[Leaderboard Verified Row] Rank: '{rank}' | Player: '{name}' | Score: '{score}' | Time: '{time_taken}'")

        assert rank != "", "Participant Rank (player-leaderboard-rank) should be displayed"
        assert name != "", "Participant Name (player-leaderboard-name) should be displayed"
        assert score != "", "Participant Score (player-leaderboard-score) should be displayed"
        assert time_taken != "", "Formatted Time (player-leaderboard-time) should be displayed"

        # Print per-question time tracking summary if present
        if hasattr(self, "question_time_records") and self.question_time_records:
            total_q_time = sum(rec["duration"] for rec in self.question_time_records)
            self.logger.info(f"--- Per-Question Time Tracking Summary ({len(self.question_time_records)} Questions) ---")
            for idx, rec in enumerate(self.question_time_records, 1):
                self.logger.info(f"  Q{idx}: {rec['status']} -> {rec['duration']:.2f}s")
            self.logger.info(f"[VERIFICATION] Total Cumulative Question Time: {total_q_time:.2f}s | Leaderboard Time: '{time_taken}'")

    def verify_scoring_and_leaderboard(self, correct_marks=None, wrong_marks=None, player_name=None):
        from config import DEFAULT_CORRECT_MARKS, DEFAULT_WRONG_MARKS
        if correct_marks is None:
            correct_marks = DEFAULT_CORRECT_MARKS
        if wrong_marks is None:
            wrong_marks = DEFAULT_WRONG_MARKS

        self.logger.info("--- Starting Leaderboard & Scoring Verification ---")
        
        records = getattr(self, "question_time_records", [])
        correct_count = 0
        wrong_count = 0
        skipped_count = 0
        unattempted_count = 0
        
        for rec in records:
            status = rec.get("status", "").lower()
            if "wrong" in status:
                wrong_count += 1
            elif "skipped" in status:
                skipped_count += 1
            elif "unattempted" in status or "expired" in status:
                unattempted_count += 1
            elif "attempted" in status or "rearranged" in status:
                correct_count += 1
            else:
                correct_count += 1

        expected_score = (correct_count * correct_marks) - (wrong_count * wrong_marks)
        self.logger.info(f"[Scoring Breakdown] Correct: {correct_count} (+{correct_marks} ea), Wrong: {wrong_count} (-{wrong_marks} ea), Skipped: {skipped_count} (0 penalty/gain), Unattempted: {unattempted_count} (0 penalty/gain)")
        self.logger.info(f"[Scoring Verification] Expected Score: {expected_score}")

        rows = self.page.get_by_test_id("player-leaderboard-row")
        if rows.count() > 0:
            matched_row = None
            if player_name:
                for i in range(rows.count()):
                    row = rows.nth(i)
                    name_el = row.get_by_test_id("player-leaderboard-name")
                    if name_el.count() > 0 and player_name.lower() in name_el.inner_text().strip().lower():
                        matched_row = row
                        break
            if matched_row is None:
                matched_row = rows.first
                
            score_el = matched_row.get_by_test_id("player-leaderboard-score")
            if score_el.count() > 0:
                score_str = score_el.inner_text().strip()
                self.logger.info(f"[Leaderboard Score Check] Displayed Score: '{score_str}' | Calculated Expected Score: {expected_score}")
                assert int(score_str) == expected_score, f"Leaderboard score mismatch! Expected: {expected_score}, Displayed: {score_str}"
                if expected_score < 0:
                    assert "-" in score_str, f"Expected negative score formatting with minus sign for {expected_score}, got '{score_str}'"
                    self.logger.info("[VERIFICATION] Negative score displayed correctly with minus sign.")

        self.logger.info("[VERIFICATION] Leaderboard scoring & ranking verification completed successfully.")

    def start_question_timer(self):
        import time
        self.current_q_start_time = time.time()

    def record_question_time(self, status="Attempted"):
        import time
        if hasattr(self, "current_q_start_time") and self.current_q_start_time:
            duration = time.time() - self.current_q_start_time
            if not hasattr(self, "question_time_records"):
                self.question_time_records = []
            self.question_time_records.append({
                "status": status,
                "duration": duration
            })
            self.logger.info(f"[Per-Question Time Track] Status: '{status}' | Time Spent: {duration:.2f}s")
            self.current_q_start_time = None

    def wait_for_question_timer_expiration(self, max_wait_sec=35):
        """
        Waits for the active per-question timer to reach 0 and auto-advance.
        """
        import time
        self.logger.info("Waiting for active question timer to expire and auto-advance...")
        start_wait = time.time()
        initial_counter = self.get_question_counter_text()
        
        while time.time() - start_wait < max_wait_sec:
            current_counter = self.get_question_counter_text()
            current_timer = self.get_timer_text()
            # If counter changed or timer hit 0, question auto-advanced
            if (current_counter != initial_counter and current_counter != "") or current_timer in ["00:00", "0s", "00:0", "0"]:
                self.logger.info(f"Question timer expired and auto-advanced from '{initial_counter}' to '{current_counter}'")
                self.record_question_time(status="Timer Expired - Unattempted")
                return True
            self.page.wait_for_timeout(500)
            
        self.logger.warning("Timer expiration wait reached maximum timeout.")
        self.record_question_time(status="Timer Expired - Timeout")
        return False
