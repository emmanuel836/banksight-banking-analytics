"""Shared BankSight appearance tokens and theme-aware presentation helpers."""

THEMES = {
    "light": {
        "page": "#F4F7FB",
        "surface": "#FFFFFF",
        "surface_alt": "#E9EFF6",
        "text": "#152238",
        "muted": "#41536D",
        "border": "#8494A8",
        "accent": "#155E98",
        "button": "#164B75",
        "button_text": "#FFFFFF",
        "link": "#105F9C",
        "focus": "#7C3AED",
        "alert_info_bg": "#E5F2FF",
        "alert_info_text": "#153D65",
        "alert_success_bg": "#E7F6EF",
        "alert_success_text": "#14543A",
        "alert_warning_bg": "#FFF4D6",
        "alert_warning_text": "#674600",
        "alert_error_bg": "#FCE8E9",
        "alert_error_text": "#76252C",
        "chart_colors": ["#155E98", "#A63D40", "#157347", "#7048A8", "#9A5B00", "#147D86", "#9D3567", "#4D617A"],
        "chart_grid": "#D4DDE8",
    },
    "dark": {
        "page": "#0B1220",
        "surface": "#121E30",
        "surface_alt": "#1C2B40",
        "text": "#F3F6FC",
        "muted": "#C1CCDB",
        "border": "#71839A",
        "accent": "#9BCBFF",
        "button": "#28577F",
        "button_text": "#FFFFFF",
        "link": "#A5D2FF",
        "focus": "#D6B4FF",
        "alert_info_bg": "#17324C",
        "alert_info_text": "#D8ECFF",
        "alert_success_bg": "#163A30",
        "alert_success_text": "#C9F5DF",
        "alert_warning_bg": "#493712",
        "alert_warning_text": "#FFE8AE",
        "alert_error_bg": "#4B2029",
        "alert_error_text": "#FFD4D7",
        "chart_colors": ["#72B7FF", "#FF8A8A", "#66D19E", "#C0A0FF", "#FFC166", "#64D3DC", "#FF9ACA", "#C1CCDB"],
        "chart_grid": "#35465D",
    },
}


