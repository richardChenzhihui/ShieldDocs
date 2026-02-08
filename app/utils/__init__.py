"""
Legal Anonymizer Pro - Utilities Package
Cross-platform utilities for model management and platform detection.
"""

from .model_downloader import ModelDownloader, DownloadProgressCallback, DownloadProgress
from .platform_utils import get_default_model_dir, get_settings_path, is_first_run, mark_first_run_complete

__all__ = [
    'ModelDownloader',
    'DownloadProgressCallback',
    'DownloadProgress',
    'get_default_model_dir',
    'get_settings_path',
    'is_first_run',
    'mark_first_run_complete'
]
