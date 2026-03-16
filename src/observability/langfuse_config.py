"""Langfuse configuration and integration for observability."""

import os
import logging
from typing import Optional

from langfuse import Langfuse

logger = logging.getLogger(__name__)

# Import observe decorator from langfuse
try:
    from langfuse import observe
except ImportError:
    # Fallback decorator if not available
    def observe(name=None, **kwargs):
        def decorator(func):
            return func
        return decorator


class LangfuseManager:
    """Manages Langfuse initialization and tracing."""
    
    _instance: Optional['LangfuseManager'] = None
    _langfuse_client: Optional[Langfuse] = None
    _enabled: bool = False
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize Langfuse if credentials are available."""
        if not self._langfuse_client:
            self._initialize()
    
    def _initialize(self):
        """Initialize Langfuse client."""
        public_key = os.getenv("LANGFUSE_PUBLIC_KEY", "")
        secret_key = os.getenv("LANGFUSE_SECRET_KEY", "")
        base_url = os.getenv("LANGFUSE_BASE_URL", "https://cloud.langfuse.com")
        
        # Check if credentials are configured
        if not public_key or public_key.startswith("your_"):
            logger.info("Langfuse not configured - tracing disabled")
            self._enabled = False
            return
        
        if not secret_key or secret_key.startswith("your_"):
            logger.info("Langfuse not configured - tracing disabled")
            self._enabled = False
            return
        
        try:
            # Initialize Langfuse client
            self._langfuse_client = Langfuse(
                public_key=public_key,
                secret_key=secret_key,
                host=base_url
            )
            
            self._enabled = True
            logger.info("✅ Langfuse tracing enabled")
            
        except Exception as e:
            logger.warning(f"Failed to initialize Langfuse: {e}")
            self._enabled = False
    
    @property
    def enabled(self) -> bool:
        """Check if Langfuse is enabled."""
        return self._enabled
    
    @property
    def client(self) -> Optional[Langfuse]:
        """Get Langfuse client."""
        return self._langfuse_client
    
    def flush(self):
        """Flush pending traces to Langfuse."""
        if self._langfuse_client and self._enabled:
            try:
                self._langfuse_client.flush()
            except Exception as e:
                logger.error(f"Error flushing Langfuse traces: {e}")


# Global instance
langfuse_manager = LangfuseManager()


def get_langfuse_client():
    """Get Langfuse client."""
    return langfuse_manager.client


def is_tracing_enabled() -> bool:
    """Check if tracing is enabled."""
    return langfuse_manager.enabled


def flush_traces():
    """Flush pending traces."""
    langfuse_manager.flush()


# Export for easy use
__all__ = [
    'langfuse_manager',
    'get_langfuse_client',
    'is_tracing_enabled',
    'flush_traces',
    'observe'
]
