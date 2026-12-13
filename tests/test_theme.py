from src.visualization.theme import THEMES, contrast_ratio, theme_css


def test_theme_text_buttons_and_alerts_meet_aa_contrast():
    for palette in THEMES.values():
        assert contrast_ratio(palette["text"], palette["page"]) >= 4.5
        assert contrast_ratio(palette["muted"], palette["surface"]) >= 4.5
        assert contrast_ratio(palette["button_text"], palette["button"]) >= 4.5
        for kind in ("info", "success", "warning", "error"):
            assert contrast_ratio(palette[f"alert_{kind}_text"], palette[f"alert_{kind}_bg"]) >= 4.5


def test_theme_css_defines_mode_and_focus_state():
    light = theme_css("light")
    dark = theme_css("dark")
    assert "color-scheme: light" in light
    assert "color-scheme: dark" in dark
    assert "focus-visible" in light and "--bs-focus" in dark
    assert "text-overflow: clip" in light and "overflow-wrap: anywhere" in dark
    assert ".modebar .modebar-btn path" in light
    assert "fill: var(--bs-text)" in dark
