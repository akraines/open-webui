"""
URL Whitelist Validator for Direct Connections

This module provides validation for model base URLs against an allowlist,
enabling organizations to restrict which endpoints users can connect to
while still allowing user-provided API keys.

Environment Variable:
    ALLOWED_DIRECT_CONNECTION_URLS: Comma-separated list of allowed URLs
    
Example:
    ALLOWED_DIRECT_CONNECTION_URLS=https://internal-gateway.com/v1,https://backup.com/v1
"""

import os
from fastapi import HTTPException
from typing import Optional, List


def get_allowed_urls() -> Optional[List[str]]:
    """
    Get list of allowed direct connection URLs from environment variable.
    
    Returns:
        List of allowed URLs, or None if no restrictions are configured
    """
    urls_str = os.getenv("ALLOWED_DIRECT_CONNECTION_URLS", "")
    if not urls_str:
        return None  # No restrictions if not configured
    return [url.strip() for url in urls_str.split(",") if url.strip()]


def is_url_allowed(url: str) -> bool:
    """
    Check if a URL is in the allowed whitelist.
    
    Args:
        url: The URL to validate
        
    Returns:
        True if URL is allowed or no whitelist is configured, False otherwise
    """
    allowed_urls = get_allowed_urls()
    
    # If no whitelist configured, allow all URLs (backwards compatible)
    if allowed_urls is None:
        return True
    
    # Normalize URL for comparison (remove trailing slashes)
    url_normalized = url.rstrip("/")
    
    # Check if URL matches any allowed pattern
    for allowed in allowed_urls:
        allowed_normalized = allowed.rstrip("/")
        # Allow exact match or if URL starts with allowed (for /v1 suffixes etc)
        if url_normalized == allowed_normalized or url_normalized.startswith(
            allowed_normalized + "/"
        ):
            return True
    
    return False


def validate_model_url(url: Optional[str], model_id: str) -> None:
    """
    Validate that a model's base URL is in the allowed whitelist.
    
    Args:
        url: The base URL to validate
        model_id: The model ID (for error messages)
        
    Raises:
        HTTPException: If URL is not in the whitelist (HTTP 403)
    """
    if not url:
        return  # No URL to validate
    
    if not is_url_allowed(url):
        allowed_urls = get_allowed_urls()
        allowed_list = ", ".join(allowed_urls) if allowed_urls else "none"
        raise HTTPException(
            status_code=403,
            detail=f"Direct connections are restricted to allowed endpoints only. Allowed endpoints: {allowed_list}",
        )