"""
Security utilities
"""

from fastapi import HTTPException, status
from datetime import datetime, timedelta
from typing import Optional
import hashlib
import secrets
import logging

logger = logging.getLogger(__name__)

# Simple API key management (in production, use proper key management)
VALID_API_KEYS = {
    "sk_test_abc123def456": "test_user",
    "sk_prod_xyz789uvw012": "prod_user"
}


def generate_api_key(prefix: str = "sk") -> str:
    """Generate a new API key"""
    random_token = secrets.token_urlsafe(32)
    return f"{prefix}_{''.join(c for c in random_token if c.isalnum())}"


def verify_api_key(api_key: str) -> dict:
    """Verify API key"""
    if api_key not in VALID_API_KEYS:
        logger.warning(f"Invalid API key attempt: {api_key[:10]}...")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key"
        )
    
    return {
        "api_key": api_key,
        "user": VALID_API_KEYS[api_key],
        "verified_at": datetime.utcnow()
    }


def hash_api_key(api_key: str) -> str:
    """Hash API key for storage"""
    return hashlib.sha256(api_key.encode()).hexdigest()
