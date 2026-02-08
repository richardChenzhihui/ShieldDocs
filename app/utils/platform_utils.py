"""
Platform Utilities
Cross-platform helper functions for paths and first-run detection.
"""

import platform
from pathlib import Path
from .model_downloader import ModelDownloader, DownloadProgressCallback, DownloadProgress


def get_default_model_dir():
    """Get the default model directory based on the operating system."""
    system = platform.system()
    if system == "Darwin":  # macOS
        model_dir = Path.home() / "Library/Application Support/LegalAnonymizer/models"
    elif system == "Windows":
        model_dir = Path.home() / "AppData/Local/LegalAnonymizer/models"
    else:  # Linux
        model_dir = Path.home() / ".local/share/legalanonymizer/models"
    return model_dir


def get_settings_path():
    """Get the settings file path based on the operating system."""
    system = platform.system()
    if system == "Darwin":  # macOS
        settings_dir = Path.home() / "Library/Application Support/LegalAnonymizer"
    elif system == "Windows":
        settings_dir = Path.home() / "AppData/Local/LegalAnonymizer"
    else:  # Linux
        settings_dir = Path.home() / ".config/legalanonymizer"

    settings_dir.mkdir(parents=True, exist_ok=True)
    return settings_dir / "settings.json"


def is_first_run():
    """Check if this is the first time the application is run."""
    from config import settings
    return settings.is_first_run()


def mark_first_run_complete():
    """Mark the first run as complete."""
    from config import settings
    settings.mark_first_run_complete()


__all__ = [
    'get_default_model_dir',
    'get_settings_path',
    'is_first_run',
    'mark_first_run_complete',
    'ModelDownloader',
    'DownloadProgressCallback',
    'DownloadProgress'
]
