"""Shared interactions for offline browser acceptance tests."""


def close_home_welcome(page):
    # Existing helper auto-opens specifically at / on window.load. Dismiss it
    # explicitly for hero/navigation checks; helper interactions are tested below.
    page.wait_for_load_state('load')
    close = page.locator('#pnec-bot-close')
    if close.is_visible():
        close.click()
