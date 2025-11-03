"""
API package initialization for Notes Backend.

Exports:
- get_app: accessor to the FastAPI application instance
"""

# PUBLIC_INTERFACE
def get_app():
    """Return the FastAPI application instance."""
    from .main import app
    return app
