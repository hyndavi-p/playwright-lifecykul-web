class BasePage:

    def __init__(self, page, logger):
        self.page = page
        self.logger = logger

    def click(self, locator):
        self.logger.info("Clicking element")
        locator.wait_for(state="visible")
        locator.click()

    def fill(self, locator, text):
        self.logger.info(f"Entering : {text}")
        locator.wait_for(state="visible")
        locator.fill(text)

    def upload_file(self, locator, file_path):
        self.logger.info(f"Uploading : {file_path}")
        locator.set_input_files(file_path)

    def wait_for_visible(self, locator):
        locator.wait_for(state="visible")

    def is_visible(self, locator):
        return locator.is_visible()

    def get_text(self, locator):
        return locator.inner_text()

    def press(self, locator, key):
        self.logger.info(f"Pressing : {key}")
        locator.press(key)

    def hover(self, locator):
        self.logger.info("Hovering over element")
        locator.hover()

    def select_option(self, locator, value):
        self.logger.info(f"Selecting : {value}")
        locator.select_option(value)

    def check(self, locator):
        self.logger.info("Checking checkbox")
        locator.check()

    def uncheck(self, locator):
        self.logger.info("Unchecking checkbox")
        locator.uncheck()

    def clear(self, locator):
        self.logger.info("Clearing textbox")
        locator.clear()
        
    def double_click(self, locator):
        self.logger.info("Double Clicking element")
        locator.dblclick()

    def press(self, locator, key):
        self.logger.info(f"Pressing {key}")
        locator.press(key)

    def scroll_into_view(self, locator):
        locator.scroll_into_view_if_needed()