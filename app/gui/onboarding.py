"""
Onboarding Tutorial for ShieldDocs
Apple-style welcome experience with clean, minimal design
"""

import customtkinter as ctk
import tkinter as tk
from typing import Callable, Optional
from pathlib import Path
from .styles import Colors, Fonts, Dimensions, Styles
from config import settings, AVAILABLE_MODELS, DEFAULT_MODEL_ID


class OnboardingDialog(ctk.CTkToplevel):
    """
    Apple-style onboarding with single-page welcome experience.
    Clean, minimal design with focused content presentation.
    """

    def __init__(self, master, on_complete: Optional[Callable[[], None]] = None):
        super().__init__(master)

        self.on_complete = on_complete
        self.selected_model_id = None

        # Scan models directory and auto-detect downloaded models
        self._scan_for_models()

        # Check if current model exists
        current_model = settings.get_current_model()
        model_path = settings.get_model_path()
        self.model_downloaded = model_path.exists()

        # Setup window
        self._setup_window()

    def _scan_for_models(self):
        """Scan models directory and auto-detect downloaded models."""
        from config import get_model_dir

        model_dir = get_model_dir()
        if not model_dir.exists():
            return

        found_files = list(model_dir.glob("*.gguf"))
        print(f"[DEBUG] Onboarding: Found {len(found_files)} .gguf files")

        for file_path in found_files:
            file_name_lower = file_path.name.lower()
            print(f"[DEBUG] Checking file: {file_path.name}")

            for model_id, model_config in AVAILABLE_MODELS.items():
                if model_id == "custom":
                    continue
                    
                expected_name = model_config["filename"].lower().replace("-", "")
                actual_name = file_name_lower.replace("-", "")

                if expected_name == actual_name or model_id.replace("-", "") in file_name_lower:
                    if not settings.is_model_downloaded(model_id):
                        print(f"[DEBUG] Auto-detected {model_id}")
                        settings.set_model_downloaded(model_id, True)
                    break

    def _setup_window(self):
        """Setup window configuration."""
        # Window configuration - Apple-style larger welcome window
        self.title("Welcome to ShieldDocs")
        self.geometry("1024x768")
        self.minsize(900, 700)
        
        # Center the window
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (1024 // 2)
        y = (self.winfo_screenheight() // 2) - (768 // 2)
        self.geometry(f"+{x}+{y}")
        
        # Standard window controls
        self.transient(self.master)
        # self.overrideredirect(True) # Removed to allow standard window controls

        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Create the unified welcome experience
        self._create_welcome_view()

    def _create_welcome_view(self):
        """Create Apple-style unified welcome view."""
        # Main container with gradient background
        self.container = ctk.CTkFrame(self, fg_color="#F5F5F7")
        self.container.grid(row=0, column=0, sticky="nsew")
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_rowconfigure(0, weight=1)

        # Scrollable content frame to support smaller screens
        self.scroll_frame = ctk.CTkScrollableFrame(
            self.container, 
            fg_color="transparent",
            corner_radius=0
        )
        self.scroll_frame.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)
        self.scroll_frame.grid_columnconfigure(0, weight=1)

        # Content wrapper
        content = ctk.CTkFrame(self.scroll_frame, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=40, pady=40)

        # App Icon - Large, centered
        icon_frame = ctk.CTkFrame(
            content,
            fg_color=Colors.BRAND,
            corner_radius=32,
            width=120,
            height=120
        )
        icon_frame.pack(pady=(0, 32))
        icon_frame.pack_propagate(False)

        icon_label = ctk.CTkLabel(
            icon_frame,
            text="🛡️",
            font=ctk.CTkFont(size=56)
        )
        icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Title - Large, bold (Apple style)
        title = ctk.CTkLabel(
            content,
            text="Welcome to ShieldDocs",
            font=Fonts.large_title(),
            text_color=Colors.TEXT_PRIMARY
        )
        title.pack(pady=(0, 12))

        # Subtitle
        subtitle = ctk.CTkLabel(
            content,
            text="Privacy-First Document Anonymizer",
            font=Fonts.body_large(),
            text_color=Colors.TEXT_SECONDARY
        )
        subtitle.pack(pady=(0, 48))

        # Features grid
        features_frame = ctk.CTkFrame(content, fg_color="transparent")
        features_frame.pack(pady=(0, 32))

        features = [
            ("🔒", "Local Processing", "Data never leaves your device"),
            ("🧠", "Smart Recognition", "Powered by local LLMs"),
            ("⚡", "One-Click", "Batch process preserving format"),
        ]

        # Use grid for features to ensure alignment
        for i, (icon, feat_title, feat_desc) in enumerate(features):
            card = self._create_feature_card(features_frame, icon, feat_title, feat_desc)
            card.pack(side="left", padx=10, fill="both")

        # Model selection section
        models_label = ctk.CTkLabel(
            content,
            text="Select AI Model",
            font=Fonts.headline(),
            text_color=Colors.TEXT_PRIMARY
        )
        models_label.pack(pady=(32, 16))

        # Model selection cards container
        models_frame = ctk.CTkFrame(content, fg_color="transparent")
        models_frame.pack(pady=(0, 32))

        # Initialize model_card placeholders FIRST to prevent crash
        self.model_cards = {}
        
        # Create model cards
        valid_models = {k: v for k, v in AVAILABLE_MODELS.items() if k != "custom"}
        
        for model_id, model_config in valid_models.items():
            card = self._create_model_selection_card(models_frame, model_id, model_config)
            card.pack(side="left", padx=10, fill="both")
            self.model_cards[model_id] = card

        # Model status card (shows selected model status)
        self.model_status_card = ctk.CTkFrame(
            content,
            fg_color=Colors.BG_PRIMARY,
            corner_radius=20,
            width=600, 
            height=100
        )
        self.model_status_card.pack(pady=(0, 32))
        self.model_status_card.pack_propagate(False)

        # Bottom buttons
        btn_frame = ctk.CTkFrame(content, fg_color="transparent")
        btn_frame.pack(pady=(0, 20))

        # Primary action button
        style = Styles.button_primary()
        style['height'] = 52
        style['width'] = 240
        btn_text = "Get Started" if self.model_downloaded else "Select Model File"
        
        self.action_btn = ctk.CTkButton(
            btn_frame,
            text=btn_text,
            command=self._on_primary_action,
            **style
        )
        self.action_btn.pack(pady=(0, 16))

        # Skip button - Now a proper button
        self.skip_btn = ctk.CTkButton(
            btn_frame,
            text="Skip Setup (Configure Later)",
            command=self._on_skip,
            fg_color="transparent",
            text_color=Colors.TEXT_SECONDARY,
            hover_color="#E5E5EA",
            font=Fonts.body_small(),
            height=32
        )
        self.skip_btn.pack()

        # Set default selection - pick the first downloaded model if available
        downloaded = settings.get_downloaded_models()
        # Filter out custom from downloaded check just in case
        downloaded = [mid for mid in downloaded if mid != "custom"]
        
        default_id = downloaded[0] if downloaded else DEFAULT_MODEL_ID
        if default_id == "custom": # Fallback if default somehow became custom
             default_id = next(iter(valid_models.keys()))
             
        self._select_model(default_id)

    def _create_feature_card(self, parent, icon, title, desc):
        """Create a feature highlight card."""
        card = ctk.CTkFrame(
            parent,
            fg_color=Colors.BG_PRIMARY,
            corner_radius=20,
            width=200,
            height=160
        )
        card.pack_propagate(False)

        ctk.CTkLabel(
            card,
            text=icon,
            font=ctk.CTkFont(size=32)
        ).pack(pady=(24, 8))

        ctk.CTkLabel(
            card,
            text=title,
            font=Fonts.headline(),
            text_color=Colors.TEXT_PRIMARY
        ).pack()

        ctk.CTkLabel(
            card,
            text=desc,
            font=Fonts.caption(),
            text_color=Colors.TEXT_SECONDARY,
            wraplength=180
        ).pack(pady=(4, 0))

        return card

    def _create_model_selection_card(self, parent, model_id: str, model_config: dict):
        """Create a model selection card."""
        card = ctk.CTkFrame(
            parent,
            fg_color=Colors.BG_PRIMARY,
            corner_radius=16,
            width=220,
            height=200,
            border_width=2,
            border_color="#E5E5EA"
        )
        card.pack_propagate(False)
        card.model_id = model_id

        # Inner container for padding
        inner = ctk.CTkFrame(card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=16, pady=16)

        # Header row: Badge + Checkmark
        header = ctk.CTkFrame(inner, fg_color="transparent")
        header.pack(fill="x")

        # Model type badge
        type_color = "#34C759" if model_config["type"] == "lightweight" else "#007AFF"
        type_text = "Light" if model_config["type"] == "lightweight" else "Standard"
        
        badge_width = 65 if len(type_text) > 5 else 50
        badge = ctk.CTkLabel(
            header,
            text=type_text,
            font=Fonts.caption_medium(),
            text_color="white",
            fg_color=type_color,
            corner_radius=6,
            width=badge_width,
            height=20
        )
        badge.pack(side="left")

        # Selection indicator (checkmark) - Initially hidden
        card.checkmark = ctk.CTkLabel(
            header,
            text="✓",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=Colors.BRAND,
            width=24
        )
        # We don't pack it yet, managed in _select_model via pack/pack_forget

        # Content
        ctk.CTkLabel(
            inner,
            text=model_config["name"],
            font=Fonts.title_3(), # Slightly larger
            text_color=Colors.TEXT_PRIMARY,
            anchor="w"
        ).pack(fill="x", pady=(12, 4))

        ctk.CTkLabel(
            inner,
            text=model_config["size"],
            font=Fonts.body_small(),
            text_color=Colors.TEXT_SECONDARY,
            anchor="w"
        ).pack(fill="x")

        ctk.CTkLabel(
            inner,
            text=model_config["description"],
            font=Fonts.caption(),
            text_color=Colors.TEXT_TERTIARY,
            wraplength=190,
            anchor="w",
            justify="left"
        ).pack(fill="x", pady=(8, 0))

        # Click binding - bind to everything
        def on_click(e):
            self._select_model(model_id)
            
        card.bind("<Button-1>", on_click)
        inner.bind("<Button-1>", on_click)
        for widget in inner.winfo_children():
            widget.bind("<Button-1>", on_click)
        header.bind("<Button-1>", on_click)
        badge.bind("<Button-1>", on_click)
        
        return card

    def _select_model(self, model_id: str):
        """Select a model."""
        self.selected_model_id = model_id

        # Update UI
        for mid, card in self.model_cards.items():
            if mid == model_id:
                card.configure(border_color=Colors.BRAND)
                card.checkmark.pack(side="right")
            else:
                card.configure(border_color="#E5E5EA")
                card.checkmark.pack_forget()

        # Update settings
        settings.set_current_model_id(model_id)
        self._update_model_card()

    def _update_model_card(self):
        """Update model status display."""
        # Safety check if called before UI init
        if not hasattr(self, 'model_status_card'):
            return

        for widget in self.model_status_card.winfo_children():
            widget.destroy()

        # Get current model
        model_id = self.selected_model_id or settings.get_current_model_id()
        model_config = AVAILABLE_MODELS.get(model_id, AVAILABLE_MODELS[DEFAULT_MODEL_ID])

        # Check if the selected model exists using the status check
        status = settings.get_model_status(model_id)
        has_model = status["downloaded"]

        # Also update the main action button text based on model availability
        if hasattr(self, 'action_btn'):
            if has_model:
                self.action_btn.configure(text="Start Using", command=self._on_primary_action)
            else:
                self.action_btn.configure(text="Select Model File", command=self._on_local_model)

        inner = ctk.CTkFrame(self.model_status_card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=20, pady=16)

        if has_model:
            # Model ready state
            icon = ctk.CTkLabel(
                inner,
                text="✓",
                font=ctk.CTkFont(size=24, weight="bold"),
                text_color=Colors.SUCCESS
            )
            icon.pack(side="left", padx=(0, 12))

            text_frame = ctk.CTkFrame(inner, fg_color="transparent")
            text_frame.pack(side="left", fill="y")

            ctk.CTkLabel(
                text_frame,
                text=f"{model_config['name']} Ready",
                font=Fonts.body(),
                text_color=Colors.TEXT_PRIMARY
            ).pack(anchor="w")

            ctk.CTkLabel(
                text_frame,
                text=f"{model_config['size']} • Runs locally",
                font=Fonts.caption(),
                text_color=Colors.TEXT_SECONDARY
            ).pack(anchor="w")

            self.model_downloaded = True
        else:
            # Model needed state
            icon = ctk.CTkLabel(
                inner,
                text="📦",
                font=ctk.CTkFont(size=22)
            )
            icon.pack(side="left", padx=(0, 12))

            text_frame = ctk.CTkFrame(inner, fg_color="transparent")
            text_frame.pack(side="left", fill="y")

            ctk.CTkLabel(
                text_frame,
                text=f"Need Download {model_config['name']}",
                font=Fonts.body(),
                text_color=Colors.TEXT_PRIMARY
            ).pack(anchor="w")

            ctk.CTkLabel(
                text_frame,
                text=f"{model_config['size']} • Download to run locally",
                font=Fonts.caption(),
                text_color=Colors.TEXT_SECONDARY
            ).pack(anchor="w")

            # Download link
            download_btn = ctk.CTkButton(
                inner,
                text="Download",
                command=self._on_download,
                fg_color=Colors.BRAND,
                hover_color=Colors.BRAND_HOVER,
                text_color=Colors.TEXT_WHITE,
                font=Fonts.button_small(),
                width=70,
                height=32,
                corner_radius=16
            )
            download_btn.pack(side="right")

            self.model_downloaded = False

    def _on_primary_action(self):
        """Handle primary action button."""
        model_id = self.selected_model_id or settings.get_current_model_id()
        status = settings.get_model_status(model_id)
        if status["downloaded"]:
            self._finish()
        else:
            self._on_local_model()

    def _on_download(self):
        """Open browser for model download."""
        import webbrowser

        model_id = self.selected_model_id or settings.get_current_model_id()
        model_config = AVAILABLE_MODELS.get(model_id, AVAILABLE_MODELS[DEFAULT_MODEL_ID])

        urls = model_config["urls"]
        if not urls:
             self._show_status("No download URL available for this model", Colors.ERROR)
             return
             
        url = sorted(urls, key=lambda x: x.get("priority", 999))[0]["url"]

        try:
            webbrowser.open(url)
            self.action_btn.configure(
                text="Select Downloaded Model File",
                command=self._on_local_model
            )
        except Exception as e:
            self._show_status(f"Cannot open browser: {e}", Colors.ERROR)

    def _on_local_model(self):
        """Handle local model selection."""
        from tkinter import filedialog
        import shutil
        from config import get_model_dir

        path = filedialog.askopenfilename(
            filetypes=[("GGUF Models", "*.gguf")],
            title="Select Downloaded Model File"
        )

        if not path:
            return

        source_path = Path(path)
        model_dir = get_model_dir()
        model_dir.mkdir(parents=True, exist_ok=True)

        # Get current model config
        model_id = self.selected_model_id or settings.get_current_model_id()
        model_config = AVAILABLE_MODELS.get(model_id, AVAILABLE_MODELS[DEFAULT_MODEL_ID])
        destination = model_dir / model_config["filename"]

        try:
            self._show_status("Copying model file...", Colors.BRAND)
            self.update()

            shutil.copy2(source_path, destination)
            settings.set_model_path(destination)
            settings.set_model_downloaded(model_id, True)

            self.model_downloaded = True
            self._update_model_card()
            # 重要：恢复按钮的原始 command 和文字
            self.action_btn.configure(
                text="Start Using",
                command=self._on_primary_action
            )
            self._show_status("✓ Model ready, click Start Using", Colors.SUCCESS)
        except Exception as e:
            self._show_status(f"Copy Failed: {e}", Colors.ERROR)

    def _show_status(self, text, color):
        """Show status message."""
        if hasattr(self, 'status_label'):
            self.status_label.destroy()

        self.status_label = ctk.CTkLabel(
            self.container,
            text=text,
            font=Fonts.body_small(),
            text_color=color
        )
        self.status_label.place(relx=0.5, rely=0.95, anchor="center")

    def _on_skip(self):
        """Handle skip button click."""
        self._finish()

    def _finish(self):
        """Complete the onboarding."""
        settings.mark_first_run_complete()

        # Hide window then callback
        self.withdraw()
        self.update()

        if self.on_complete:
            try:
                self.on_complete()
            except Exception as e:
                print(f"[ERROR] Onboarding completion callback failed: {e}")

        # Delay destroy to ensure callback completes
        self.after(100, self._do_destroy)

    def _do_destroy(self):
        """Safely destroy the window."""
        try:
            self.destroy()
        except Exception as e:
            print(f"[WARN] Failed to destroy onboarding window: {e}")
            try:
                self.destroy()
            except:
                pass
