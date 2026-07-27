import os

import pytest
from playwright.sync_api import sync_playwright

from utils.logger import setup_logger


MODE = os.getenv("MODE", "smoke")

RUN_FOLDER = os.getenv("RUN_FOLDER", "reports/latest")

os.makedirs(RUN_FOLDER, exist_ok=True)


@pytest.fixture(scope="session")
def report_directory():
    return RUN_FOLDER


@pytest.fixture(scope="session")
def execution_mode():
    return MODE


@pytest.fixture(scope="session")
def browser():
    with sync_playwright() as p:
        browser = p.chromium.launch(
            headless=False,
            args=["--start-maximized"]
        )
        yield browser
        browser.close()


@pytest.fixture
def context(browser, execution_mode, report_directory, request):

    if execution_mode == "debug":

        video_dir = os.path.join(
            report_directory,
            "videos"
        )

        os.makedirs(video_dir, exist_ok=True)

        context = browser.new_context(
            record_video_dir=video_dir,
            no_viewport=True
         )

        context.tracing.start(
            screenshots=True,
            snapshots=True,
            sources=True
        )

    else:

        context = browser.new_context(no_viewport=True)

        if execution_mode == "regression":
            context.tracing.start(
                screenshots=True,
                snapshots=True,
                sources=True
            )

    yield context

    if execution_mode == "debug":

        trace_dir = os.path.join(
            report_directory,
            "traces"
        )

        os.makedirs(trace_dir, exist_ok=True)

        context.tracing.stop(
            path=os.path.join(
                trace_dir,
                f"{request.node.name}.zip"
            )
        )

    elif execution_mode == "regression":

        if hasattr(request.node, "rep_call") and request.node.rep_call.failed:

            trace_dir = os.path.join(
                report_directory,
                "traces"
            )

            os.makedirs(trace_dir, exist_ok=True)

            context.tracing.stop(
                path=os.path.join(
                    trace_dir,
                    f"{request.node.name}.zip"
                )
            )

        else:
            context.tracing.stop()

    context.close()


@pytest.fixture
def page(context, request, logger):

    page = context.new_page()

    request.node.page = page

    logger.info(f"Started Test : {request.node.name}")

    yield page

    logger.info(f"Finished Test : {request.node.name}")

    page.close()
    
    

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):

    outcome = yield
    report = outcome.get_result()

    setattr(item, "rep_" + report.when, report)

    if report.when == "call" and report.failed:

        page = getattr(item, "page", None)

        if page:
            report_dir = RUN_FOLDER
            screenshot_dir = os.path.join(
                report_dir,
                "screenshots"
            )
            os.makedirs(screenshot_dir, exist_ok=True)
            try:
                page.screenshot(
                    path=os.path.join(
                        screenshot_dir,
                        f"{item.name}.png"
                    )
                )
            except Exception:
                pass
            
            
@pytest.fixture(scope="session")
def logger(report_directory):

    logger = setup_logger(report_directory)

    logger.info("========== Test Execution Started ==========")

    yield logger

    logger.info("========== Test Execution Finished ==========")


