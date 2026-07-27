from datetime import datetime

from playwright.sync_api import Page

from pages.base_page import BasePage
from utils.schedule_helper import ScheduleHelper


class ScheduleConfig(BasePage):

    OPENS_ON_DATE = "opens-on-date-btn"
    CLOSES_ON_DATE = "closes-on-date-btn"

    OPENS_TIME = "schedule-timepicker-opens-btn"
    CLOSES_TIME = "schedule-timepicker-closes-btn"

    OPENS_TIME_POPUP = "timepicker-popup-opens"
    CLOSES_TIME_POPUP = "timepicker-popup-closes"

    FREE_ENTRY = "schedule-entry-free"
    PAID_ENTRY = "schedule-entry-paid"
    ENTRY_FEE = "schedule-entry-fee-input"

    NEXT_BUTTON = "setup-next"

    def __init__(self, page: Page, logger):
        super().__init__(page, logger)

    def click_opens_on_date(self):
        self.page.get_by_test_id(self.OPENS_ON_DATE).click()

    def click_closes_on_date(self):
        self.page.get_by_test_id(self.CLOSES_ON_DATE).click()

    def click_opens_time_picker(self):
        self.page.get_by_test_id(self.OPENS_TIME).click()

    def click_closes_time_picker(self):
        self.page.get_by_test_id(self.CLOSES_TIME).click()

    def select_free_entry(self):
        self.page.get_by_test_id(self.FREE_ENTRY).click()

    def select_paid_entry(self):
        self.page.get_by_test_id(self.PAID_ENTRY).click()

    def enter_entry_fee(self, fee):
        self.page.get_by_test_id(self.ENTRY_FEE).fill(str(fee))

    def click_next(self):
        self.page.get_by_test_id(self.NEXT_BUTTON).click()

    def select_date(self, dt: datetime):
        self.logger.info(f"Selecting Date : {dt.strftime('%d/%m/%Y')}")

        self.page.get_by_test_id(f"calendar-day-{dt.day}").click()

    def select_time(self, dt: datetime, popup: str):

        hour = str(int(dt.strftime("%I")))
        minute = str(int(dt.strftime("%M")))
        period = dt.strftime("%p")

        popup_locator = self.page.get_by_test_id(f"timepicker-popup-{popup}")

        self.logger.info(f"Selecting Hour : {hour}")
        popup_locator.get_by_test_id(
            f"timepicker-hour-option-{hour}"
        ).scroll_into_view_if_needed()
        popup_locator.get_by_test_id(f"timepicker-hour-option-{hour}").click()

        self.logger.info(f"Selecting Minute : {minute}")
        popup_locator.get_by_test_id(
            f"timepicker-minute-option-{minute}"
        ).scroll_into_view_if_needed()
        popup_locator.get_by_test_id(f"timepicker-minute-option-{minute}").click()

        self.logger.info(f"Selecting Period : {period}")
        popup_locator.get_by_test_id(f"timepicker-ampm-option-{period}").click()

    def set_open_datetime(self, dt: datetime):

        self.click_opens_on_date()
        self.select_date(dt)

        self.click_opens_time_picker()
        self.select_time(dt, "opens")

    def set_close_datetime(self, dt: datetime):

        self.click_closes_on_date()
        self.select_date(dt)

        self.click_closes_time_picker()
        self.select_time(dt, "closes")

    def configure_schedule(self, status="upcoming"):

        start, end = ScheduleHelper.get_schedule(status)

        self.logger.info(f"Start : {start.strftime('%d/%m/%Y %I:%M %p')}")

        self.logger.info(f"End   : {end.strftime('%d/%m/%Y %I:%M %p')}")

        self.set_open_datetime(start)
        self.set_close_datetime(end)