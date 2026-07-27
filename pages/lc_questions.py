from playwright.sync_api import Page

from pages.base_page import BasePage


class QuestionsPage(BasePage):

    QUESTION_TYPES = {
        "mcq": "multiple-choice",
        "multiple choice": "multiple-choice",
        "binary": "binary-(true/false)",
        "true/false": "binary-(true/false)",
        "tf": "binary-(true/false)",
        "arrange": "arrange-in-right-order",
        "arrange in right order": "arrange-in-right-order",
    }
    
    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

        # =====================================================
        # Action Buttons
        # =====================================================

        self.generate_ai_btn = self.page.get_by_test_id("generate-ai-trigger")

        self.add_question_pool_btn = self.page.get_by_test_id("add-question-from-pool")

        self.add_question_manual_btn = self.page.get_by_test_id("add-question-manual")

        # =====================================================
        # Filters
        # =====================================================

        self.topic_filter = self.page.get_by_test_id("questions-filter-topic-select")

        self.search_question_txt = self.page.get_by_test_id(
            "questions-filter-search-input"
        )

        self.difficulty_filter = self.page.get_by_test_id(
            "questions-filter-difficulty-select"
        )

        self.page_size = self.page.get_by_test_id("questions-filter-pagesize-select")

        # =====================================================
        # Table
        # =====================================================

        self.questions_table = self.page.locator("table, [data-testid='questions-table']").first

        self.select_all_chk = self.page.get_by_test_id("questions-select-all")

        self.loader = self.page.get_by_test_id("questions-loader")

        self.empty_state = self.page.get_by_test_id("question-empty-state")

        self.selected_count = self.page.get_by_test_id("selected-question-count")

        self.total_count = self.page.get_by_test_id("total-question-count")

        # =====================================================
        # Pagination
        # =====================================================

        self.previous_btn = self.page.get_by_test_id("questions-pagination-prev")

        self.next_page_btn = self.page.get_by_test_id("questions-pagination-next")

        self.current_page = self.page.get_by_test_id("current-page")

        self.total_pages = self.page.get_by_test_id("total-pages")

        # =====================================================
        # Navigation
        # =====================================================

        self.next_btn = self.page.get_by_test_id("setup-next")

        self.back_btn = self.page.get_by_test_id("setup-back")

        self.correct_answers_map = {}
        self.correct_answers_list = []
        self.correct_arrange_map = {}

    # =====================================================
    # Helpers
    # =====================================================

    def _row(self, question_id):

        return self.page.get_by_test_id(f"question-row-{question_id}")

    def _checkbox(self, question_id):
        return self.page.locator(f"[data-testid='question-select-{question_id}'], [data-testid='question-checkbox-{question_id}']").first

    # =====================================================
    # Action Buttons
    # =====================================================

    def click_generate_ai(self):

        self.click(self.generate_ai_btn)

    def click_add_question_from_pool(self):

        self.click(self.add_question_pool_btn)

    def click_add_question_manually(self):

        self.click(self.add_question_manual_btn)

    # =====================================================
    # Filters
    # =====================================================

    def filter_by_topic(self, topic):

        self.topic_filter.select_option(label=topic)

    def filter_by_difficulty(self, difficulty):

        self.difficulty_filter.select_option(label=difficulty)

    def search_question(self, question):

        self.fill(self.search_question_txt, question)

    def set_page_size(self, size):

        self.page_size.select_option(str(size))

        self.wait_for_table()

    # =====================================================
    # Table Selection
    # =====================================================

    def select_all_questions(self):

        self.select_all_chk.check()

    def deselect_all_questions(self):

        self.select_all_chk.uncheck()

    def select_question(self, question_id, page_no=1):
        # Locate the corresponding tr row using either select or checkbox test-id
        row = self.page.locator("tr").filter(
            has=self.page.locator(f"[data-testid='question-select-{question_id}'], [data-testid='question-checkbox-{question_id}']")
        ).first

        # Get values using test-ids, fallback to column indexes if test-ids are not present
        topic_el = self.page.get_by_test_id(f"question-topic-{question_id}")
        if topic_el.count() > 0:
            topic = topic_el.inner_text()
        else:
            topic = row.locator("td").nth(1).inner_text()

        type_el = self.page.get_by_test_id(f"question-type-{question_id}")
        if type_el.count() > 0:
            question_type = type_el.inner_text()
        else:
            question_type = row.locator("td").nth(2).inner_text()

        diff_el = self.page.get_by_test_id(f"question-difficulty-{question_id}")
        if diff_el.count() > 0:
            difficulty = diff_el.inner_text()
        else:
            difficulty = row.locator("td").nth(3).inner_text()

        self.logger.info(
            f"Page {page_no} | "
            f"Question ID={question_id} | "
            f"Type={question_type} | "
            f"Topic={topic} | "
            f"Difficulty={difficulty}"
        )

        self._checkbox(question_id).check()

    def deselect_question(self, question_id):

        self._checkbox(question_id).uncheck()

    def edit_question(self, question_id):

        self.click(self.page.get_by_test_id(f"question-edit-{question_id}"))

    def delete_question(self, question_id):

        self.click(self.page.get_by_test_id(f"question-delete-{question_id}"))

    # =====================================================
    # Dynamic Selection
    # =====================================================

    def select_questions(self, required_questions):
        self.logger.info(
            f"Selecting Questions : {required_questions}"
        )
        
        # Standardize standard types and media combos in a unified dictionary
        required = {}
        for key, value in required_questions.items():
            k = key.lower().strip()
            if "+" in k:
                # Combined keys: can mix question type, question media, and option media
                parts = [p.strip() for p in k.split("+")]
                mapped_parts = []
                for part in parts:
                    if part in ["mcq", "multiple choice", "binary", "true/false", "tf", "arrange", "arrange in right order"]:
                        mapped_parts.append(self.QUESTION_TYPES.get(part, part))
                    elif part == "option_image":
                        mapped_parts.append("option-image")
                    else:
                        mapped_parts.append(part)
                canonical_key = "+".join(mapped_parts)
                required[canonical_key] = value
            else:
                if k in ["mcq", "multiple choice", "binary", "true/false", "tf", "arrange", "arrange in right order"]:
                    required[self.QUESTION_TYPES.get(k, k)] = value
                else:
                    if k == "option_image":
                        k = "option-image"
                    required[k] = value

        selected = {key: 0 for key in required}
        selected_ids = set()
        self.selected_question_ids_list = []
        total_selected = 0
        total_required = sum(required.values())
        page_no = 1

        while True:
            rows = self.page.locator("tr[data-question-id], table tbody tr")
            rows_checked_count = 0

            for i in range(rows.count()):
                row = rows.nth(i)

                question_type = row.get_attribute("data-type")
                question_id = row.get_attribute("data-question-id")

                # Fallback for environments where data-type and data-question-id are not set on tr tags
                if not question_type or not question_id:
                    chk = row.locator("input[type='checkbox']")
                    if chk.count() > 0:
                        testid = chk.get_attribute("data-testid") or ""
                        if testid.startswith("question-select-"):
                            question_id = testid.replace("question-select-", "")
                        elif testid.startswith("question-checkbox-"):
                            question_id = testid.replace("question-checkbox-", "")
                    
                    tds = row.locator("td")
                    if tds.count() > 2:
                        type_text = tds.nth(2).inner_text().lower().strip()
                        if "multiple" in type_text:
                            question_type = "multiple-choice"
                        elif "arrange" in type_text:
                            question_type = "arrange-in-right-order"
                        elif "binary" in type_text or "true" in type_text or "false" in type_text:
                            question_type = "binary-(true/false)"

                if not question_id:
                    continue

                rows_checked_count += 1

                # 1. Inspect table cells/columns for media content
                tds = row.locator("td")
                if tds.count() < 10:
                    continue
                
                # Question Column (td index 4)
                q_col = tds.nth(4)
                q_span = q_col.locator("span")
                q_text = ""
                if q_span.count() > 0:
                    q_text = q_span.first.inner_text().strip()
                else:
                    raw_text = q_col.inner_text().strip()
                    if raw_text and not raw_text.startswith(("00:", "01:", "02:", "03:", "04:", "05:", "Play", "Pause")):
                        q_text = raw_text
                has_q_text = len(q_text) > 0
                
                # Detect video, image, audio elements in the question column
                has_q_video = q_col.locator(f"[data-testid='question-video-{question_id}'], video").count() > 0
                has_q_image = q_col.locator(f"[data-testid='question-image-{question_id}'], img").count() > 0
                has_q_audio = q_col.locator(f"[data-testid='question-audio-{question_id}'], audio").count() > 0
                
                # Options Columns (td index 5 to 9)
                has_opt_text = False
                has_opt_image = False
                for opt_idx in range(5, 10):
                    opt_col = tds.nth(opt_idx)
                    opt_val = opt_col.inner_text().strip()
                    if len(opt_val) > 0:
                        has_opt_text = True
                    if opt_col.locator("[data-testid='option-media-image'], img").count() > 0:
                        has_opt_image = True

                # 2. Classify question media combo
                q_combo = None
                if has_q_text and not has_q_audio and not has_q_image and not has_q_video:
                    q_combo = "text-only"
                elif has_q_text and has_q_audio and not has_q_image and not has_q_video:
                    q_combo = "text-audio"
                elif has_q_text and has_q_audio and has_q_image and not has_q_video:
                    q_combo = "text-audio-image"
                elif has_q_text and not has_q_audio and not has_q_image and has_q_video:
                    q_combo = "text-video"
                elif not has_q_text and has_q_audio and not has_q_image and not has_q_video:
                    q_combo = "only-audio"
                elif not has_q_text and has_q_audio and has_q_image and not has_q_video:
                    q_combo = "audio-image"
                elif not has_q_text and not has_q_audio and not has_q_image and has_q_video:
                    q_combo = "only-video"
                elif not has_q_text and not has_q_audio and has_q_image and not has_q_video:
                    q_combo = "only-image"
                elif has_q_text and not has_q_audio and has_q_image and not has_q_video:
                    q_combo = "text-image"

                # 3. Classify option media combo
                opt_combo = None
                if has_opt_text and not has_opt_image:
                    opt_combo = "option-text-only"
                elif has_opt_text and has_opt_image:
                    opt_combo = "option-text-image"
                elif not has_opt_text and has_opt_image:
                    opt_combo = "option-only-image"

                # 4. Match against requested configuration
                matched_key = None
                
                # Check for combined type+media keys
                for req_key in required:
                    if "+" in req_key and selected[req_key] < required[req_key]:
                        parts = req_key.split("+")
                        all_match = True
                        for part in parts:
                            if part in ["multiple-choice", "binary-(true/false)", "arrange-in-right-order"]:
                                if question_type != part:
                                    all_match = False
                            elif part in ["text-only", "text-audio", "text-audio-image", "text-video", "only-audio", "audio-image", "only-video", "only-image", "text-image"]:
                                if q_combo != part:
                                    all_match = False
                            elif part in ["option-text-only", "option-text-image", "option-only-image", "option-image"]:
                                if part == "option-image":
                                    if opt_combo not in ["option-text-image", "option-only-image"]:
                                        all_match = False
                                elif opt_combo != part:
                                    all_match = False
                            else:
                                if part not in [question_type, q_combo, opt_combo]:
                                    all_match = False
                                    
                        if all_match:
                            matched_key = req_key
                            break

                # Fallback to single keys second
                if not matched_key:
                    if q_combo in required and selected[q_combo] < required[q_combo]:
                        matched_key = q_combo
                    elif opt_combo in required and selected[opt_combo] < required[opt_combo]:
                        matched_key = opt_combo
                    elif question_type in required and selected[question_type] < required[question_type]:
                        matched_key = question_type

                if not matched_key:
                    continue

                # 5. Perform preview click verification if matching a media request and not already selected
                if question_id not in selected_ids:
                    if matched_key in ["video", "text-video", "only-video"] or (matched_key and "+" in matched_key and "video" in matched_key):
                        if has_q_video:
                            video_locator = q_col.locator(f"[data-testid='question-video-{question_id}'], video").first
                            try:
                                self.click(video_locator)
                            except Exception:
                                pass
                    elif matched_key in ["image", "text-audio-image", "audio-image"] or (matched_key and "+" in matched_key and "image" in matched_key):
                        if has_q_image:
                            image_locator = q_col.locator(f"[data-testid='question-image-{question_id}'], img").first
                            try:
                                self.click(image_locator)
                            except Exception:
                                pass
                    elif matched_key in ["audio", "text-audio", "text-audio-image", "only-audio", "audio-image"] or (matched_key and "+" in matched_key and "audio" in matched_key):
                        if has_q_audio:
                            audio_locator = q_col.locator(f"[data-testid='question-audio-{question_id}'], audio").first
                            try:
                                self.click(audio_locator)
                            except Exception:
                                pass

                    # Extract correct option letter
                    correct_letter = "a"  # Fallback
                    try:
                        correct_val = tds.nth(5).inner_text().strip().lower() if tds.count() > 5 else ""
                        opt_a_val = tds.nth(6).inner_text().strip().lower() if tds.count() > 6 else ""
                        opt_b_val = tds.nth(7).inner_text().strip().lower() if tds.count() > 7 else ""
                        opt_c_val = tds.nth(8).inner_text().strip().lower() if tds.count() > 8 else ""
                        opt_d_val = tds.nth(9).inner_text().strip().lower() if tds.count() > 9 else ""

                        # If text is empty, check for images in the cells
                        if not correct_val:
                            try:
                                img_correct = tds.nth(5).locator("img").first
                                if img_correct.count() > 0:
                                    src = img_correct.get_attribute("src")
                                    if src:
                                        correct_val = src.split("/")[-1].split("?")[0].lower()
                                    
                                img_a = tds.nth(6).locator("img").first
                                if img_a.count() > 0:
                                    src = img_a.get_attribute("src")
                                    if src:
                                        opt_a_val = src.split("/")[-1].split("?")[0].lower()
                                    
                                img_b = tds.nth(7).locator("img").first
                                if img_b.count() > 0:
                                    src = img_b.get_attribute("src")
                                    if src:
                                        opt_b_val = src.split("/")[-1].split("?")[0].lower()
                                    
                                img_c = tds.nth(8).locator("img").first
                                if img_c.count() > 0:
                                    src = img_c.get_attribute("src")
                                    if src:
                                        opt_c_val = src.split("/")[-1].split("?")[0].lower()
                                    
                                img_d = tds.nth(9).locator("img").first
                                if img_d.count() > 0:
                                    src = img_d.get_attribute("src")
                                    if src:
                                        opt_d_val = src.split("/")[-1].split("?")[0].lower()
                            except Exception:
                                pass

                        if correct_val:
                            # 1. Exact match check
                            if opt_a_val and correct_val == opt_a_val:
                                correct_letter = "a"
                            elif opt_b_val and correct_val == opt_b_val:
                                correct_letter = "b"
                            elif opt_c_val and correct_val == opt_c_val:
                                correct_letter = "c"
                            elif opt_d_val and correct_val == opt_d_val:
                                correct_letter = "d"
                            # 2. Substring/text match check (if full text is stored)
                            elif len(correct_val) > 1:
                                if opt_a_val and (correct_val in opt_a_val or opt_a_val in correct_val):
                                    correct_letter = "a"
                                elif opt_b_val and (correct_val in opt_b_val or opt_b_val in correct_val):
                                    correct_letter = "b"
                                elif opt_c_val and (correct_val in opt_c_val or opt_c_val in correct_val):
                                    correct_letter = "c"
                                elif opt_d_val and (correct_val in opt_d_val or opt_d_val in correct_val):
                                    correct_letter = "d"
                            # 3. Single character matching (if column contains just letter)
                            elif len(correct_val) == 1:
                                if correct_val == "a":
                                    correct_letter = "a"
                                elif correct_val == "b":
                                    correct_letter = "b"
                                elif correct_val == "c":
                                    correct_letter = "c"
                                elif correct_val == "d":
                                    correct_letter = "d"
                    except Exception as ex:
                        self.logger.warning(f"Error resolving correct answer for Q={q_text}: {ex}")

                    # Extract question media filename if any
                    q_media_filename = ""
                    try:
                        q_col = tds.nth(4)
                        v_el = q_col.locator("video, source, [data-testid*='question-video']").first
                        if v_el.count() > 0:
                            src = v_el.get_attribute("src")
                            if src:
                                q_media_filename = src.split("/")[-1].split("?")[0]
                        if not q_media_filename:
                            i_el = q_col.locator("img, [data-testid*='question-image']").first
                            if i_el.count() > 0:
                                src = i_el.get_attribute("src")
                                if src:
                                    q_media_filename = src.split("/")[-1].split("?")[0]
                        if not q_media_filename:
                            a_el = q_col.locator("audio, source, [data-testid*='question-audio']").first
                            if a_el.count() > 0:
                                src = a_el.get_attribute("src")
                                if src:
                                    q_media_filename = src.split("/")[-1].split("?")[0]
                    except Exception:
                        pass

                    if q_text:
                        self.correct_answers_map[q_text] = correct_letter
                    if q_media_filename:
                        self.correct_answers_map[q_media_filename] = correct_letter
                    
                    if question_type == "arrange-order" or "arrange" in question_type or "arrange" in matched_key:
                        if q_text:
                            self.correct_arrange_map[q_text] = correct_val
                        if q_media_filename:
                            self.correct_arrange_map[q_media_filename] = correct_val
                            
                    self.correct_answers_list.append(correct_letter)

                    self.select_question(question_id, page_no)
                    selected_ids.add(question_id)
                    self.selected_question_ids_list.append(question_id)
                else:
                    self.logger.info(f"Question ID={question_id} already selected. Reusing it to satisfy '{matched_key}'.")

                selected[matched_key] += 1
                total_selected += 1

                if total_selected >= total_required:
                    self.logger.info("Required questions selected successfully.")
                    from tests.state_helper import save_state
                    save_state({"player_quiz_question_ids": self.selected_question_ids_list})
                    return len(selected_ids)

            # Pagination check
            try:
                if not self.next_page_btn.is_visible(timeout=1000) or self.next_page_btn.is_disabled(timeout=1000):
                    break
                self.logger.info(f"Moving to Page {page_no + 1}")
                self.next_page()
                self.wait_for_table()
                page_no += 1
            except Exception:
                break

        # RESILIENT FALLBACK: If we couldn't satisfy all requested combinations
        if total_selected < total_required:
            # Write warnings to logs for unsatisfied combos
            for req_key, req_val in required.items():
                if selected[req_key] < req_val:
                    self.logger.warning(f"Combo '{req_key}' NOT fully found in the pool (Requested: {req_val}, Found: {selected[req_key]}).")

            self.logger.warning("Resilient Fallback: Selecting any available questions to meet total required count.")
            
            # Reset page to 1 or search from current state to select remaining count
            # Loop through current page and try selecting any unselected questions
            rows = self.page.locator("tr[data-question-id], table tbody tr")
            for i in range(rows.count()):
                row = rows.nth(i)
                question_id = row.get_attribute("data-question-id")
                if not question_id:
                    chk = row.locator("input[type='checkbox']")
                    if chk.count() > 0:
                        testid = chk.get_attribute("data-testid") or ""
                        if testid.startswith("question-select-"):
                            question_id = testid.replace("question-select-", "")
                        elif testid.startswith("question-checkbox-"):
                            question_id = testid.replace("question-checkbox-", "")
                if not question_id or question_id in selected_ids:
                    continue
                # Extract question details & correct option for fallback questions
                tds = row.locator("td")
                q_text = ""
                try:
                    q_col = tds.nth(4)
                    q_span = q_col.locator("span")
                    if q_span.count() > 0:
                        q_text = q_span.first.inner_text().strip()
                except Exception:
                    pass

                correct_letter = "a"  # Fallback
                try:
                    correct_val = tds.nth(5).inner_text().strip().lower() if tds.count() > 5 else ""
                    opt_a_val = tds.nth(6).inner_text().strip().lower() if tds.count() > 6 else ""
                    opt_b_val = tds.nth(7).inner_text().strip().lower() if tds.count() > 7 else ""
                    opt_c_val = tds.nth(8).inner_text().strip().lower() if tds.count() > 8 else ""
                    opt_d_val = tds.nth(9).inner_text().strip().lower() if tds.count() > 9 else ""

                    # If text is empty, check for images in the cells
                    if not correct_val:
                        try:
                            img_correct = tds.nth(5).locator("img").first
                            if img_correct.count() > 0:
                                src = img_correct.get_attribute("src")
                                if src:
                                    correct_val = src.split("/")[-1].split("?")[0].lower()
                                
                            img_a = tds.nth(6).locator("img").first
                            if img_a.count() > 0:
                                src = img_a.get_attribute("src")
                                if src:
                                    opt_a_val = src.split("/")[-1].split("?")[0].lower()
                                
                            img_b = tds.nth(7).locator("img").first
                            if img_b.count() > 0:
                                src = img_b.get_attribute("src")
                                if src:
                                    opt_b_val = src.split("/")[-1].split("?")[0].lower()
                                
                            img_c = tds.nth(8).locator("img").first
                            if img_c.count() > 0:
                                src = img_c.get_attribute("src")
                                if src:
                                    opt_c_val = src.split("/")[-1].split("?")[0].lower()
                                
                            img_d = tds.nth(9).locator("img").first
                            if img_d.count() > 0:
                                src = img_d.get_attribute("src")
                                if src:
                                    opt_d_val = src.split("/")[-1].split("?")[0].lower()
                        except Exception:
                            pass

                    if correct_val:
                        # 1. Exact match check
                        if opt_a_val and correct_val == opt_a_val:
                            correct_letter = "a"
                        elif opt_b_val and correct_val == opt_b_val:
                            correct_letter = "b"
                        elif opt_c_val and correct_val == opt_c_val:
                            correct_letter = "c"
                        elif opt_d_val and correct_val == opt_d_val:
                            correct_letter = "d"
                        # 2. Substring/text match check (if full text is stored)
                        elif len(correct_val) > 1:
                            if opt_a_val and (correct_val in opt_a_val or opt_a_val in correct_val):
                                correct_letter = "a"
                            elif opt_b_val and (correct_val in opt_b_val or opt_b_val in correct_val):
                                correct_letter = "b"
                            elif opt_c_val and (correct_val in opt_c_val or opt_c_val in correct_val):
                                correct_letter = "c"
                            elif opt_d_val and (correct_val in opt_d_val or opt_d_val in correct_val):
                                correct_letter = "d"
                        # 3. Single character matching (if column contains just letter)
                        elif len(correct_val) == 1:
                            if correct_val == "a":
                                correct_letter = "a"
                            elif correct_val == "b":
                                correct_letter = "b"
                            elif correct_val == "c":
                                correct_letter = "c"
                            elif correct_val == "d":
                                correct_letter = "d"
                except Exception as ex:
                    self.logger.warning(f"Error resolving correct answer for fallback Q={q_text}: {ex}")

                # Extract question media filename if any
                q_media_filename = ""
                try:
                    q_col = tds.nth(4)
                    v_el = q_col.locator("video, source, [data-testid*='question-video']").first
                    if v_el.count() > 0:
                        src = v_el.get_attribute("src")
                        if src:
                            q_media_filename = src.split("/")[-1].split("?")[0]
                    if not q_media_filename:
                        i_el = q_col.locator("img, [data-testid*='question-image']").first
                        if i_el.count() > 0:
                            src = i_el.get_attribute("src")
                            if src:
                                q_media_filename = src.split("/")[-1].split("?")[0]
                    if not q_media_filename:
                        a_el = q_col.locator("audio, source, [data-testid*='question-audio']").first
                        if a_el.count() > 0:
                            src = a_el.get_attribute("src")
                            if src:
                                q_media_filename = src.split("/")[-1].split("?")[0]
                except Exception:
                    pass

                if q_text:
                    self.correct_answers_map[q_text] = correct_letter
                if q_media_filename:
                    self.correct_answers_map[q_media_filename] = correct_letter
                
                try:
                    q_type_text = tds.nth(2).inner_text().strip().lower()
                    if "arrange" in q_type_text:
                        if q_text:
                            self.correct_arrange_map[q_text] = correct_val
                        if q_media_filename:
                            self.correct_arrange_map[q_media_filename] = correct_val
                except Exception:
                    pass

                self.correct_answers_list.append(correct_letter)

                self.select_question(question_id, page_no)
                selected_ids.add(question_id)
                self.selected_question_ids_list.append(question_id)
                total_selected += 1
                if total_selected >= total_required:
                    self.logger.info("Total required questions count satisfied via fallback selection.")
                    from tests.state_helper import save_state
                    save_state({"player_quiz_question_ids": self.selected_question_ids_list})
                    return len(selected_ids)
            
            # If still not satisfied, log warning and proceed with whatever we selected
            self.logger.warning(f"Could only select {total_selected} questions out of {total_required} requested.")
            from tests.state_helper import save_state
            save_state({"player_quiz_question_ids": self.selected_question_ids_list})
            return len(selected_ids)

    def select_questions_by_topic(self, topic, count):

        slug = topic.lower().replace(" ", "-")

        rows = self.page.locator(f'tr[data-topic="{slug}"]')

        total = rows.count()

        if total < count:
            raise Exception(f"Only {total} '{topic}' questions found.")

        for i in range(count):

            question_id = rows.nth(i).get_attribute("data-question-id")

            self.select_question(question_id)

    def select_questions_by_difficulty(self, difficulty, count):

        rows = self.page.locator(f'tr[data-difficulty="{difficulty.lower()}"]')

        total = rows.count()

        if total < count:
            raise Exception(f"Only {total} '{difficulty}' questions found.")

        for i in range(count):

            question_id = rows.nth(i).get_attribute("data-question-id")

            self.select_question(question_id)

    # =====================================================
    # Validation
    # =====================================================

    def is_question_selected(self, question_id):

        return self._row(question_id).get_attribute("data-selected") == "true"

    def get_selected_count(self):

        return int(self.selected_count.inner_text())

    def get_total_questions(self):

        return int(self.total_count.inner_text())

    def get_current_page(self):

        try:
            if self.current_page.is_visible(timeout=1000):
                return int(self.current_page.inner_text())
        except Exception:
            pass
        return 1

    def get_total_pages(self):

        try:
            if self.total_pages.is_visible(timeout=1000):
                return int(self.total_pages.inner_text())
        except Exception:
            pass
        return 1

    def is_empty(self):

        return self.empty_state.is_visible()

    def wait_for_table(self):

        self.wait_for_visible(self.questions_table)

    # =====================================================
    # Pagination
    # =====================================================

    def next_page(self):
        old_page = self.get_current_page()
        self.click(self.next_page_btn)
        target_page_str = str(old_page + 1)
        try:
            self.current_page.get_by_text(target_page_str).wait_for(state="visible", timeout=5000)
        except Exception:
            self.page.wait_for_timeout(1000)

    def previous_page(self):

        self.click(self.previous_btn)

    # =====================================================
    # Navigation
    # =====================================================

    def click_next(self):

        self.click(self.next_btn)

    def click_back(self):

        self.click(self.back_btn)