@pytest.fixture(scope="session")
def auth_storage_state(browser, report_directory, logger):
    state_file = os.path.join(report_directory, "auth_state.json")
    from config import BASE_URL
    from urllib.parse import urlparse
    import json

    base_host = urlparse(BASE_URL).netloc.split(":")[0]

    # Validate if saved auth_state exists, matches domain, and is still an active valid session
    if os.path.exists(state_file):
        try:
            with open(state_file, "r") as f:
                data = json.load(f)
            has_domain = any(base_host in c.get("domain", "") for c in data.get("cookies", [])) or \
                         any(base_host in o.get("origin", "") for o in data.get("origins", []))
            
            if has_domain:
                # Test session validity on target domain
                logger.info(f"Validating stored session for domain: {base_host}...")
                test_context = browser.new_context(storage_state=state_file, no_viewport=True)
                test_page = test_context.new_page()
                try:
                    test_page.goto(BASE_URL, timeout=15000)
                    # Check if session is active (not redirected back to login screen)
                    test_page.get_by_text("My Leagues").wait_for(state="visible", timeout=7000)
                    test_context.close()
                    logger.info(f"Active session verified successfully for {base_host}.")
                    return state_file
                except Exception:
                    logger.warning(f"Saved session for {base_host} expired or invalid. Purging auth_state.json for fresh login...")
                    test_context.close()
                    try:
                        os.remove(state_file)
                    except Exception:
                        pass
            else:
                logger.info(f"Stored auth state domain mismatch (expected {base_host}). Purging auth_state.json...")
                try:
                    os.remove(state_file)
                except Exception:
                    pass
        except Exception as e:
            logger.warning(f"Failed to parse stored auth_state.json: {e}. Regenerating fresh session...")
            if os.path.exists(state_file):
                try:
                    os.remove(state_file)
                except Exception:
                    pass

    # Perform fresh login & save new storage state
    logger.info(f"Initiating fresh login session on {BASE_URL}...")
    context = browser.new_context(no_viewport=True)
    page = context.new_page()
    
    from pages.lc_login import LoginPage
    from config import LOGIN_METHOD
    import sys
    
    login = LoginPage(page, logger)
    login.open()
    login.login_with_config()
    
    # Check if we landed on dashboard or if OTP verification is required
    login_method_lower = LOGIN_METHOD.lower()
    if login_method_lower == "password":
        logger.info("Waiting for dashboard to load (up to 30s)...")
        page.get_by_text("My Leagues").wait_for(state="visible", timeout=30000)
        logger.info("[Auth] Logged in directly using password.")
    else:
        try:
            page.get_by_text("My Leagues").wait_for(state="visible", timeout=5000)
            print("[Auth] Logged in directly (no OTP required).")
        except Exception:
            print("\n-----------------------------------------------------")
            print("[Auth] OTP verification screen detected.")
            print("Please check your email/device for the code.")
            print("-----------------------------------------------------\n")
            
            # Read from unredirected stdin to bypass pytest captured stdout/stdin
            sys.stdout.write("Enter OTP code: ")
            sys.stdout.flush()
            otp_code = sys.__stdin__.readline().strip()
            
            login.enter_otp(otp_code)
            
            # Wait up to 1 minute for dashboard
            page.get_by_text("My Leagues").wait_for(state="visible", timeout=60000)
            print("[Auth] Login completed successfully.")
        
    # Save the storage state
    os.makedirs(os.path.dirname(state_file), exist_ok=True)
    context.storage_state(path=state_file)
    context.close()
    
    return state_file


@pytest.fixture
def logged_in_context(browser, auth_storage_state, execution_mode, report_directory, request):
    if execution_mode == "debug":
        video_dir = os.path.join(report_directory, "videos")
        os.makedirs(video_dir, exist_ok=True)
        context = browser.new_context(
            storage_state=auth_storage_state,
            record_video_dir=video_dir,
            no_viewport=True
        )
        context.tracing.start(screenshots=True, snapshots=True, sources=True)
    else:
        context = browser.new_context(storage_state=auth_storage_state, no_viewport=True)
        if execution_mode == "regression":
            context.tracing.start(screenshots=True, snapshots=True, sources=True)
    yield context

    if execution_mode == "debug":
        trace_dir = os.path.join(report_directory, "traces")
        os.makedirs(trace_dir, exist_ok=True)
        context.tracing.stop(path=os.path.join(trace_dir, f"{request.node.name}.zip"))
    elif execution_mode == "regression":
        if hasattr(request.node, "rep_call") and request.node.rep_call.failed:
            trace_dir = os.path.join(report_directory, "traces")
            os.makedirs(trace_dir, exist_ok=True)
            context.tracing.stop(path=os.path.join(trace_dir, f"{request.node.name}.zip"))
        else:
            context.tracing.stop()
    context.close()


@pytest.fixture
def logged_in_page(logged_in_context, request, logger):
    page = logged_in_context.new_page()
    request.node.page = page
    logger.info(f"Started Test : {request.node.name}")
    yield page
    logger.info(f"Finished Test : {request.node.name}")
    page.close()


@pytest.fixture
def wizard_page(logged_in_page, logger):
    from pages.lc_home_page_logout import HomePage
    from pages.lc_myleagues import MyLeaguesPage
    from pages.lc_dashboard import DashboardPage
    from pages.lc_create_landing import CreateLandingPage

    from config import BASE_URL
    logged_in_page.goto(BASE_URL)
    home = HomePage(logged_in_page, logger)
    leagues = MyLeaguesPage(logged_in_page, logger)
    dashboard = DashboardPage(logged_in_page, logger)
    landing = CreateLandingPage(logged_in_page, logger)

    home.open_my_leagues()
    leagues.open_tournament_home()
    dashboard.click_create()
    landing.click_create_quiz()
    return logged_in_page