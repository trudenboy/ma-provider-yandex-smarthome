"""Translation coverage for the guided setup flow."""

from __future__ import annotations

import json
from pathlib import Path

from provider import setup_flow


def test_setup_flow_translation_keys_are_complete() -> None:
    """Every setup step and surfaced error has owner-provided English text."""
    strings = json.loads(
        Path(setup_flow.__file__).with_name("strings.json").read_text(encoding="utf-8")
    )

    assert set(strings["setup_flow"]) >= {
        "user",
        "registering",
        "skill_method",
        "skill_id",
        "creating_skill",
        "device_login",
        "skill_token",
        "fetching_otp",
        "cloud_otp",
        "cloud_confirm",
        "abort",
    }
    assert set(strings["errors"]) >= {
        "direct_requires_https",
        "skill_token_required",
        "no_borrowed_token",
    }
    assert "shown by Music Assistant" in strings["setup_flow"]["cloud_confirm"]["description"]


def test_connection_guidance_explains_existing_yaha_cloud_coexistence() -> None:
    """Connection mode descriptions explain coexistence with an existing Yaha Cloud / HA setup."""
    base = Path(setup_flow.__file__).parent
    strings = json.loads((base / "strings.json").read_text(encoding="utf-8"))
    ru = json.loads((base / "translations" / "ru_RU.json").read_text(encoding="utf-8"))

    for data in (strings, ru):
        description = data["config_entries"]["connection_type"]["description"]
        user_description = data["setup_flow"]["user"]["description"]
        for needle in ("Yaha Cloud", "Cloud Plus", "Home Assistant"):
            assert needle in description
            assert needle in user_description
