"""
Configuration for Google AI Mode Skill
Minimal config - no auth, no persistence needed
"""

from pathlib import Path
import os
import re
import sys


def _parse_proxy_for_chrome() -> str | None:
    """
    Resolve a proxy URL from the environment and convert it to the
    scheme://host:port form that Chromium's proxy server config expects.

    Chromium accepts: http, https, socks5 (NOT socks5h).
    We strip auth (Chrome rejects embedded credentials) and normalize
    `socks5h://` → `socks5://` (the `h` variant means DNS-over-proxy,
    which Chromium handles implicitly for socks5).

    Returns None if no usable proxy is set.
    """
    raw = (
        os.getenv("HTTPS_PROXY")
        or os.getenv("HTTP_PROXY")
        or os.getenv("all_proxy")
        or os.getenv("ALL_PROXY")
    )
    if not raw:
        return None

    raw = raw.strip().strip('"').strip("'")
    if not raw:
        return None

    # Normalize scheme: socks5h -> socks5 (Chrome doesn't support socks5h scheme)
    m = re.match(r'^(socks5h?)://', raw, re.IGNORECASE)
    if m:
        scheme = 'socks5'
        rest = raw[m.end():]
    elif '://' in raw:
        scheme, rest = raw.split('://', 1)
    else:
        # Bare host:port → assume http
        scheme, rest = 'http', raw

    # Drop credentials (Chrome rejects embedded user:pass)
    if '@' in rest:
        rest = rest.split('@', 1)[1]

    rest = rest.strip().rstrip('/')
    if not rest:
        return None

    return f"{scheme}://{rest}"


# Proxy for the browser to use when launching Chromium.
# Resolved from HTTPS_PROXY / ALL_PROXY at import time so the browser
# actually routes traffic through the same proxy curl/requests use.
# Set to None when no proxy is configured (e.g. in regions with direct access).
PROXY_SERVER = _parse_proxy_for_chrome()

# Paths
SKILL_DIR = Path(__file__).parent.parent
RESULTS_DIR = SKILL_DIR / "results"
LOGS_DIR = SKILL_DIR / "logs"

# Browser Profile - persistent context to avoid CAPTCHAs!
# Store in user's home directory for persistence across sessions
# Platform-specific cache directories:
# - Windows: %LOCALAPPDATA%\google-ai-mode-skill\chrome_profile
# - macOS: ~/Library/Caches/google-ai-mode-skill/chrome_profile
# - Linux: ~/.cache/google-ai-mode-skill/chrome_profile
if sys.platform == "win32":
    # Windows: Use AppData\Local
    BROWSER_PROFILE_DIR = Path(os.getenv("LOCALAPPDATA", Path.home() / "AppData" / "Local")) / "google-ai-mode-skill" / "chrome_profile"
elif sys.platform == "darwin":
    # macOS: Use ~/Library/Caches
    BROWSER_PROFILE_DIR = Path.home() / "Library" / "Caches" / "google-ai-mode-skill" / "chrome_profile"
else:
    # Linux/Unix: Use ~/.cache
    BROWSER_PROFILE_DIR = Path.home() / ".cache" / "google-ai-mode-skill" / "chrome_profile"

BROWSER_PROFILE_DIR.mkdir(parents=True, exist_ok=True)

# Browser Configuration
BROWSER_ARGS = [
    '--disable-blink-features=AutomationControlled',
    '--disable-dev-shm-usage',
    '--no-sandbox',
    '--no-first-run',
    '--no-default-browser-check',
    '--lang=en',  # CRITICAL: Must be 'en' not 'en-US' for UI language!
    '--disable-translate',  # Disable auto-translate popup
]

USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'

# Locale settings for consistent language
LOCALE = "en-US"
EXTRA_HTTP_HEADERS = {
    "Accept-Language": "en-US,en;q=0.9"
}

# Timeouts
PAGE_LOAD_TIMEOUT = 45000  # 45 seconds
AI_RESPONSE_TIMEOUT = 30    # 30 seconds
