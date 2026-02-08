"""
Model Manager Dialog
Built-in model download with progress tracking and source selection.
"""

import os
import threading
import customtkinter as ctk
from pathlib import Path
from typing import Callable, Optional
from .styles import Colors, Fonts, Dimensions, Styles
from config import settings, AVAILABLE_MODELS, DEFAULT_MODEL_ID, get_model_dir
from utils import ModelDownloader, DownloadProgressCallback, DownloadProgress


class ModelManagerDialog(ctk.CTkToplevel, DownloadProgressCallback):
    """Dialog for downloading and managing AI models."""

    def __init__(self, master, on_complete: Optional[Callable[[], None]] = None, on_switch_model: Optional[Callable[[str], None]] = None):
        ctk.CTkToplevel.__init__(self, master)
        DownloadProgressCallback.__init__(self)

        self.on_complete = on_complete
        self.on_switch_model = on_switch_model
        self.downloader = ModelDownloader(progress_callback=self)
        self.is_downloading = False
        self.current_model_id = settings.get_current_model_id()

        # Window configuration
        self.title("Model Manager")
        self.geometry("700x600")
        self.resizable(False, False)
        self.transient(master)

        # Center the window and ensure it's on top
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (700 // 2)
        y = (self.winfo_screenheight() // 2) - (600 // 2)
        self.geometry(f"+{x}+{y}")
        self.focus_set()
        self.lift()

        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        self._create_header()
        self._create_content()
        self._create_buttons()

        # Check existing models
        self._refresh_model_list()

    def _create_header(self):
        """Create dialog header."""
        header = ctk.CTkFrame(self, fg_color="transparent")
        header.grid(row=0, column=0, padx=32, pady=(24, 12), sticky="ew")

        ctk.CTkLabel(
            header,
            text="🧠",
            font=ctk.CTkFont(size=36)
        ).pack()

        ctk.CTkLabel(
            header,
            text="AI Model Management",
            font=Fonts.title_small(),
            text_color=Colors.TEXT_PRIMARY
        ).pack(pady=(12, 4))

        self.header_subtitle = ctk.CTkLabel(
            header,
            text="Manage downloaded models or download new ones",
            font=Fonts.body(),
            text_color=Colors.TEXT_SECONDARY
        )
        self.header_subtitle.pack()

    def _create_content(self):
        """Create main content area with model list."""
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.grid(row=1, column=0, padx=32, pady=8, sticky="nsew")
        content.grid_columnconfigure(0, weight=1)
        content.grid_rowconfigure(0, weight=1)

        # Models list container
        self.models_container = ctk.CTkScrollableFrame(
            content,
            fg_color="transparent",
            corner_radius=0
        )
        self.models_container.pack(fill="both", expand=True)

        # Progress section
        self.progress_frame = ctk.CTkFrame(content, fg_color="transparent")
        self.progress_frame.pack(fill="x", pady=(8, 0))
        self.progress_frame.pack_forget()

        self.progress_bar = ctk.CTkProgressBar(self.progress_frame, **Styles.PROGRESS_BAR)
        self.progress_bar.pack(fill="x")
        self.progress_bar.set(0)

        self.status_label = ctk.CTkLabel(
            self.progress_frame,
            text="Preparing download...",
            font=Fonts.body_small(),
            text_color=Colors.TEXT_SECONDARY
        )
        self.status_label.pack(anchor="w", pady=(8, 0))

        self.speed_label = ctk.CTkLabel(
            self.progress_frame,
            text="",
            font=Fonts.caption(),
            text_color=Colors.TEXT_TERTIARY
        )
        self.speed_label.pack(anchor="w")

        # Status message
        self.message_label = ctk.CTkLabel(
            content,
            text="",
            font=Fonts.body_small(),
            text_color=Colors.TEXT_SECONDARY,
            wraplength=600
        )
        self.message_label.pack(pady=(8, 0))

    def _create_buttons(self):
        """Create action buttons."""
        button_frame = ctk.CTkFrame(self, fg_color="transparent")
        button_frame.grid(row=2, column=0, padx=32, pady=(12, 24), sticky="ew")

        # Close button
        self.close_btn = ctk.CTkButton(
            button_frame,
            text="Close",
            command=self._on_cancel,
            fg_color="transparent",
            hover_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_PRIMARY,
            font=Fonts.body(),
            width=100,
            height=40
        )
        self.close_btn.pack(side="right")

    def _refresh_model_list(self):
        """Refresh the list of models."""
        # Clear existing widgets
        for widget in self.models_container.winfo_children():
            widget.destroy()

        # Scan for all .gguf files in the models directory
        model_dir = get_model_dir()
        found_files = []
        if model_dir.exists():
            found_files = list(model_dir.glob("*.gguf"))
            print(f"[DEBUG] Found {len(found_files)} .gguf files in {model_dir}:")
            for f in found_files:
                size_mb = f.stat().st_size / (1024 * 1024)
                print(f"  - {f.name} ({size_mb:.1f} MB)")

        # Auto-detect models from found files
        for file_path in found_files:
            file_name_lower = file_path.name.lower()
            for model_id, model_config in AVAILABLE_MODELS.items():
                # Check if filename matches (case-insensitive, ignoring dashes)
                expected_name = model_config["filename"].lower().replace("-", "")
                actual_name = file_name_lower.replace("-", "")
                if expected_name == actual_name or model_id.replace("-", "") in file_name_lower:
                    if not settings.is_model_downloaded(model_id):
                        print(f"[DEBUG] Auto-detected {model_id} from file: {file_path.name}")
                        settings.set_model_downloaded(model_id, True)

        # Create a card for each model, skipping custom
        for model_id, model_config in AVAILABLE_MODELS.items():
            if model_id != "custom":
                self._create_model_card(model_id, model_config)

    def _create_model_card(self, model_id: str, model_config: dict):
        """Create a card for a model."""
        status = settings.get_model_status(model_id)
        is_active = model_id == self.current_model_id
        is_downloaded = status["downloaded"]

        # Card frame - CC Switch style
        if is_active:
            card = ctk.CTkFrame(
                self.models_container,
                **Styles.CARD,
                border_width=2,
                border_color=Colors.BRAND
            )
        else:
            card = ctk.CTkFrame(
                self.models_container,
                **Styles.CARD
            )
        card.pack(fill="x", pady=(0, 12), padx=4)
        card.model_id = model_id

        # Content frame
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="x", padx=16, pady=16)

        # Left side: Model info
        info_frame = ctk.CTkFrame(content, fg_color="transparent")
        info_frame.pack(side="left", fill="y", expand=True)

        # Model name and badge row
        name_row = ctk.CTkFrame(info_frame, fg_color="transparent")
        name_row.pack(anchor="w")

        # Type badge
        type_color = "#34C759" if model_config["type"] == "lightweight" else "#007AFF"
        type_text = "Light" if model_config["type"] == "lightweight" else "Standard"

        badge = ctk.CTkLabel(
            name_row,
            text=type_text,
            font=Fonts.caption_medium(),
            text_color="white",
            fg_color=type_color,
            corner_radius=6,
            width=40
        )
        badge.pack(side="left", padx=(0, 8))

        # Model name
        name = ctk.CTkLabel(
            name_row,
            text=model_config["name"],
            font=Fonts.headline(),
            text_color=Colors.TEXT_PRIMARY
        )
        name.pack(side="left")

        # Active indicator
        if is_active:
            active_label = ctk.CTkLabel(
                name_row,
                text="● Active",
                font=Fonts.caption_medium(),
                text_color=Colors.BRAND
            )
            active_label.pack(side="left", padx=(8, 0))

        # Description
        desc = ctk.CTkLabel(
            info_frame,
            text=model_config["description"],
            font=Fonts.body_small(),
            text_color=Colors.TEXT_SECONDARY
        )
        desc.pack(anchor="w", pady=(4, 0))

        # Size and status
        size_text = model_config["size"]
        if is_downloaded:
            status_text = f"{size_text} • Downloaded"
            status_color = Colors.SUCCESS
        else:
            status_text = f"{size_text} • Not Downloaded"
            status_color = Colors.TEXT_TERTIARY

        status_label = ctk.CTkLabel(
            info_frame,
            text=status_text,
            font=Fonts.caption(),
            text_color=status_color
        )
        status_label.pack(anchor="w", pady=(4, 0))

        # Right side: Action buttons
        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(side="right", fill="y")

        if is_downloaded:
            if is_active:
                # Already active
                ctk.CTkLabel(
                    btn_frame,
                    text="✓ In Use",
                    font=Fonts.body_small(),
                    text_color=Colors.SUCCESS
                ).pack(pady=8)
            else:
                # Can switch to this model
                switch_btn = ctk.CTkButton(
                    btn_frame,
                    text="Switch",
                    command=lambda mid=model_id: self._on_switch_model(mid),
                    fg_color=Colors.BRAND,
                    hover_color=Colors.BRAND_HOVER,
                    text_color=Colors.TEXT_WHITE,
                    font=Fonts.button_small(),
                    width=80,
                    height=32,
                    corner_radius=16
                )
                switch_btn.pack(pady=4)
        else:
            # Need to download
            download_btn = ctk.CTkButton(
                btn_frame,
                text="Download",
                command=lambda mid=model_id: self._on_download_model(mid),
                    fg_color=Colors.BRAND,
                    hover_color=Colors.BRAND_HOVER,
                    text_color=Colors.TEXT_WHITE,
                    font=Fonts.button_small(),
                    width=80,
                    height=32,
                    corner_radius=16
            )
            download_btn.pack(pady=4)

            # Local model button
            local_btn = ctk.CTkButton(
                btn_frame,
                text="Local File",
                command=lambda mid=model_id: self._on_local_model(mid),
                fg_color="transparent",
                hover_color=Colors.BG_PRIMARY,
                text_color=Colors.TEXT_SECONDARY,
                font=Fonts.button_small(),
                width=80,
                height=28
            )
            local_btn.pack(pady=(4, 0))

        return card

    def _on_switch_model(self, model_id: str):
        """Switch to a different model."""
        if settings.switch_model(model_id):
            self.current_model_id = model_id
            self._refresh_model_list()
            self.message_label.configure(
                text=f"✓ Switched to {AVAILABLE_MODELS[model_id]['name']}",
                text_color=Colors.SUCCESS
            )
            if self.on_switch_model:
                self.on_switch_model(model_id)
        else:
            self.message_label.configure(
                text=f"❌ Cannot switch to {AVAILABLE_MODELS[model_id]['name']}",
                text_color=Colors.ERROR
            )

    def _on_download_model(self, model_id: str):
        """Open browser to download a specific model."""
        import webbrowser

        model_config = AVAILABLE_MODELS[model_id]
        urls = model_config["urls"]
        url = sorted(urls, key=lambda x: x.get("priority", 999))[0]["url"]

        try:
            webbrowser.open(url)
            self.message_label.configure(
                text=f'Browser opened. Download {model_config["name"]}\nAfter download, click "Local File" to select it.',
                text_color=Colors.BRAND
            )
        except Exception as e:
            import tkinter.messagebox as msgbox
            msgbox.showerror("Error", f"Cannot open browser: {e}\nPlease visit manually:\n{url}")

    def _on_cancel(self):
        """Handle cancel button click."""
        if self.is_downloading:
            self.downloader.cancel()
        self.destroy()

    def _on_local_model(self, model_id: str = None):
        """Handle local model selection - copy to model directory in background thread."""
        from tkinter import filedialog
        import shutil
        import threading

        if model_id is None:
            model_id = self.current_model_id

        model_config = AVAILABLE_MODELS[model_id]

        path = filedialog.askopenfilename(
            filetypes=[("GGUF Models", "*.gguf")],
            title=f"Select {model_config['name']} Model File"
        )

        if not path:
            return

        source_path = Path(path)
        model_dir = get_model_dir()
        model_dir.mkdir(parents=True, exist_ok=True)
        destination = model_dir / model_config["filename"]

        # Update UI to show copying started
        self.message_label.configure(
            text=f"Copying model file...",
            text_color=Colors.BRAND
        )
        # Disable buttons during copy
        self._set_buttons_state("disabled")

        def copy_in_background():
            try:
                shutil.copy2(source_path, destination)

                # Update settings
                settings.set_model_downloaded(model_id, True)
                if model_id == self.current_model_id or not settings.get_downloaded_models():
                    settings.set_current_model_id(model_id)

                # Schedule UI update on main thread
                self.after(0, self._on_copy_complete, model_id, True, "")
            except Exception as e:
                self.after(0, self._on_copy_complete, model_id, False, str(e))

        # Start copy in background thread to avoid blocking GUI
        threading.Thread(target=copy_in_background, daemon=True).start()

    def _set_buttons_state(self, state: str):
        """Enable/disable all action buttons during operations."""
        # Find and disable/enable buttons in model cards
        for widget in self.models_container.winfo_children():
            if hasattr(widget, 'winfo_children'):
                for child in widget.winfo_children():
                    if isinstance(child, ctk.CTkFrame):
                        for btn in child.winfo_children():
                            if isinstance(btn, ctk.CTkButton):
                                btn.configure(state=state)

    def _on_copy_complete(self, model_id: str, success: bool, error_msg: str):
        """Handle copy completion (called on main thread)."""
        model_config = AVAILABLE_MODELS[model_id]

        # Re-enable buttons
        self._set_buttons_state("normal")

        if success:
            self.message_label.configure(
                text=f"✓ {model_config['name']} Saved",
                text_color=Colors.SUCCESS
            )
            self._refresh_model_list()
            if self.on_complete:
                self.on_complete()
        else:
            self.message_label.configure(
                text=f"❌ Copy Failed: {error_msg}",
                text_color=Colors.ERROR
            )

    def on_progress(self, progress: DownloadProgress):
        """Handle download progress updates."""
        def update():
            self.progress_bar.set(progress.percentage / 100)

            downloaded = ModelDownloader.format_size(progress.downloaded_bytes)
            total = ModelDownloader.format_size(progress.total_bytes)

            self.status_label.configure(
                text=f"Downloading... {downloaded} / {total} ({progress.percentage:.1f}%)"
            )

            if progress.speed_mbps > 0:
                eta = ModelDownloader.format_eta(progress.eta_seconds)
                self.speed_label.configure(
                    text=f"Speed: {progress.speed_mbps:.2f} MB/s | ETA: {eta}"
                )

        self.after(0, update)

    def on_complete(self, success: bool, message: str):
        """Handle download completion."""
        def complete():
            self.is_downloading = False

            if success:
                self.progress_bar.set(1.0)
                self.status_label.configure(text="Download Complete!")
                self.message_label.configure(
                    text=f"✓ {message}",
                    text_color=Colors.SUCCESS
                )
                # Refresh model list to show updated status
                self._refresh_model_list()
                if self.on_complete:
                    self.on_complete()
            else:
                self.message_label.configure(
                    text=f"❌ {message}",
                    text_color=Colors.ERROR
                )
                self.status_label.configure(text="Download Failed")

        self.after(0, complete)
