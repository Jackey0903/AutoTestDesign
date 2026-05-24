from __future__ import annotations

from typing import Any

from .models import StructuredRequirement


def synthesize_expected_result(requirement: StructuredRequirement, test_data: dict[str, Any]) -> str:
    """Generate an expected result from requirement intent and concrete test data."""
    data = {key: value for key, value in test_data.items()}
    text = requirement.requirement.raw_text.lower()

    if data.get("account_status") in {"locked", "disabled"}:
        return "Login is rejected and the user sees an account-status error without a session being created."
    if data.get("failed_attempt_count") in {3, "3"} or data.get("attempt_number") in {3, "3"}:
        return "The account is locked after the third failed login and future login attempts are rejected."
    if data.get("session") == "expired":
        return "The protected resource request is rejected and the user is redirected to the login page."
    if data.get("action") == "logout":
        return "The session is invalidated and the dashboard is no longer accessible until login."
    if data.get("valid_credentials") is True:
        return "The user is authenticated, a session is created, and the dashboard is displayed."
    if data.get("valid_credentials") is False:
        return "The login attempt is rejected, an error message is displayed, and no authenticated session is created."
    if data.get("username_class") in {"empty", "too_short", "too_long", "malformed"}:
        return "The username is rejected by validation and the login request is not authenticated."
    if data.get("password_class") in {"empty", "too_short", "too_long", "malformed"}:
        return "The password is rejected by validation and the login request is not authenticated."

    if "redirect" in text and "dashboard" in text:
        return "The system redirects the user to the dashboard when the stated condition is satisfied."
    if "lock" in text:
        return "The system prevents further authentication attempts for the locked account."
    if "reject" in text or "invalid" in text:
        return "The system rejects the request and displays a clear validation or authentication error."
    return "The observable system behavior matches the expected action defined by the requirement."

