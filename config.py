# config.py
# Centralized test configuration. Update these values when your login credentials or environment changes.

import time

BASE_URL = "https://platform-poc.zdotapps.in/"
USER_EMAIL = "hyndavi.p@station-s.org"
USER_PASSWORD = "21"

USER_2_EMAIL = "bindhurani.k@station-s.org"
USER_2_PASSWORD = "12345678"

LOGIN_METHOD = "password"  # Options: "password", "otp"


DEFAULT_CORRECT_MARKS = 5
DEFAULT_WRONG_MARKS = 2

QUIZ_NAME_PREFIX = "Automation_Quiz"  # Prefix for quiz names created during automation tests

def get_quiz_name(prefix=QUIZ_NAME_PREFIX):
    # Generates a quiz name with the prefix and current timestamp (e.g., "Automation Quiz_1784531279")
    return f"{prefix}_{int(time.time())}"