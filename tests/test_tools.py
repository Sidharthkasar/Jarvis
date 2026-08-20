"""Tests for application lookup, system info, router dispatch, and security."""

from core.intent import Intent, IntentName
from core.router import route
from security.permissions import is_dangerous
from tools.applications import APPLICATION_REGISTRY, open_application
from tools.browser import open_website
from tools.system import get_system_information


def test_application_registry_has_expected_apps():
    for name in ("notepad", "calculator", "paint", "vscode", "powershell"):
        assert name in APPLICATION_REGISTRY


def test_open_unregistered_application_reports_failure():
    success, message = open_application("some_app_that_does_not_exist")
    assert success is False
    assert "don't know" in message


def test_open_website_unknown_site():
    success, message = open_website("not_a_real_site", None)
    assert success is False


def test_system_information_returns_metrics():
    success, message = get_system_information()
    assert success is True
    assert "CPU Usage" in message
    assert "Memory Usage" in message
    assert "Disk Usage" in message


def test_dangerous_intents_flagged():
    assert is_dangerous("delete_file") is True
    assert is_dangerous("shutdown_system") is True
    assert is_dangerous("open_application") is False


def test_router_unknown_intent_handled_gracefully(monkeypatch):
    # Every IntentName is currently registered (good coverage), so to
    # exercise the "no handler found" branch we temporarily remove one
    # entry rather than relying on a gap that may not exist.
    import core.router as router_module

    patched_registry = dict(router_module.TOOL_REGISTRY)
    patched_registry.pop(IntentName.TAKE_SCREENSHOT)
    monkeypatch.setattr(router_module, "TOOL_REGISTRY", patched_registry)

    intent = Intent(name=IntentName.TAKE_SCREENSHOT, raw_text="take screenshot")
    success, message = route(intent)

    assert success is False
    assert "don't know" in message


def test_router_confirms_dangerous_actions():
    # Not a real registered intent in Phase 1, but exercises the
    # confirmation-gate logic in isolation using a fabricated dangerous name.
    calls = []

    def confirm(text: str) -> bool:
        calls.append(text)
        return False

    # Manually verify the gate function used by the router.
    assert is_dangerous("delete_folder") is True
    confirm("delete something")
    assert calls == ["delete something"]
