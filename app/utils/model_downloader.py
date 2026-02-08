"""
Model Downloader Utility
Cross-platform model download manager with progress tracking and resume support.
"""

import os
import time
import hashlib
import requests
from pathlib import Path
from typing import Callable, Optional, Dict, List
from dataclasses import dataclass
from threading import Thread, Event


@dataclass
class DownloadProgress:
    """Download progress information."""
    downloaded_bytes: int
    total_bytes: int
    speed_mbps: float
    eta_seconds: int
    percentage: float
    status: str  # "downloading", "paused", "completed", "error"


class DownloadProgressCallback:
    """Callback interface for download progress updates."""

    def on_progress(self, progress: DownloadProgress):
        """Called when download progress updates."""
        pass

    def on_complete(self, success: bool, message: str):
        """Called when download completes or fails."""
        pass


class ModelDownloader:
    """
    Cross-platform model downloader with resume support and multiple source fallback.
    """

    CHUNK_SIZE = 8192  # 8KB chunks
    RETRY_ATTEMPTS = 3
    CONNECT_TIMEOUT = 30
    READ_TIMEOUT = 60

    def __init__(self, progress_callback: Optional[DownloadProgressCallback] = None):
        self.progress_callback = progress_callback
        self._cancel_event = Event()
        self._pause_event = Event()
        self._pause_event.set()  # Not paused by default
        self._current_thread: Optional[Thread] = None
        self._temp_file: Optional[Path] = None

    def download(self, url: str, destination: Path, expected_size: Optional[int] = None,
                 resume: bool = True) -> bool:
        """
        Download a file with progress tracking and resume support.

        Args:
            url: URL to download from
            destination: Final destination path
            expected_size: Expected file size in bytes (for verification)
            resume: Whether to resume partial downloads

        Returns:
            True if successful, False otherwise
        """
        self._cancel_event.clear()
        self._pause_event.set()

        destination = Path(destination)
        temp_path = destination.with_suffix(destination.suffix + ".tmp")
        self._temp_file = temp_path

        # Check for existing partial download
        resume_pos = 0
        if resume and temp_path.exists():
            resume_pos = temp_path.stat().st_size
            print(f"Resuming download from {resume_pos} bytes")

        attempt = 0
        while attempt < self.RETRY_ATTEMPTS:
            attempt += 1
            try:
                headers = {}
                if resume_pos > 0:
                    headers['Range'] = f'bytes={resume_pos}-'

                response = requests.get(
                    url,
                    headers=headers,
                    stream=True,
                    timeout=(self.CONNECT_TIMEOUT, self.READ_TIMEOUT),
                    allow_redirects=True
                )
                response.raise_for_status()

                # Get total size
                total_size = expected_size
                if 'Content-Length' in response.headers:
                    content_length = int(response.headers['Content-Length'])
                    if resume_pos > 0 and 'Content-Range' in response.headers:
                        # Server supports resume
                        total_size = content_length + resume_pos
                    else:
                        total_size = content_length + resume_pos

                # Open file for writing/appending
                mode = 'ab' if resume_pos > 0 else 'wb'
                downloaded = resume_pos
                last_update_time = time.time()
                last_update_bytes = resume_pos

                with open(temp_path, mode) as f:
                    for chunk in response.iter_content(chunk_size=self.CHUNK_SIZE):
                        if self._cancel_event.is_set():
                            self._notify_complete(False, "Download cancelled")
                            return False

                        # Wait if paused
                        self._pause_event.wait()

                        if chunk:
                            f.write(chunk)
                            downloaded += len(chunk)

                            # Update progress every 0.5 seconds
                            current_time = time.time()
                            if current_time - last_update_time >= 0.5:
                                speed = (downloaded - last_update_bytes) / (current_time - last_update_time) / 1024 / 1024
                                eta = int((total_size - downloaded) / (speed * 1024 * 1024)) if speed > 0 else 0
                                percentage = (downloaded / total_size * 100) if total_size else 0

                                progress = DownloadProgress(
                                    downloaded_bytes=downloaded,
                                    total_bytes=total_size or 0,
                                    speed_mbps=speed,
                                    eta_seconds=eta,
                                    percentage=percentage,
                                    status="downloading"
                                )
                                self._notify_progress(progress)

                                last_update_time = current_time
                                last_update_bytes = downloaded

                # Verify download if expected size is known
                if expected_size and temp_path.stat().st_size != expected_size:
                    self._notify_complete(False, f"Size mismatch: expected {expected_size}, got {temp_path.stat().st_size}")
                    return False

                # Move temp file to final destination
                if destination.exists():
                    destination.unlink()
                temp_path.rename(destination)

                self._notify_complete(True, "Download completed successfully")
                return True

            except requests.exceptions.RequestException as e:
                if attempt < self.RETRY_ATTEMPTS:
                    print(f"Download attempt {attempt} failed: {e}. Retrying...")
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    self._notify_complete(False, f"Download failed after {self.RETRY_ATTEMPTS} attempts: {e}")
                    return False
            except Exception as e:
                self._notify_complete(False, f"Unexpected error: {e}")
                return False

        return False

    def download_with_fallback(self, urls: List[Dict[str, any]], destination: Path,
                                expected_size: Optional[int] = None) -> bool:
        """
        Try downloading from multiple URLs in order of priority.

        Args:
            urls: List of URL dicts with 'url' and 'priority' keys
            destination: Final destination path
            expected_size: Expected file size in bytes

        Returns:
            True if any download succeeds
        """
        # Sort by priority
        sorted_urls = sorted(urls, key=lambda x: x.get('priority', 999))

        for url_info in sorted_urls:
            url = url_info['url']
            name = url_info.get('name', url)
            print(f"Trying download source: {name}")

            if self.download(url, destination, expected_size):
                return True

            if self._cancel_event.is_set():
                return False

        self._notify_complete(False, "All download sources failed")
        return False

    def pause(self):
        """Pause the download."""
        self._pause_event.clear()
        if self.progress_callback:
            progress = DownloadProgress(
                downloaded_bytes=0, total_bytes=0, speed_mbps=0,
                eta_seconds=0, percentage=0, status="paused"
            )
            self.progress_callback.on_progress(progress)

    def resume_download(self):
        """Resume a paused download."""
        self._pause_event.set()

    def cancel(self):
        """Cancel the download."""
        self._cancel_event.set()
        self._pause_event.set()  # Ensure thread isn't stuck waiting

    def cleanup(self):
        """Clean up temporary files."""
        if self._temp_file and self._temp_file.exists():
            try:
                self._temp_file.unlink()
            except OSError:
                pass

    def _notify_progress(self, progress: DownloadProgress):
        """Notify progress callback."""
        if self.progress_callback:
            try:
                self.progress_callback.on_progress(progress)
            except Exception as e:
                print(f"Progress callback error: {e}")

    def _notify_complete(self, success: bool, message: str):
        """Notify completion callback."""
        if self.progress_callback:
            try:
                self.progress_callback.on_complete(success, message)
            except Exception as e:
                print(f"Complete callback error: {e}")

    @staticmethod
    def verify_checksum(file_path: Path, expected_hash: str, algorithm: str = 'sha256') -> bool:
        """Verify file checksum."""
        if not file_path.exists():
            return False

        hash_obj = hashlib.new(algorithm)
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                hash_obj.update(chunk)

        return hash_obj.hexdigest().lower() == expected_hash.lower()

    @staticmethod
    def format_size(size_bytes: int) -> str:
        """Format byte size to human readable string."""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f} TB"

    @staticmethod
    def format_eta(seconds: int) -> str:
        """Format ETA in seconds to human readable string."""
        if seconds < 60:
            return f"{seconds}s"
        elif seconds < 3600:
            return f"{seconds // 60}m {seconds % 60}s"
        else:
            return f"{seconds // 3600}h {(seconds % 3600) // 60}m"