def contrast_ratio(foreground: str, background: str) -> float:
    """Return WCAG contrast ratio for two hex colors (useful in palette tests)."""
    def luminance(value: str) -> float:
        raw = value.lstrip("#")
        channels = [int(raw[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        linear = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
        return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]
    lum1, lum2 = sorted((luminance(foreground), luminance(background)), reverse=True)
    return (lum1 + 0.05) / (lum2 + 0.05)


def theme_css(mode: str) -> str:
    """Build shared CSS tokens for author content and Streamlit control surfaces."""
    palette = THEMES[mode]
    variables = "\n".join(f"--bs-{key.replace('_', '-')}: {value};" for key, value in palette.items() if key not in {"chart_colors"})
    return f"""<style>
:root {{ color-scheme: {mode}; {variables} }}
html, body, .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] {{
  background: var(--bs-page) !important; color: var(--bs-text) !important;
}}
[data-testid="stHeader"] {{ background: var(--bs-page) !important; }}
[data-testid="stSidebar"] {{ background: var(--bs-surface) !important; border-right: 1px solid var(--bs-border); }}
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp li,
.stApp label, .stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stWidgetLabel"] {{
  color: var(--bs-text) !important;
}}
.stApp [data-testid="stCaptionContainer"] {{ color: var(--bs-muted) !important; }}
.stApp [data-testid="stMetric"] {{ background: var(--bs-surface) !important; border: 1px solid var(--bs-border) !important; border-radius: 0.7rem; padding: 0.85rem; }}
.stApp [data-testid="stMetricLabel"], .stApp [data-testid="stMetricLabel"] * {{ color: var(--bs-muted) !important; font-weight: 600 !important; }}
.stApp [data-testid="stMetricValue"], .stApp [data-testid="stMetricValue"] * {{ color: var(--bs-text) !important; font-weight: 700 !important; font-size: clamp(1rem, 1.25vw, 1.2rem) !important; line-height: 1.25 !important; white-space: normal !important; overflow-wrap: anywhere !important; overflow: visible !important; text-overflow: clip !important; }}
.stApp button {{ color: var(--bs-button-text) !important; background-color: var(--bs-button) !important; border-color: var(--bs-border) !important; font-weight: 600 !important; }}
.stApp button:hover {{ filter: brightness(1.12); }}
.stApp button:disabled {{ color: var(--bs-muted) !important; background-color: var(--bs-surface-alt) !important; opacity: 1 !important; }}
.stApp .modebar {{ background-color: var(--bs-surface-alt) !important; border: 1px solid var(--bs-border); border-radius: 0.4rem; padding: 0.15rem; }}
.stApp .modebar .modebar-btn {{ color: var(--bs-text) !important; background-color: var(--bs-surface-alt) !important; border: 1px solid transparent !important; opacity: 1 !important; }}
.stApp .modebar .modebar-btn svg, .stApp .modebar .modebar-btn path {{ fill: var(--bs-text) !important; color: var(--bs-text) !important; opacity: 1 !important; }}
.stApp .modebar .modebar-btn:hover, .stApp .modebar .modebar-btn.active {{ background-color: var(--bs-page) !important; border-color: var(--bs-border) !important; }}
.stApp .modebar .modebar-btn:focus-visible {{ outline: 3px solid var(--bs-focus) !important; outline-offset: 1px !important; }}
.stApp .modebar .modebar-btn:disabled {{ color: var(--bs-muted) !important; background-color: var(--bs-surface-alt) !important; opacity: 1 !important; }}
.stApp button:focus-visible, .stApp input:focus-visible, .stApp [role="combobox"]:focus-visible {{ outline: 3px solid var(--bs-focus) !important; outline-offset: 2px !important; }}
.stApp input, .stApp textarea, .stApp [role="combobox"], .stApp [data-baseweb="select"] > div {{
  color: var(--bs-text) !important; background-color: var(--bs-surface) !important; border-color: var(--bs-border) !important;
}}
[role="listbox"], [role="option"], [role="tooltip"] {{ color: var(--bs-text) !important; background-color: var(--bs-surface) !important; }}
[role="option"]:hover {{ background-color: var(--bs-surface-alt) !important; }}
[role="alert"], [data-testid="stJson"] {{ color: var(--bs-text) !important; background-color: var(--bs-surface-alt) !important; }}
[role="alert"] * {{ color: var(--bs-text) !important; }}
.stApp a {{ color: var(--bs-link) !important; }}
.stApp [data-testid="stAlert"] {{ border: 1px solid var(--bs-border); }}
.stApp [data-testid="stExpander"] {{ background: var(--bs-surface) !important; border-color: var(--bs-border) !important; }}
.stApp [data-testid="stDataFrame"] {{ border: 1px solid var(--bs-border); border-radius: 0.5rem; }}
</style>"""


def style_dataframe(frame, mode: str):
    """Apply compact theme-specific foreground and surface colors to a dataframe."""
    palette = THEMES[mode]
    styles = [
        {"selector": "th", "props": [("background-color", palette["surface_alt"]), ("color", palette["text"]), ("border-color", palette["border"])]},
        {"selector": "td", "props": [("background-color", palette["surface"]), ("color", palette["text"]), ("border-color", palette["border"])]},
        {"selector": "tbody tr:nth-child(even) td", "props": [("background-color", palette["surface_alt"]), ("color", palette["text"])]},
        {"selector": "", "props": [("color", palette["text"]), ("background-color", palette["surface"])]},
    ]
    return frame.style.set_table_styles(styles)


def style_plotly(fig, mode: str):
    """Apply consistent theme-aware text, surfaces, axes, and chart colors."""
    palette = THEMES[mode]
    fig.update_layout(
        template="plotly_dark" if mode == "dark" else "plotly_white",
        paper_bgcolor=palette["surface"], plot_bgcolor=palette["surface"],
        font={"color": palette["text"], "size": 13, "family": "Arial, sans-serif"},
        title_font={"color": palette["text"], "size": 17},
        legend={"font": {"color": palette["text"]}},
        colorway=palette["chart_colors"],
        margin={"t": 60, "r": 24, "b": 48, "l": 56},
    )
    fig.update_xaxes(color=palette["text"], gridcolor=palette["chart_grid"], linecolor=palette["border"], title_font_color=palette["text"], tickfont_color=palette["text"], zerolinecolor=palette["chart_grid"])
    fig.update_yaxes(color=palette["text"], gridcolor=palette["chart_grid"], linecolor=palette["border"], title_font_color=palette["text"], tickfont_color=palette["text"], zerolinecolor=palette["chart_grid"])
    return fig
