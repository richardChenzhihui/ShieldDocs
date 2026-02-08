"""
ShieldDocs - GUI Package
Modern AI-powered interface for legal document anonymization (Glass Edition).
"""

from .main_window import MainWindow
from .onboarding import OnboardingDialog
from .model_manager import ModelManagerDialog

__all__ = [
    'MainWindow',
    'OnboardingDialog',
    'ModelManagerDialog'
]
