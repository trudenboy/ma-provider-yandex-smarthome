"""Regression tests for the ya-passport-auth host allow-list."""

from __future__ import annotations

from ya_passport_auth import ClientConfig


def test_regional_yandex_hosts_are_allowed() -> None:
    """Regional Yandex domains and their auth subtrees pass the default allow-list."""
    config = ClientConfig()
    for host in (
        "yandex.uz",
        "passport.yandex.uz",
        "sso.passport.yandex.kz",
        "yandex.by",
        "www.yandex.com.tr",
    ):
        assert config.is_host_allowed(host)
    assert not config.is_host_allowed("evilyandex.uz")


def test_extra_allowed_hosts_keeps_defaults_and_adds_dialogs() -> None:
    """Smarthome's extra dialogs host is allowed alongside the regional defaults."""
    config = ClientConfig(extra_allowed_hosts=frozenset({"dialogs.yandex.ru"}))
    assert config.is_host_allowed("dialogs.yandex.ru")
    assert config.is_host_allowed("passport.yandex.uz")
