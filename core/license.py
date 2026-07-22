"""Free-tier limits + Gumroad license key verification.

Configure via Streamlit secrets or environment variables:
    GUMROAD_PRODUCT_ID  - the product ID from your Gumroad product settings
    FREE_REPORTS        - free reports per session (default 3)

Gumroad docs: https://gumroad.com/help/article/76-license-keys
"""
from __future__ import annotations

import os

import requests

GUMROAD_VERIFY_URL = "https://api.gumroad.com/v2/licenses/verify"
DEFAULT_FREE_REPORTS = 3


def get_free_limit() -> int:
    try:
        return int(os.environ.get("FREE_REPORTS", DEFAULT_FREE_REPORTS))
    except ValueError:
        return DEFAULT_FREE_REPORTS


def get_product_id() -> str:
    """Read product id from env var or Streamlit secrets (if available)."""
    pid = os.environ.get("GUMROAD_PRODUCT_ID", "")
    if pid:
        return pid
    try:
        import streamlit as st
        return st.secrets.get("GUMROAD_PRODUCT_ID", "")
    except Exception:
        return ""


def verify_license(license_key: str) -> tuple[bool, str]:
    """Verify a license key against Gumroad. Returns (valid, message)."""
    license_key = (license_key or "").strip()
    if not license_key:
        return False, "Please enter a license key."

    product_id = get_product_id()
    if not product_id:
        return False, ("License verification is not configured yet. "
                       "Set GUMROAD_PRODUCT_ID in secrets/environment.")
    try:
        resp = requests.post(
            GUMROAD_VERIFY_URL,
            data={"product_id": product_id, "license_key": license_key,
                  "increment_uses_count": "false"},
            timeout=10,
        )
        data = resp.json()
    except Exception:
        return False, "Could not reach the license server. Try again in a moment."

    if not data.get("success"):
        return False, "Invalid license key. Check your Gumroad receipt email."

    purchase = data.get("purchase", {})
    if purchase.get("refunded") or purchase.get("chargebacked"):
        return False, "This license was refunded and is no longer active."
    if purchase.get("subscription_ended_at") or purchase.get("subscription_cancelled_at") \
            or purchase.get("subscription_failed_at"):
        return False, "This subscription is no longer active."

    email = purchase.get("email", "")
    return True, f"License activated{f' for {email}' if email else ''}. Enjoy unlimited reports!"
