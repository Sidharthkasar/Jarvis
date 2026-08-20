"""Tests for core/command_parser.py — pure text-in, Intent-out, no side effects."""

from core.command_parser import parse_command
from core.intent import IntentName


def test_open_notepad():
    intent = parse_command("open notepad")
    assert intent.name == IntentName.OPEN_APPLICATION
    assert intent.arguments["application"] == "notepad"


def test_open_application_with_politeness_stripped():
    intent = parse_command("Please open calculator")
    assert intent.name == IntentName.OPEN_APPLICATION
    assert intent.arguments["application"] == "calculator"


def test_open_website_explicit():
    intent = parse_command("open website youtube")
    assert intent.name == IntentName.OPEN_WEBSITE
    assert intent.arguments["site"] == "youtube"
    assert intent.arguments["url"] == "https://www.youtube.com"


def test_open_website_shorthand():
    intent = parse_command("open google")
    assert intent.name == IntentName.OPEN_WEBSITE
    assert intent.arguments["site"] == "google"


def test_create_folder():
    intent = parse_command("create folder Python Projects")
    assert intent.name == IntentName.CREATE_FOLDER
    assert intent.arguments["name"] == "python projects"


def test_create_folder_with_location():
    intent = parse_command("create folder Test on desktop")
    assert intent.name == IntentName.CREATE_FOLDER
    assert intent.arguments["location"] == "desktop"


def test_take_screenshot():
    intent = parse_command("take screenshot")
    assert intent.name == IntentName.TAKE_SCREENSHOT


def test_system_information():
    intent = parse_command("system information")
    assert intent.name == IntentName.SYSTEM_INFORMATION


def test_unknown_command():
    intent = parse_command("do a backflip")
    assert intent.name == IntentName.UNKNOWN


def test_empty_input():
    intent = parse_command("")
    assert intent.name == IntentName.UNKNOWN


def test_exit_command():
    intent = parse_command("exit")
    assert intent.name == IntentName.EXIT


def test_unknown_application_not_matched():
    # "open" is a known trigger word, but an unregistered app name should
    # not be routed to OPEN_APPLICATION with a made-up target.
    intent = parse_command("open some random unregistered app")
    assert intent.name == IntentName.UNKNOWN
