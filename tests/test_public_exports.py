from __future__ import annotations

import codevault


def test_new_public_exports() -> None:
    expected = (
        "ascii85_decode",
        "ascii85_encode",
        "collapse_whitespace",
        "is_valid_semver",
        "is_valid_slug",
        "iso_week_bounds",
        "omit_keys",
        "pick_keys",
        "relative_to_safe",
        "round_to_step",
        "sign_value",
        "split_camel_case",
        "strip_tracking_params",
    )
    for name in expected:
        assert hasattr(codevault, name), f"missing export: {name}"
