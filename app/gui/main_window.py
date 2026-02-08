"""
ShieldDocs - Apple Glassmorphism Style Main Window
Transparent glass aesthetic with frosted effects
"""

import os
import threading
import time
import tkinter as tk
import tkinter.messagebox as msgbox
import customtkinter as ctk
from tkinter import filedialog
from pathlib import Path
from typing import List, Optional

from .styles import Colors, Fonts, Dimensions, Styles, apply_glass_theme
from config import settings, DEFAULT_ENTITIES, DEFAULT_MASK_TEMPLATE, AVAILABLE_MODELS, DEFAULT_MODEL_ID
from core import AnonymizerEngine

# Default system prompt for LLM
DEFAULT_SYSTEM_PROMPT = """You are a professional document entity extraction assistant. Please extract sensitive entities from the following text for anonymization:
Entity types to identify: {entities}.
Please return ONLY in strict JSON array format, without any explanation.
Format example: [{{"text": "John Doe", "label": "Person Name"}}].
**Important Rules**:
1. **Label Alignment**: The 'label' field in JSON must strictly use the specified type names above, do NOT use other languages or translate.
2. **Bilingual Names**: If an entity contains bilingual names (e.g.: 'English Name (Chinese Name)'), treat it as a single entity, do NOT split.
3. **Faithful to Text**: Extract entities exactly as they appear in the text, do not miss characters.
4. **Exclude General Terms**: Strictly exclude general terms (like 'Agreement', 'Director', 'Party A', 'The Company', etc.), extract only specific proper nouns.
5. If no entities are found, return an empty array []."""


