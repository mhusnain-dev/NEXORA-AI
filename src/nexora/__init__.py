"""NEXORA Phase 0 implementation.

Signals only. No order placement, wallet or withdrawal. Secrets are read from
environment variables only. TradingView remains the analytical source of truth;
this package contains foundations and data/harness code, not an indicator engine.
"""

__all__ = ["config", "data", "harness", "selftest", "browser", "logging_config"]