class MainWindow(ctk.CTk):
    """
    Apple glassmorphism style main window.
    Light, airy, with frosted glass card effects.
    """

    def __init__(self):
        super().__init__()

        # Apply glass theme
        apply_glass_theme()

        # Window configuration
        self.title("ShieldDocs")
        self.geometry(f"{Dimensions.WINDOW_WIDTH}x{Dimensions.WINDOW_HEIGHT}")
        self.minsize(Dimensions.WINDOW_MIN_WIDTH, Dimensions.WINDOW_MIN_HEIGHT)
        self.configure(fg_color=Colors.BG_PRIMARY)

        # Data model
        self.engine: Optional[AnonymizerEngine] = None
        self.selected_files: List[str] = []
        self.is_processing = False
        self.current_entities: List[dict] = []

        # View state management
        self.current_view = "anonymize"  # "anonymize" | "history" | "settings"
        self.views = {}
        self.nav_items = {}

        # Configure grid
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Build UI
        self._create_sidebar()
        self._create_main_content()

    def _create_sidebar(self):
        """Create glass-style sidebar."""
        self.sidebar = ctk.CTkFrame(
            self,
            fg_color=Colors.SIDEBAR_BG,
            width=Dimensions.SIDEBAR_WIDTH,
            corner_radius=0,
            border_width=0,
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        # Logo area with glass effect
        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=20, pady=(28, 40))

        # Logo icon with gradient effect
        self.logo_icon = ctk.CTkLabel(
            logo_frame,
            text="◆",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=Colors.BRAND,
            width=36,
            height=36,
        )
        self.logo_icon.pack(side="left", padx=(0, 12))

        self.logo_text = ctk.CTkLabel(
            logo_frame,
            text="ShieldDocs",
            font=Fonts.title_2(),
            text_color=Colors.TEXT_PRIMARY,
        )
        self.logo_text.pack(side="left")

        # New session button - glass style
        self.new_chat_btn = ctk.CTkButton(
            self.sidebar,
            text="+  New Session",
            command=self._reset_session,
            **Styles.button_secondary(font=Fonts.button()),
            anchor="w",
        )
        self.new_chat_btn.pack(fill="x", padx=16, pady=(0, 32))

        # Feature highlights section - CC Switch style
        features_label = ctk.CTkLabel(
            self.sidebar,
            text="Features",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        features_label.pack(anchor="w", padx=20, pady=(24, 12))

        # Feature items with colorful icon badges (CC Switch style)
        self._create_feature_item(self.sidebar, "🛡️", "Smart Recognition", "AI-powered Entity Detection", Colors.ICON_BLUE_BG)
        self._create_feature_item(self.sidebar, "🔒", "Local Processing", "Data stays on device", Colors.ICON_GREEN_BG)
        self._create_feature_item(self.sidebar, "⚡", "High Speed", "Parallel batch processing", Colors.ICON_ORANGE_BG)

        # Spacer
        ctk.CTkFrame(self.sidebar, fg_color="transparent").pack(expand=True)

        # Bottom status area - glass card
        self._create_status_bar()

    def _create_status_bar(self):
        """Create bottom status bar in sidebar."""
        status_frame = ctk.CTkFrame(
            self.sidebar,
            **Styles.CARD,
        )
        status_frame.pack(side="bottom", fill="x", padx=16, pady=20)

        # Status dot
        self.status_dot = ctk.CTkLabel(
            status_frame,
            text="●",
            font=ctk.CTkFont(size=10),
            text_color=Colors.TEXT_QUATERNARY,
            width=20,
        )
        self.status_dot.pack(side="left", padx=(16, 0), pady=12)

        # Status text
        self.status_text = ctk.CTkLabel(
            status_frame,
            text="AI Engine Not Ready",
            font=Fonts.body_small(),
            text_color=Colors.TEXT_SECONDARY,
        )
        self.status_text.pack(side="left", padx=(4, 0), pady=12)

        # Settings icon
        self.settings_icon = ctk.CTkButton(
            status_frame,
            text="⚙️",
            width=32,
            height=32,
            fg_color="transparent",
            hover_color="#F2F2F7",
            command=self._show_settings,
        )
        self.settings_icon.pack(side="right", padx=8, pady=8)

    def _create_feature_item(self, parent, icon: str, title: str, desc: str, icon_bg_color=None):
        """Create a feature highlight item with CC Switch style icon badge."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x", padx=16, pady=6)

        # Icon badge with colored background
        icon_frame = ctk.CTkFrame(
            frame,
            fg_color=icon_bg_color or Colors.BRAND_LIGHT,
            corner_radius=10,
            width=36,
            height=36,
        )
        icon_frame.pack(side="left", padx=(0, 12))
        icon_frame.pack_propagate(False)

        icon_label = ctk.CTkLabel(
            icon_frame,
            text=icon,
            font=ctk.CTkFont(size=18),
            width=36,
            height=36,
        )
        icon_label.place(relx=0.5, rely=0.5, anchor="center")

        # Text content
        text_frame = ctk.CTkFrame(frame, fg_color="transparent")
        text_frame.pack(side="left", fill="y", expand=True)

        title_label = ctk.CTkLabel(
            text_frame,
            text=title,
            font=Fonts.body_small(),
            text_color=Colors.TEXT_PRIMARY,
        )
        title_label.pack(anchor="w")

        desc_label = ctk.CTkLabel(
            text_frame,
            text=desc,
            font=Fonts.caption(),
            text_color=Colors.TEXT_TERTIARY,
        )
        desc_label.pack(anchor="w")

        return frame

    def _create_nav_item(self, parent, icon: str, text: str, view_name: str, active: bool = False):
        """Create a navigation item with glass effect."""
        bg_color = Colors.SIDEBAR_ACTIVE if active else "transparent"
        text_color = Colors.TEXT_PRIMARY if active else Colors.TEXT_SECONDARY

        frame = ctk.CTkFrame(
            parent,
            fg_color=bg_color,
            corner_radius=Dimensions.CORNER_RADIUS_SMALL,
            height=Dimensions.SIDEBAR_ITEM_HEIGHT,
        )
        frame.view_name = view_name

        icon_label = ctk.CTkLabel(
            frame,
            text=icon,
            font=Fonts.body(),
            width=28,
        )
        icon_label.place(x=12, rely=0.5, anchor="w")

        text_label = ctk.CTkLabel(
            frame,
            text=text,
            font=Fonts.body(),
            text_color=text_color,
        )
        text_label.place(x=48, rely=0.5, anchor="w")

        # Active indicator
        if active:
            indicator = ctk.CTkFrame(
                frame,
                width=3,
                height=20,
                fg_color=Colors.BRAND,
                corner_radius=1.5,
            )
            indicator.place(relx=0, rely=0.5, anchor="w")
            frame.indicator = indicator

        # Bind click event
        frame.bind("<Button-1>", lambda e, v=view_name: self._switch_view(v))
        icon_label.bind("<Button-1>", lambda e, v=view_name: self._switch_view(v))
        text_label.bind("<Button-1>", lambda e, v=view_name: self._switch_view(v))

        # Store references for state updates
        frame.icon_label = icon_label
        frame.text_label = text_label

        return frame

    def _switch_view(self, view_name: str):
        """Switch between views (anonymize, history, settings)."""
        if view_name == self.current_view:
            return

        # Update current view
        self.current_view = view_name

        # Update segmented control buttons
        if hasattr(self, 'segment_buttons'):
            for name, btn in self.segment_buttons.items():
                is_active = name == view_name
                style = Styles.segment_item(selected=is_active)
                btn.configure(**style)

        # Show/hide views within view_container
        for name, view in self.views.items():
            if name == view_name:
                view.grid(row=0, column=0, sticky="nsew")
            else:
                view.grid_forget()

    def _create_main_content(self):
        """Create main content area with CC Switch style."""
        # Main content container with header + content area
        self.content_container = ctk.CTkFrame(
            self, fg_color=Colors.BG_PRIMARY, corner_radius=0
        )
        self.content_container.grid(row=0, column=1, sticky="nsew")
        self.content_container.grid_columnconfigure(0, weight=1)
        self.content_container.grid_rowconfigure(1, weight=1)

        # Header with segmented control (always visible)
        self._create_header_with_segments(self.content_container)

        # View container (switches between views)
        self.view_container = ctk.CTkFrame(
            self.content_container, fg_color="transparent", corner_radius=0
        )
        self.view_container.grid(row=1, column=0, sticky="nsew")
        self.view_container.grid_columnconfigure(0, weight=1)
        self.view_container.grid_rowconfigure(0, weight=1)

        # Create views
        self._create_anonymize_view()
        self._create_history_view()
        self._create_settings_view()

        # Show initial view - directly grid it (don't use _switch_view since current_view is already "anonymize")
        self.views["anonymize"].grid(row=0, column=0, sticky="nsew")
        # Update segment button to show active state
        if hasattr(self, 'segment_buttons') and 'anonymize' in self.segment_buttons:
            self.segment_buttons['anonymize'].configure(**Styles.segment_item(selected=True))

        # Initialize (check first run after UI is fully rendered)
        self.after(200, self._check_first_run)

    def _create_anonymize_view(self):
        """Create the anonymize view content."""
        self.main_container = ctk.CTkFrame(
            self.view_container, fg_color=Colors.BG_PRIMARY, corner_radius=0
        )
        self.views["anonymize"] = self.main_container

        # Scrollable content
        self.scroll_frame = ctk.CTkScrollableFrame(
            self.main_container,
            fg_color="transparent",
            corner_radius=0,
        )
        self.scroll_frame.pack(fill="both", expand=True)
        self.scroll_frame.grid_columnconfigure(0, weight=1)

        # Content wrapper with max width
        content = ctk.CTkFrame(
            self.scroll_frame, fg_color="transparent"
        )
        content.pack(fill="both", expand=True, padx=48, pady=32)
        content.grid_columnconfigure(0, weight=1)

        # Hero section
        self._create_hero_section(content)

        # Drop zone - glass card
        self._create_drop_zone(content)

        # Settings row - glass cards
        self._create_settings_row(content)

        # Progress section - glass card
        self._create_progress_section(content)

        # Results section - glass card (hidden initially)
        self._create_results_section(content)

        # Footer
        self._create_footer(content)

    def _create_header_with_segments(self, parent):
        """Create header with CC Switch style segmented control."""
        header = ctk.CTkFrame(parent, fg_color="transparent", height=72)
        header.grid(row=0, column=0, sticky="ew", padx=48, pady=(16, 0))
        header.grid_propagate(False)

        # Title on left
        title_label = ctk.CTkLabel(
            header,
            text="ShieldDocs",
            font=Fonts.title_2(),
            text_color=Colors.TEXT_PRIMARY,
        )
        title_label.place(rely=0.5, anchor="w")

        # Segmented control on right
        self.segment_frame = ctk.CTkFrame(
            header,
            **Styles.segmented_control(),
            width=280,
            height=36,
        )
        self.segment_frame.place(relx=1.0, rely=0.5, anchor="e")
        self.segment_frame.pack_propagate(False)

        # Segment buttons
        segments = [
            ("Anonymize", "anonymize"),
            ("History", "history"),
            ("Settings", "settings"),
        ]

        self.segment_buttons = {}
        for i, (text, view_name) in enumerate(segments):
            is_active = view_name == self.current_view
            btn = ctk.CTkButton(
                self.segment_frame,
                text=text,
                command=lambda v=view_name: self._switch_view(v),
                **Styles.segment_item(selected=is_active),
                width=90,
            )
            btn.place(relx=i/3, rely=0.5, anchor="w", x=4)
            self.segment_buttons[view_name] = btn

    def _create_hero_section(self, parent):
        """Create hero header section."""
        hero = ctk.CTkFrame(parent, fg_color="transparent")
        hero.pack(fill="x", pady=(0, 36))

        # Main title
        title = ctk.CTkLabel(
            hero,
            text="ShieldDocs - AI-Powered Anonymization",
            font=Fonts.heading_large(),
            text_color=Colors.TEXT_PRIMARY,
        )
        title.pack(anchor="w")

        # Subtitle
        subtitle = ctk.CTkLabel(
            hero,
            text="Automatically detect and redact sensitive info using local AI models.",
            font=Fonts.body_large(),
            text_color=Colors.TEXT_SECONDARY,
        )
        subtitle.pack(anchor="w", pady=(8, 0))

    def _create_drop_zone(self, parent):
        """Create CC Switch style drop zone with white card."""
        self.drop_zone = ctk.CTkFrame(
            parent,
            **Styles.CARD,
            height=220,
        )
        self.drop_zone.pack(fill="x", pady=(0, 24))
        self.drop_zone.pack_propagate(False)

        # Inner content
        inner = ctk.CTkFrame(self.drop_zone, fg_color="transparent")
        inner.place(relx=0.5, rely=0.5, anchor="center")

        # Upload icon
        self.upload_icon = ctk.CTkLabel(
            inner,
            text="☁️",
            font=ctk.CTkFont(size=48),
        )
        self.upload_icon.pack(pady=(0, 16))

        # Title
        self.drop_title = ctk.CTkLabel(
            inner,
            text="Drag & Drop Documents Here",
            font=Fonts.title_2(),
            text_color=Colors.TEXT_PRIMARY,
        )
        self.drop_title.pack()

        # Subtitle
        self.drop_subtitle = ctk.CTkLabel(
            inner,
            text="Supports Word (.docx) · Processed locally, data never leaves device",
            font=Fonts.body(),
            text_color=Colors.TEXT_TERTIARY,
        )
        self.drop_subtitle.pack(pady=(8, 20))

        # Browse button - primary style
        self.browse_btn = ctk.CTkButton(
            inner,
            text="Select Files",
            command=self._on_browse,
            **Styles.button_primary(font=Fonts.button()),
            width=130,
        )
        self.browse_btn.pack()

    def _create_settings_row(self, parent):
        """Create settings configuration row with glass cards."""
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", pady=(0, 24))

        # Entity types input - CC Switch style card
        entity_card = ctk.CTkFrame(row, **Styles.CARD)
        entity_card.pack(side="left", fill="x", expand=True, padx=(0, 12))

        entity_inner = ctk.CTkFrame(entity_card, fg_color="transparent")
        entity_inner.pack(fill="both", expand=True, padx=20, pady=16)

        entity_label = ctk.CTkLabel(
            entity_inner,
            text="Entity Types",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        entity_label.pack(anchor="w")

        self.entity_entry = ctk.CTkEntry(
            entity_inner,
            placeholder_text=DEFAULT_ENTITIES,
            **Styles.INPUT,
        )
        self.entity_entry.pack(fill="x", pady=(10, 0))

        # Mask template input - CC Switch style card
        mask_card = ctk.CTkFrame(row, **Styles.CARD)
        mask_card.pack(side="left", fill="x", expand=True, padx=(12, 0))

        mask_inner = ctk.CTkFrame(mask_card, fg_color="transparent")
        mask_inner.pack(fill="both", expand=True, padx=20, pady=16)

        mask_label = ctk.CTkLabel(
            mask_inner,
            text="Mask Template",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        mask_label.pack(anchor="w")

        self.mask_entry = ctk.CTkEntry(
            mask_inner,
            placeholder_text=DEFAULT_MASK_TEMPLATE,
            **Styles.INPUT,
        )
        self.mask_entry.pack(fill="x", pady=(10, 0))

        # Intensity slider row - CC Switch style card
        slider_card = ctk.CTkFrame(parent, **Styles.CARD)
        slider_card.pack(fill="x", pady=(12, 0))

        slider_inner = ctk.CTkFrame(slider_card, fg_color="transparent")
        slider_inner.pack(fill="x", padx=20, pady=16)

        slider_header = ctk.CTkFrame(slider_inner, fg_color="transparent")
        slider_header.pack(fill="x")

        ctk.CTkLabel(
            slider_header,
            text="Intensity",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        ).pack(side="left")

        self.intensity_label = ctk.CTkLabel(
            slider_header,
            text="Medium",
            font=Fonts.body_small(),
            text_color=Colors.BRAND,
        )
        self.intensity_label.pack(side="right")

        # Visual segmented intensity selector
        self._create_intensity_selector(slider_inner)

    def _create_intensity_selector(self, parent):
        """Create visual segmented intensity selector."""
        self.intensity_levels = ["Low", "Med", "High", "Max", "Extreme"]
        self.intensity_colors = [
            "#5AC8FA",  # Light blue
            "#007AFF",  # Brand blue
            "#5856D6",  # Indigo
            "#AF52DE",  # Purple
            "#FF2D55",  # Pink
        ]
        self.current_intensity = 2  # Default to 2 (中)

        # Container for segments
        self.intensity_container = ctk.CTkFrame(parent, fg_color="transparent")
        self.intensity_container.pack(fill="x", pady=(10, 0))
        self.intensity_container.grid_columnconfigure((0, 1, 2, 3, 4), weight=1)

        self.intensity_segments = []
        for i in range(5):
            segment = self._create_intensity_segment(i)
            segment.grid(row=0, column=i, padx=4, sticky="ew")
            self.intensity_segments.append(segment)

        self._update_intensity_display()

    def _create_intensity_segment(self, index: int):
        """Create a single intensity segment."""
        frame = ctk.CTkFrame(
            self.intensity_container,
            fg_color="transparent",
            corner_radius=8,
            height=40,
        )
        frame.grid_propagate(False)

        # Dot indicator
        dot_size = 12
        dot = ctk.CTkFrame(
            frame,
            width=dot_size,
            height=dot_size,
            corner_radius=dot_size // 2,
            fg_color="#E5E5EA",
        )
        dot.place(relx=0.5, rely=0.3, anchor="center")
        frame.dot = dot

        # Label
        label = ctk.CTkLabel(
            frame,
            text=self.intensity_levels[index],
            font=Fonts.caption(),
            text_color=Colors.TEXT_TERTIARY,
        )
        label.place(relx=0.5, rely=0.7, anchor="center")
        frame.label = label
        frame.index = index

        # Bind click
        frame.bind("<Button-1>", lambda e, idx=index: self._on_intensity_segment_click(idx))
        dot.bind("<Button-1>", lambda e, idx=index: self._on_intensity_segment_click(idx))
        label.bind("<Button-1>", lambda e, idx=index: self._on_intensity_segment_click(idx))

        return frame

    def _on_intensity_segment_click(self, index: int):
        """Handle intensity segment click."""
        self.current_intensity = index + 1
        self._update_intensity_display()

    def _update_intensity_display(self):
        """Update the intensity display based on current selection."""
        for i, segment in enumerate(self.intensity_segments):
            if i < self.current_intensity:
                # Active segment
                color = self.intensity_colors[self.current_intensity - 1]
                segment.dot.configure(fg_color=color)
                segment.label.configure(text_color=color)
            else:
                # Inactive segment
                segment.dot.configure(fg_color="#E5E5EA")
                segment.label.configure(text_color=Colors.TEXT_TERTIARY)

        # Update label
        self.intensity_label.configure(
            text=self.intensity_levels[self.current_intensity - 1],
            text_color=self.intensity_colors[self.current_intensity - 1],
        )

    def _get_intensity_value(self) -> int:
        """Get the current intensity value."""
        return self.current_intensity


    def _create_progress_section(self, parent):
        """Create progress and action section with CC Switch style card."""
        self.action_card = ctk.CTkFrame(
            parent,
            **Styles.CARD,
        )
        self.action_card.pack(fill="x", pady=(0, 24))

        inner = ctk.CTkFrame(self.action_card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=24, pady=24)

        # Overall progress (batch level)
        overall_header = ctk.CTkFrame(inner, fg_color="transparent")
        overall_header.pack(fill="x")

        self.overall_progress_label = ctk.CTkLabel(
            overall_header,
            text="Total Progress",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        self.overall_progress_label.pack(side="left")

        self.overall_progress_text = ctk.CTkLabel(
            overall_header,
            text="0% (0/0 files)",
            font=Fonts.body_small(),
            text_color=Colors.TEXT_SECONDARY,
        )
        self.overall_progress_text.pack(side="right")

        self.overall_progress_bar = ctk.CTkProgressBar(
            inner,
            **Styles.PROGRESS_BAR,
        )
        self.overall_progress_bar.pack(fill="x", pady=(8, 12))
        self.overall_progress_bar.set(0)

        # Current file progress
        current_header = ctk.CTkFrame(inner, fg_color="transparent")
        current_header.pack(fill="x")

        self.current_progress_label = ctk.CTkLabel(
            current_header,
            text="Current File",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        self.current_progress_label.pack(side="left")

        self.current_progress_text = ctk.CTkLabel(
            current_header,
            text="Waiting",
            font=Fonts.body_small(),
            text_color=Colors.BRAND,
        )
        self.current_progress_text.pack(side="right")

        self.current_progress_bar = ctk.CTkProgressBar(
            inner,
            **Styles.PROGRESS_BAR,
        )
        self.current_progress_bar.pack(fill="x", pady=(8, 20))
        self.current_progress_bar.set(0)

        # Stats row - horizontal layout
        stats = ctk.CTkFrame(inner, fg_color="transparent")
        stats.pack(fill="x")

        self.stat_tps = self._create_stat(stats, "Speed", "—", "TPS")
        self.stat_tps.pack(side="left", expand=True)

        self.stat_memory = self._create_stat(stats, "Memory", "—", "MB")
        self.stat_memory.pack(side="left", expand=True)

        self.stat_entities = self._create_stat(stats, "Entities", "—", "")
        self.stat_entities.pack(side="left", expand=True)

        self.stat_phase = self._create_stat(stats, "Phase", "Waiting", "")
        self.stat_phase.pack(side="left", expand=True)

        # Action button - iOS style pill button
        self.process_btn = ctk.CTkButton(
            inner,
            text="Start Anonymization",
            command=self._on_process,
            **Styles.button_primary(font=Fonts.button_large()),
        )
        self.process_btn.pack(fill="x", pady=(24, 0))

    def _create_stat(self, parent, label: str, value: str, unit: str):
        """Create a statistic display."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")

        label_widget = ctk.CTkLabel(
            frame,
            text=label,
            font=Fonts.caption(),
            text_color=Colors.TEXT_TERTIARY,
        )
        label_widget.pack()

        value_frame = ctk.CTkFrame(frame, fg_color="transparent")
        value_frame.pack()

        value_widget = ctk.CTkLabel(
            value_frame,
            text=value,
            font=Fonts.body(),
            text_color=Colors.TEXT_PRIMARY,
        )
        value_widget.pack(side="left")

        if unit:
            unit_widget = ctk.CTkLabel(
                value_frame,
                text=f" {unit}",
                font=Fonts.caption(),
                text_color=Colors.TEXT_SECONDARY,
            )
            unit_widget.pack(side="left")

        return frame

    def _create_results_section(self, parent):
        """Create results display section with glass card."""
        self.results_card = ctk.CTkFrame(
            parent,
            **Styles.CARD,
        )
        # Hidden initially
        self.results_card.pack_forget()

        inner = ctk.CTkFrame(self.results_card, fg_color="transparent")
        inner.pack(fill="both", expand=True, padx=24, pady=24)

        # Header
        header = ctk.CTkFrame(inner, fg_color="transparent")
        header.pack(fill="x", pady=(0, 16))

        results_title = ctk.CTkLabel(
            header,
            text="Detected Entities",
            font=Fonts.title_3(),
            text_color=Colors.TEXT_PRIMARY,
        )
        results_title.pack(side="left")

        self.entity_count = ctk.CTkLabel(
            header,
            text="0",
            font=Fonts.caption_medium(),
            text_color=Colors.BRAND,
        )
        self.entity_count.pack(side="right")

        # Entity list container
        self.entity_list = ctk.CTkScrollableFrame(
            inner,
            fg_color="#F5F5F7",
            corner_radius=Dimensions.CORNER_RADIUS_SMALL,
            height=200,
        )
        self.entity_list.pack(fill="x")

        # Empty state
        self.entity_empty = ctk.CTkLabel(
            self.entity_list,
            text="Detected sensitive entities will appear here after processing",
            font=Fonts.body(),
            text_color=Colors.TEXT_TERTIARY,
        )
        self.entity_empty.pack(pady=60)

    def _create_footer(self, parent):
        """Create footer with info."""
        footer = ctk.CTkFrame(parent, fg_color="transparent")
        footer.pack(fill="x", pady=(0, 40))

        footer_text = ctk.CTkLabel(
            footer,
            text="🔒 Local AI Processing · Data never uploaded to cloud",
            font=Fonts.caption(),
            text_color=Colors.TEXT_QUATERNARY,
        )
        footer_text.pack()

    def _on_browse(self):
        """Open file dialog."""
        files = filedialog.askopenfilenames(
            filetypes=[("Word Documents", "*.docx")],
            title="Select Documents to Process",
        )
        if files:
            self._set_files(list(files))

    def _create_checkmark_icon(self, parent, size=48):
        """Create a professional checkmark icon using canvas."""
        # Handle transparent background
        bg_color = parent.cget("fg_color")
        if bg_color == "transparent" or not bg_color:
            bg_color = Colors.BG_PRIMARY

        canvas = tk.Canvas(
            parent,
            width=size,
            height=size,
            bg=bg_color,
            highlightthickness=0,
        )

        # Draw circle background
        padding = 2
        canvas.create_oval(
            padding, padding,
            size - padding, size - padding,
            fill=Colors.SUCCESS,
            outline="",
        )

        # Draw checkmark
        check_padding = size // 4
        canvas.create_line(
            check_padding, size // 2,
            size // 2 - 2, size - check_padding - 2,
            fill="white",
            width=3,
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
        )
        canvas.create_line(
            size // 2 - 2, size - check_padding - 2,
            size - check_padding, check_padding,
            fill="white",
            width=3,
            capstyle=tk.ROUND,
            joinstyle=tk.ROUND,
        )

        return canvas

    def _set_files(self, files: List[str]):
        """Set selected files and update UI."""
        self.selected_files = files

        # Update drop zone - replace icon with checkmark
        self.upload_icon.pack_forget()
        if hasattr(self, '_checkmark_canvas') and self._checkmark_canvas.winfo_exists():
            self._checkmark_canvas.destroy()

        self._checkmark_canvas = self._create_checkmark_icon(self.upload_icon.master)
        self._checkmark_canvas.pack(pady=(0, 16))

        self.drop_title.configure(text=f"{len(files)} Documents Selected")
        self.drop_title.configure(text_color=Colors.SUCCESS)
        self.drop_subtitle.configure(text="Click button to re-select")
        self.browse_btn.configure(text="Re-select")

        # Update drop zone style
        self.drop_zone.configure(**Styles.DROP_ZONE_SUCCESS)

        self._log(f"Selected {len(files)} files")
        for f in files[:3]:
            self._log(f"  • {Path(f).name}")
        if len(files) > 3:
            self._log(f"  ... and {len(files) - 3} more files")

    def _reset_session(self):
        """Reset the current session."""
        self.selected_files = []
        self.current_entities = []

        # Reset drop zone
        if hasattr(self, '_checkmark_canvas') and self._checkmark_canvas.winfo_exists():
            self._checkmark_canvas.destroy()
        self.upload_icon.pack(pady=(0, 16))
        self.upload_icon.configure(text="☁️")
        self.drop_title.configure(text="Drag & Drop Documents Here")
        self.drop_title.configure(text_color=Colors.TEXT_PRIMARY)
        self.drop_subtitle.configure(
            text="Supports Word (.docx) · Processed locally, data never leaves device"
        )
        self.browse_btn.configure(text="Select Files")
        self.drop_zone.configure(**Styles.DROP_ZONE)

        # Reset progress
        self.overall_progress_bar.set(0)
        self.overall_progress_text.configure(text="0% (0/0 files)")
        self.current_progress_bar.set(0)
        self.current_progress_bar.configure(progress_color=Colors.BRAND)
        self.current_progress_text.configure(text="Waiting")
        self.process_btn.configure(state="normal", text="Start Anonymization")

        # Reset stats
        self.stat_tps.winfo_children()[1].winfo_children()[0].configure(text="—")
        self.stat_memory.winfo_children()[1].winfo_children()[0].configure(text="—")
        self.stat_entities.winfo_children()[1].winfo_children()[0].configure(text="—")
        self.stat_phase.winfo_children()[1].winfo_children()[0].configure(text="Waiting")

        # Hide results
        self.results_card.pack_forget()

        self._log("Session Reset")

    def _log(self, message: str):
        """Add log message."""
        print(f"[{message}]")

    def _check_first_run(self):
        """Check if first run."""
        if settings.is_first_run():
            self._show_onboarding()
        else:
            self._check_model()

    def _show_onboarding(self):
        """Show onboarding dialog."""
        from .onboarding import OnboardingDialog
        OnboardingDialog(self, on_complete=self._on_onboarding_complete)

    def _on_onboarding_complete(self):
        """Handle onboarding completion."""
        settings.mark_first_run_complete()
        self._check_model()

    def _check_model(self):
        """Check and initialize model."""
        # 尝试确保当前选择的是一个已下载的模型
        if not settings.ensure_available_model():
            # 只有在没有任何模型下载时，才显示管理对话框
            self._show_model_dialog()
            return

        current_model_id = settings.get_current_model_id()
        status = settings.get_model_status(current_model_id)

        if status["downloaded"]:
            if not settings.is_model_downloaded(current_model_id):
                settings.set_model_downloaded(current_model_id, True)
            self._init_engine()
        else:
            self._show_model_dialog()

    def _show_model_dialog(self):
        """Show model download dialog."""
        from .model_manager import ModelManagerDialog
        ModelManagerDialog(self, on_complete=self._init_engine, on_switch_model=None)

    def _init_engine(self):
        """Initialize AI engine."""
        model_path = settings.get_model_path()

        if not model_path.exists():
            self.status_text.configure(text="Model Not Found")
            self.status_dot.configure(text_color=Colors.ERROR)
            return

        self.status_text.configure(text="Loading AI...")
        self.status_dot.configure(text_color=Colors.WARNING)

        def load():
            try:
                self.engine = AnonymizerEngine(str(model_path))
                self.after(0, self._on_engine_ready)
            except Exception as e:
                self.after(0, lambda err=e: self._on_engine_error(str(err)))

        threading.Thread(target=load, daemon=True).start()

    def _on_engine_ready(self):
        """Handle engine ready."""
        self.status_text.configure(text="AI Engine Ready")
        self.status_dot.configure(text_color=Colors.SUCCESS)
        self.current_progress_text.configure(text="AI Engine Ready")

    def _on_engine_error(self, error: str):
        """Handle engine error."""
        self.status_text.configure(text="Load Failed")
        self.status_dot.configure(text_color=Colors.ERROR)
        msgbox.showerror("Error", f"Failed to load model: {error}")

    def _on_process(self):
        """Handle process button click."""
        if not self.engine:
            msgbox.showwarning("Warning", "AI Engine Not Ready")
            return

        if not self.selected_files:
            msgbox.showwarning("Warning", "Please select documents first")
            return

        if self.is_processing:
            return

        # Get settings
        entities_str = self.entity_entry.get() or DEFAULT_ENTITIES
        entity_list = [e.strip() for e in entities_str.split(",") if e.strip()]
        mask_template = self.mask_entry.get() or DEFAULT_MASK_TEMPLATE
        iterations = self._get_intensity_value()

        self.is_processing = True
        self.process_btn.configure(state="disabled", text="Processing...")

        # Show results section - pack before footer
        self.results_card.pack(fill="x", pady=(0, 24))

        # Clear previous entities
        for widget in self.entity_list.winfo_children():
            widget.destroy()

        # Track per-file entities and results
        self._file_results = []

        def process_all():
            for i, file_path in enumerate(self.selected_files, 1):
                # Reset current_entities for each file
                self.current_entities = []
                start_time = time.time()

                self.after(
                    0,
                    lambda idx=i, total=len(self.selected_files): self._update_file_progress(
                        idx, total
                    ),
                )

                try:
                    output_path = self.engine.process_docx(
                        file_path,
                        entity_list,
                        mask_template,
                        iterations=iterations,
                        progress_callback=self._on_progress,
                    )
                    duration = time.time() - start_time
                    # Store result for this file
                    self._file_results.append({
                        "file_path": file_path,
                        "output_path": output_path,
                        "entities": self.current_entities.copy(),
                        "duration": duration,
                        "status": "success",
                        "error": "",
                    })
                    self.after(0, lambda p=output_path: self._on_file_complete(p))
                except Exception as e:
                    duration = time.time() - start_time
                    error_msg = str(e)
                    self._file_results.append({
                        "file_path": file_path,
                        "output_path": "",
                        "entities": [],
                        "duration": duration,
                        "status": "failed",
                        "error": error_msg,
                    })
                    self.after(0, lambda err=error_msg: self._on_file_error(err))

            self.after(0, self._on_all_complete)

        threading.Thread(target=process_all, daemon=True).start()

    def _update_file_progress(self, current: int, total: int):
        """Update overall file progress display."""
        overall_progress = (current - 1) / total if total > 0 else 0
        self.overall_progress_bar.set(overall_progress)
        self.overall_progress_text.configure(text=f"{int(overall_progress * 100)}% ({current}/{total} files)")

    def _on_progress(self, current, total, stats):
        """Handle progress update with dual progress bars (throttled for performance)."""
        # Store latest progress data
        self._pending_progress = (current, total, stats)

        # Throttle UI updates to max 10 per second (100ms interval)
        # This prevents event queue overflow during rapid progress callbacks
        if hasattr(self, '_update_scheduled') and self._update_scheduled:
            return

        self._update_scheduled = True

        def update():
            self._update_scheduled = False

            # Get latest progress data (may be newer than when scheduled)
            if not hasattr(self, '_pending_progress') or self._pending_progress is None:
                return

            current, total, stats = self._pending_progress

            # Current file progress
            current_progress = current / total if total > 0 else 0
            self.current_progress_bar.set(current_progress)

            # Update stats
            tps = stats.get("tps", 0)
            memory = stats.get("memory", 0)
            entities = stats.get("replacement_count", 0)
            phase = stats.get("phase", "Processing")

            # Update current file progress text with phase
            phase_short = phase.split(" (")[0] if "(" in phase else phase[:4]
            self.current_progress_text.configure(text=f"{int(current_progress * 100)}% - {phase_short}")

            if tps > 0:
                self.stat_tps.winfo_children()[1].winfo_children()[0].configure(text=f"{tps:.1f}")
            if memory > 0:
                self.stat_memory.winfo_children()[1].winfo_children()[0].configure(text=f"{memory:.0f}")
            if entities >= 0:
                self.stat_entities.winfo_children()[1].winfo_children()[0].configure(text=f"{entities}")
            if phase:
                self.stat_phase.winfo_children()[1].winfo_children()[0].configure(text=phase_short)

            # Update entity preview only on completion (not during progress)
            entity_list = stats.get("recent_entities", [])
            if entity_list and ("Done" in phase):
                self.current_entities = entity_list
                self._update_entity_preview(entity_list)

        # Schedule update with 100ms delay for throttling
        self.after(100, update)

    def _update_entity_preview(self, entities: List[dict]):
        """Update entity preview list."""
        # Remove empty state
        if self.entity_empty.winfo_exists():
            self.entity_empty.destroy()

        # Clear and rebuild
        for widget in self.entity_list.winfo_children():
            widget.destroy()

        # Filter valid entities
        valid_entities = [
            e
            for e in entities
            if e.get("text")
            and len(e["text"]) > 1
            and not (
                e["text"].startswith("[") and e["text"].endswith("]")
            )
        ]

        self.entity_count.configure(text=f"{len(valid_entities)}")

        # Add entity items
        for ent in valid_entities[:20]:  # Limit to 20
            self._create_entity_item(ent)

        if len(valid_entities) > 20:
            more = ctk.CTkLabel(
                self.entity_list,
                text=f"... and {len(valid_entities) - 20} more",
                font=Fonts.caption(),
                text_color=Colors.TEXT_TERTIARY,
            )
            more.pack(pady=8)

    def _create_entity_item(self, entity: dict):
        """Create an entity list item with glass effect."""
        text = entity.get("text", "")
        label = entity.get("label", "Entity")

        item = ctk.CTkFrame(
            self.entity_list,
            fg_color=Colors.BG_SECONDARY,
            corner_radius=Dimensions.CORNER_RADIUS_XSMALL,
            height=40,
        )
        item.pack(fill="x", pady=2)

        # Type badge
        badge = ctk.CTkLabel(
            item,
            text=label,
            font=Fonts.caption_medium(),
            text_color=Colors.BRAND,
            width=80,
        )
        badge.place(x=12, rely=0.5, anchor="w")

        # Text
        text_widget = ctk.CTkLabel(
            item,
            text=text[:40] + ("..." if len(text) > 40 else ""),
            font=Fonts.body_small(),
            text_color=Colors.TEXT_PRIMARY,
        )
        text_widget.place(x=100, rely=0.5, anchor="w")

    def _on_file_complete(self, output_path: str):
        """Handle single file completion."""
        self._log(f"Done: {Path(output_path).name}")

    def _on_file_error(self, error: str):
        """Handle file error."""
        self._log(f"Error: {error}")

    def _on_all_complete(self):
        """Handle all files complete."""
        self.is_processing = False
        self.process_btn.configure(state="normal", text="Processing Complete")

        # Update both progress bars to 100%
        self.overall_progress_bar.set(1)
        self.overall_progress_text.configure(text="100% (Done)")
        self.current_progress_bar.set(1)
        self.current_progress_text.configure(text="100% - Done")
        self.current_progress_bar.configure(progress_color=Colors.SUCCESS)

        # Add to history if auto-save is enabled
        if settings.get("auto_save_history", True) and hasattr(self, '_file_results'):
            for result in self._file_results:
                entry = {
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "filename": Path(result["file_path"]).name,
                    "input_path": result["file_path"],
                    "output_path": result["output_path"],
                    "entities_found": result["entities"],
                    "entity_count": len(result["entities"]),
                    "duration_seconds": result["duration"],
                    "status": result["status"],
                    "error_message": result["error"],
                }
                self._add_history_entry(entry)

        # Clean up
        self._file_results = []

        msgbox.showinfo("Done", "Document Anonymization Complete!")

    def _create_history_view(self):
        """Create the processing history view with CC Switch style."""
        self.history_container = ctk.CTkFrame(
            self.view_container, fg_color=Colors.BG_PRIMARY, corner_radius=0
        )
        self.views["history"] = self.history_container

        # Scrollable content
        scroll_frame = ctk.CTkScrollableFrame(
            self.history_container,
            fg_color="transparent",
            corner_radius=0,
        )
        scroll_frame.pack(fill="both", expand=True)
        scroll_frame.grid_columnconfigure(0, weight=1)

        # Content wrapper
        content = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=48, pady=32)
        content.grid_columnconfigure(0, weight=1)

        # Header actions
        header = ctk.CTkFrame(content, fg_color="transparent")
        header.pack(fill="x", pady=(0, 16))

        title = ctk.CTkLabel(
            header,
            text="Processing History",
            font=Fonts.title_1(),
            text_color=Colors.TEXT_PRIMARY,
        )
        title.pack(side="left")

        # Clear history button
        self.clear_history_btn = ctk.CTkButton(
            header,
            text="Clear History",
            command=self._clear_history,
            **Styles.button_secondary(),
            width=100,
        )
        self.clear_history_btn.pack(side="right")

        # History list container
        self.history_list = ctk.CTkFrame(content, **Styles.CARD)
        self.history_list.pack(fill="both", expand=True)

        # Empty state
        self.history_empty = ctk.CTkLabel(
            self.history_list,
            text="No History",
            font=Fonts.body(),
            text_color=Colors.TEXT_TERTIARY,
        )
        self.history_empty.pack(pady=100)

        # Load history
        self._load_history()

    def _load_history(self):
        """Load and display processing history."""
        # Clear existing items
        for widget in self.history_list.winfo_children():
            if widget != self.history_empty:
                widget.destroy()

        # Get history from settings
        history = settings.get("processing_history", [])

        if not history:
            self.history_empty.pack(pady=100)
            return

        self.history_empty.pack_forget()

        # Display history entries
        for entry in reversed(history):
            self._create_history_item(entry)

    def _create_history_item(self, entry: dict, insert_top: bool = False):
        """Create a history list item."""
        item_frame = ctk.CTkFrame(self.history_list, fg_color="transparent")
        item_frame.pack(fill="x", padx=20, pady=8)

        # Status color
        status_color = Colors.SUCCESS if entry.get("status") == "success" else Colors.ERROR

        # Header row - clickable for expansion
        header = ctk.CTkFrame(item_frame, fg_color=Colors.BG_SECONDARY, corner_radius=12)
        header.pack(fill="x")

        # Click handler for expansion
        def toggle_handler(e, f=item_frame):
            self._toggle_history_item(f)

        header.bind("<Button-1>", toggle_handler)

        # Time
        time_label = ctk.CTkLabel(
            header,
            text=entry.get("timestamp", "Unknown"),
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_SECONDARY,
        )
        time_label.pack(side="left", padx=16, pady=12)
        time_label.bind("<Button-1>", toggle_handler)

        # Filename
        filename = entry.get("filename", "Unknown")
        name_label = ctk.CTkLabel(
            header,
            text=filename[:30] + ("..." if len(filename) > 30 else ""),
            font=Fonts.body(),
            text_color=Colors.TEXT_PRIMARY,
        )
        name_label.pack(side="left", padx=(8, 0), pady=12)
        name_label.bind("<Button-1>", toggle_handler)

        # Status indicator
        is_success = entry.get("status") == "success"
        status_icon = "✓" if is_success else "✗"
        status_label = ctk.CTkLabel(
            header,
            text=status_icon,
            font=Fonts.body(),
            text_color=status_color,
            width=20,
        )
        status_label.pack(side="right", padx=(16, 8), pady=12)
        status_label.bind("<Button-1>", toggle_handler)

        # Entity count (only show count on success, otherwise show failed)
        count = entry.get("entity_count", 0)
        if is_success:
            count_text = f"{count} Entities"
        else:
            count_text = "Failed"
        count_label = ctk.CTkLabel(
            header,
            text=count_text,
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_SECONDARY,
        )
        count_label.pack(side="right", padx=(0, 8), pady=12)
        count_label.bind("<Button-1>", toggle_handler)

        # Details (expandable)
        details = ctk.CTkFrame(item_frame, fg_color="transparent")
        details.pack(fill="x", padx=16, pady=(0, 8))
        details.pack_forget()
        item_frame.details = details
        item_frame.expanded = False

        # Duration
        duration = entry.get("duration_seconds", 0)
        duration_text = f"Duration: {duration:.1f}s" if duration > 0 else ""
        if duration_text:
            duration_label = ctk.CTkLabel(
                details,
                text=duration_text,
                font=Fonts.caption(),
                text_color=Colors.TEXT_TERTIARY,
            )
            duration_label.pack(anchor="w", pady=(8, 4))

        # Paths
        paths_text = f"Input: {entry.get('input_path', '')}\nOutput: {entry.get('output_path', '')}"
        paths_label = ctk.CTkLabel(
            details,
            text=paths_text,
            font=Fonts.caption(),
            text_color=Colors.TEXT_TERTIARY,
            wraplength=600,
            justify="left",
        )
        paths_label.pack(anchor="w", pady=4)

        # Error message if failed
        if entry.get("status") == "failed" and entry.get("error_message"):
            error_label = ctk.CTkLabel(
                details,
                text=f"Error: {entry.get('error_message')}",
                font=Fonts.caption(),
                text_color=Colors.ERROR,
                wraplength=600,
                justify="left",
            )
            error_label.pack(anchor="w", pady=4)

        # Entities found
        entities = entry.get("entities_found", [])
        if entities:
            entities_text = "Detected: " + ", ".join([e.get("text", "") for e in entities[:5]])
            if len(entities) > 5:
                entities_text += f" ... and {len(entities) - 5} more"
            entities_label = ctk.CTkLabel(
                details,
                text=entities_text,
                font=Fonts.caption(),
                text_color=Colors.TEXT_SECONDARY,
                wraplength=600,
                justify="left",
            )
            entities_label.pack(anchor="w", pady=4)

    def _toggle_history_item(self, item_frame):
        """Toggle history item expansion."""
        if item_frame.expanded:
            item_frame.details.pack_forget()
            item_frame.expanded = False
        else:
            item_frame.details.pack(fill="x", padx=16, pady=(0, 8))
            item_frame.expanded = True

    def _clear_history(self):
        """Clear all processing history."""
        if msgbox.askyesno("Confirm", "Are you sure you want to clear all history?"):
            settings.set("processing_history", [])
            self._load_history()

    def _add_history_entry(self, entry: dict):
        """Add a new history entry - optimized to only append to UI."""
        history = settings.get("processing_history", [])
        history.append(entry)
        # Keep only last 100 entries
        if len(history) > 100:
            history = history[-100:]
        settings.set("processing_history", history)

        # Only create UI if history view is currently visible
        if (hasattr(self, 'history_list') and self.history_list.winfo_exists() and
            self.current_view == "history"):
            # Reload the list to show the new entry
            self._load_history()

    def _create_settings_view(self):
        """Create the settings view with CC Switch style."""
        self.settings_container = ctk.CTkFrame(
            self.view_container, fg_color=Colors.BG_PRIMARY, corner_radius=0
        )
        self.views["settings"] = self.settings_container

        # Scrollable content
        scroll_frame = ctk.CTkScrollableFrame(
            self.settings_container,
            fg_color="transparent",
            corner_radius=0,
        )
        scroll_frame.pack(fill="both", expand=True)
        scroll_frame.grid_columnconfigure(0, weight=1)

        # Content wrapper - wider for settings
        content = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=100, pady=32)
        content.grid_columnconfigure(0, weight=1)

        # AI Model Section
        model_section = self._create_settings_section(content, "AI Model")
        model_section.pack(fill="x", pady=(0, 16))

        # Current model info
        current_model_id = settings.get_current_model_id()
        # Fail Fast: 如果模型ID不存在，使用默认模型
        if current_model_id not in AVAILABLE_MODELS:
            current_model_id = DEFAULT_MODEL_ID
        current_model = AVAILABLE_MODELS.get(current_model_id, AVAILABLE_MODELS[DEFAULT_MODEL_ID])

        model_info_frame = ctk.CTkFrame(model_section, fg_color="transparent")
        model_info_frame.pack(fill="x", padx=20, pady=16)

        ctk.CTkLabel(
            model_info_frame,
            text="Current Model",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY
        ).pack(anchor="w")

        self.current_model_label = ctk.CTkLabel(
            model_info_frame,
            text=current_model["name"],
            font=Fonts.headline(),
            text_color=Colors.TEXT_PRIMARY
        )
        self.current_model_label.pack(anchor="w", pady=(4, 0))

        self.current_model_desc = ctk.CTkLabel(
            model_info_frame,
            text=current_model["description"],
            font=Fonts.body_small(),
            text_color=Colors.TEXT_SECONDARY
        )
        self.current_model_desc.pack(anchor="w")

        # Manage models button
        manage_btn = ctk.CTkButton(
            model_section,
            text="Manage Models",
            command=self._show_model_manager,
            fg_color=Colors.BRAND,
            hover_color=Colors.BRAND_HOVER,
            text_color=Colors.TEXT_WHITE,
            font=Fonts.button(),
            height=40,
            corner_radius=Dimensions.CORNER_RADIUS_PILL
        )
        manage_btn.pack(fill="x", padx=20, pady=(0, 12))

        # Custom model button
        custom_model_btn = ctk.CTkButton(
            model_section,
            text="Select Custom Model File (.gguf)",
            command=self._on_select_custom_model,
            fg_color="transparent",
            border_width=1,
            border_color=Colors.BRAND,
            text_color=Colors.BRAND,
            hover_color=Colors.BRAND_LIGHT,
            font=Fonts.button(),
            height=40,
            corner_radius=Dimensions.CORNER_RADIUS_PILL
        )
        custom_model_btn.pack(fill="x", padx=20, pady=(0, 16))

        # AI Model Settings Section
        ai_section = self._create_settings_section(content, "AI Model Settings")
        ai_section.pack(fill="x", pady=(0, 16))

        # System Prompt
        prompt_label = ctk.CTkLabel(
            ai_section,
            text="System Prompt",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        prompt_label.pack(anchor="w", pady=(16, 8))

        self.system_prompt_text = ctk.CTkTextbox(
            ai_section,
            height=100,
            font=Fonts.body_small(),
            fg_color="#F5F5F7",
            border_color="#E5E5EA",
            border_width=1,
            corner_radius=12,
        )
        self.system_prompt_text.pack(fill="x")
        # Use saved setting or default prompt with entities placeholder
        saved_prompt = settings.get("llm_system_prompt", "")
        if saved_prompt:
            self.system_prompt_text.insert("1.0", saved_prompt)
        else:
            # Show default prompt with default entities filled in
            default_entities = settings.get("default_entities", DEFAULT_ENTITIES)
            self.system_prompt_text.insert("1.0", DEFAULT_SYSTEM_PROMPT.format(entities=default_entities))

        # Temperature
        temp_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        temp_frame.pack(fill="x", pady=(16, 8))

        temp_label = ctk.CTkLabel(
            temp_frame,
            text="Temperature",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        temp_label.pack(side="left")

        self.temp_value_label = ctk.CTkLabel(
            temp_frame,
            text=f"{settings.get('llm_temperature', 0.2):.1f}",
            font=Fonts.body_small(),
            text_color=Colors.BRAND,
        )
        self.temp_value_label.pack(side="right")

        self.temp_slider = ctk.CTkSlider(
            ai_section,
            from_=0.0,
            to=1.0,
            number_of_steps=20,
            command=self._on_temp_change,
            **Styles.SLIDER,
        )
        self.temp_slider.set(settings.get("llm_temperature", 0.2))
        self.temp_slider.pack(fill="x", pady=(0, 16))

        # Max Tokens
        tokens_frame = ctk.CTkFrame(ai_section, fg_color="transparent")
        tokens_frame.pack(fill="x")

        tokens_label = ctk.CTkLabel(
            tokens_frame,
            text="Max Tokens",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        tokens_label.pack(side="left")

        self.max_tokens_entry = ctk.CTkEntry(
            tokens_frame,
            width=100,
            **Styles.INPUT,
        )
        self.max_tokens_entry.pack(side="right")
        self.max_tokens_entry.insert(0, str(settings.get("llm_max_tokens", 1024)))

        # Processing Defaults Section
        proc_section = self._create_settings_section(content, "Processing Defaults")
        proc_section.pack(fill="x", pady=(0, 16))

        # Default Entities
        entities_label = ctk.CTkLabel(
            proc_section,
            text="Default Entity Types",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        entities_label.pack(anchor="w", pady=(16, 8))

        self.default_entities_entry = ctk.CTkEntry(
            proc_section,
            **Styles.INPUT,
        )
        self.default_entities_entry.pack(fill="x")
        self.default_entities_entry.insert(0, settings.get("default_entities", DEFAULT_ENTITIES))

        # Default Mask Template
        mask_label = ctk.CTkLabel(
            proc_section,
            text="Default Mask Template",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        mask_label.pack(anchor="w", pady=(16, 8))

        self.default_mask_entry = ctk.CTkEntry(
            proc_section,
            **Styles.INPUT,
        )
        self.default_mask_entry.pack(fill="x", pady=(0, 16))
        self.default_mask_entry.insert(0, settings.get("default_mask_template", DEFAULT_MASK_TEMPLATE))

        # Default Iterations
        iter_frame = ctk.CTkFrame(proc_section, fg_color="transparent")
        iter_frame.pack(fill="x")

        iter_label = ctk.CTkLabel(
            iter_frame,
            text="Default Intensity",
            font=Fonts.caption_medium(),
            text_color=Colors.TEXT_TERTIARY,
        )
        iter_label.pack(side="left")

        self.iter_value_label = ctk.CTkLabel(
            iter_frame,
            text=f"{settings.get('default_iterations', 2)} Passes",
            font=Fonts.body_small(),
            text_color=Colors.BRAND,
        )
        self.iter_value_label.pack(side="right")

        self.iter_slider = ctk.CTkSlider(
            proc_section,
            from_=1,
            to=5,
            number_of_steps=4,
            command=self._on_iter_change,
            **Styles.SLIDER,
        )
        self.iter_slider.set(settings.get("default_iterations", 2))
        self.iter_slider.pack(fill="x", pady=(8, 0))

        # Application Settings Section
        app_section = self._create_settings_section(content, "App Settings")
        app_section.pack(fill="x", pady=(0, 16))

        # Auto-save history toggle
        autosave_frame = ctk.CTkFrame(app_section, fg_color="transparent")
        autosave_frame.pack(fill="x", pady=16)

        autosave_label = ctk.CTkLabel(
            autosave_frame,
            text="Auto-save History",
            font=Fonts.body(),
            text_color=Colors.TEXT_PRIMARY,
        )
        autosave_label.pack(side="left")

        self.autosave_switch = ctk.CTkSwitch(
            autosave_frame,
            text="",
            onvalue=True,
            offvalue=False,
            progress_color=Colors.BRAND,
        )
        self.autosave_switch.pack(side="right")
        self.autosave_switch.select() if settings.get("auto_save_history", True) else self.autosave_switch.deselect()

        # Save button
        save_btn = ctk.CTkButton(
            content,
            text="Save Settings",
            command=self._save_settings,
            **Styles.button_primary(),
        )
        save_btn.pack(fill="x", pady=(0, 16))

        # Danger Zone Section
        danger_section = self._create_settings_section(content, "Danger Zone")
        danger_section.pack(fill="x")

        danger_label = ctk.CTkLabel(
            danger_section,
            text="Actions below are irreversible. Proceed with caution.",
            font=Fonts.caption(),
            text_color=Colors.ERROR,
        )
        danger_label.pack(anchor="w", pady=(16, 8))

        # Reset buttons row
        danger_buttons = ctk.CTkFrame(danger_section, fg_color="transparent")
        danger_buttons.pack(fill="x", pady=(0, 16))
        danger_buttons.grid_columnconfigure(0, weight=1)
        danger_buttons.grid_columnconfigure(1, weight=1)

        reset_settings_btn = ctk.CTkButton(
            danger_buttons,
            text="Reset All Settings",
            command=self._reset_all_settings,
            fg_color=Colors.ERROR_LIGHT,
            hover_color="#FFD1CF",
            text_color=Colors.ERROR,
            corner_radius=Dimensions.CORNER_RADIUS_PILL,
        )
        reset_settings_btn.grid(row=0, column=0, sticky="ew", padx=(0, 8))

        clear_history_btn = ctk.CTkButton(
            danger_buttons,
            text="Clear History",
            command=self._clear_history,
            fg_color=Colors.ERROR_LIGHT,
            hover_color="#FFD1CF",
            text_color=Colors.ERROR,
            corner_radius=Dimensions.CORNER_RADIUS_PILL,
        )
        clear_history_btn.grid(row=0, column=1, sticky="ew", padx=(8, 0))

    def _create_settings_section(self, parent, title: str) -> ctk.CTkFrame:
        """Create a settings section card."""
        section = ctk.CTkFrame(parent, **Styles.CARD)

        section_title = ctk.CTkLabel(
            section,
            text=title,
            font=Fonts.title_3(),
            text_color=Colors.TEXT_PRIMARY,
        )
        section_title.pack(anchor="w", padx=20, pady=(16, 0))

        return section

    def _on_temp_change(self, value):
        """Handle temperature slider change."""
        self.temp_value_label.configure(text=f"{float(value):.1f}")

    def _on_iter_change(self, value):
        """Handle iterations slider change."""
        self.iter_value_label.configure(text=f"{int(value)} Passes")

    def _save_settings(self):
        """Save all settings."""
        settings.set("llm_system_prompt", self.system_prompt_text.get("1.0", "end-1c"))
        settings.set("llm_temperature", round(float(self.temp_slider.get()), 1))
        settings.set("llm_max_tokens", int(self.max_tokens_entry.get() or 1024))
        settings.set("default_entities", self.default_entities_entry.get())
        settings.set("default_mask_template", self.default_mask_entry.get())
        settings.set("default_iterations", int(self.iter_slider.get()))
        settings.set("auto_save_history", bool(self.autosave_switch.get()))

        msgbox.showinfo("Settings", "Settings Saved")

    def _reset_all_settings(self):
        """Reset all settings to defaults."""
        if msgbox.askyesno("Confirm", "Are you sure you want to reset all settings? This will restore defaults."):
            settings.set("llm_system_prompt", "")
            settings.set("llm_temperature", 0.2)
            settings.set("llm_max_tokens", 1024)
            settings.set("default_entities", DEFAULT_ENTITIES)
            settings.set("default_mask_template", DEFAULT_MASK_TEMPLATE)
            settings.set("default_iterations", 2)
            settings.set("auto_save_history", True)

            # Reload view
            self.settings_container.destroy()
            self._create_settings_view()
            self._switch_view("settings")

            msgbox.showinfo("Settings", "All settings reset to defaults")

    def _show_settings(self):
        """Show settings dialog (legacy - now switches to settings view)."""
        self._switch_view("settings")

    def _show_model_manager(self):
        """Show model manager dialog."""
        from .model_manager import ModelManagerDialog

        def on_switch_model(model_id):
            """Handle model switch."""
            # Update the current model display in settings
            # Fail Fast: 如果模型ID不存在，使用默认模型
            if model_id not in AVAILABLE_MODELS:
                model_id = DEFAULT_MODEL_ID
            current_model = AVAILABLE_MODELS.get(model_id, AVAILABLE_MODELS[DEFAULT_MODEL_ID])
            self.current_model_label.configure(text=current_model["name"])
            self.current_model_desc.configure(text=current_model["description"])

            # Reinitialize engine with new model
            self._reinit_engine()

        ModelManagerDialog(self, on_complete=None, on_switch_model=on_switch_model)

    def _on_select_custom_model(self):
        """Select a custom .gguf model file."""
        path = filedialog.askopenfilename(
            filetypes=[("GGUF Models", "*.gguf")],
            title="Select Custom Model File"
        )
        if not path:
            return

        try:
            # Update settings
            settings.set_model_path(Path(path))
            settings.set_current_model_id("custom")
            
            # Update UI
            self.current_model_label.configure(text="Custom Model")
            self.current_model_desc.configure(text=str(Path(path).name))
            
            # Reinitialize
            self._reinit_engine()
            msgbox.showinfo("Success", f"Switched to custom model:\n{Path(path).name}")
        except Exception as e:
            msgbox.showerror("Error", f"Failed to set custom model: {e}")

    def _reinit_engine(self):
        """Reinitialize the AI engine with current model."""
        model_path = settings.get_model_path()

        if not model_path.exists():
            self.status_text.configure(text="Model Not Found")
            self.status_dot.configure(text_color=Colors.ERROR)
            return

        self.status_text.configure(text="Switching Model...")
        self.status_dot.configure(text_color=Colors.WARNING)
        self.current_progress_text.configure(text="Loading New Model...")

        def load():
            try:
                # Release old engine if exists (set to None first to avoid __del__ issues)
                old_engine = self.engine
                self.engine = None
                if old_engine:
                    import gc
                    gc.collect()

                self.engine = AnonymizerEngine(str(model_path))
                self.after(0, self._on_engine_ready)
            except Exception as e:
                self.after(0, lambda err=e: self._on_engine_error(str(err)))

        threading.Thread(target=load, daemon=True).start()


if __name__ == "__main__":
    app = MainWindow()
    app.mainloop()
