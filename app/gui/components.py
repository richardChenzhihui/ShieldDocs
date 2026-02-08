"""
Premium UI Components for Legal Anonymizer Pro
Silicon Valley AI Startup - Polished Components
"""

import tkinter as tk
from tkinter import ttk
import customtkinter as ctk
from typing import Optional, Callable, List, Tuple
from pathlib import Path
from .styles import Colors, Fonts, Dimensions, Styles


class Card(ctk.CTkFrame):
    """Modern card component with elevation effect."""

    def __init__(self, master, bordered=False, elevated=True, dark=False, **kwargs):
        if dark:
            style = Styles.CARD_DARK.copy()
        elif bordered:
            style = Styles.CARD_BORDERED.copy()
        else:
            style = Styles.CARD.copy()
        style = {**style, **kwargs}
        super().__init__(master, **style)


class IconButton(ctk.CTkButton):
    """Modern button with icon support."""

    def __init__(self, master, icon="", text="", variant="primary", size="medium", **kwargs):
        self.variant = variant
        self.size = size

        # Select style based on variant and size
        if size == "large":
            font = Fonts.button_large()
            height = Dimensions.BUTTON_HEIGHT_LARGE
        elif size == "small":
            font = Fonts.button_small()
            height = Dimensions.BUTTON_HEIGHT_SMALL
        else:
            font = Fonts.button()
            height = Dimensions.BUTTON_HEIGHT

        if variant == "primary":
            style = Styles.button_primary(font=font)
        elif variant == "secondary":
            style = Styles.button_secondary(font=font)
        elif variant == "ghost":
            style = Styles.button_ghost(font=font)
        elif variant == "dark":
            style = Styles.button_dark(font=font)
        else:
            style = Styles.button_primary(font=font)

        style['height'] = height
        full_text = f"{icon} {text}" if icon and text else icon or text
        style = {**style, **kwargs}

        super().__init__(master, text=full_text, **style)


class PrivacyBadge(ctk.CTkFrame):
    """Privacy badge showing local processing status."""

    def __init__(self, master, **kwargs):
        super().__init__(
            master,
            fg_color=Colors.PURPLE_LIGHT,
            corner_radius=Dimensions.CORNER_RADIUS_PILL,
            height=28,
            **kwargs
        )

        self.icon = ctk.CTkLabel(
            self,
            text="🔒",
            font=Fonts.caption()
        )
        self.icon.pack(side="left", padx=(10, 4))

        self.label = ctk.CTkLabel(
            self,
            text="本地处理",
            font=Fonts.caption_medium(),
            text_color=Colors.PURPLE
        )
        self.label.pack(side="left", padx=(0, 10))


class DropZone(ctk.CTkFrame):
    """Enhanced drag-and-drop zone with modern visual feedback."""

    def __init__(self, master, on_files_dropped: Optional[Callable[[List[str]], None]] = None, **kwargs):
        self.on_files_dropped = on_files_dropped
        self.is_dragging = False
        self.has_files = False

        style = Styles.DROP_ZONE.copy()
        style.update(kwargs)
        super().__init__(master, **style)

        # Configure grid
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Content container
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.grid(row=0, column=0, padx=60, pady=50)

        # Shield/Privacy icon at top
        self.privacy_badge = PrivacyBadge(self.content)
        self.privacy_badge.pack(pady=(0, 24))

        # Large document icon
        self.icon_label = ctk.CTkLabel(
            self.content,
            text="📄",
            font=ctk.CTkFont(size=64)
        )
        self.icon_label.pack()

        # Title
        self.title_label = ctk.CTkLabel(
            self.content,
            text="拖放文档到这里",
            font=Fonts.title_2(),
            text_color=Colors.TEXT_PRIMARY
        )
        self.title_label.pack(pady=(16, 4))

        # Subtitle with privacy emphasis
        self.subtitle_label = ctk.CTkLabel(
            self.content,
            text="支持 Word 文档 (.docx) · 本地处理，数据不出设备",
            font=Fonts.body_small(),
            text_color=Colors.TEXT_SECONDARY
        )
        self.subtitle_label.pack()

        # Browse button
        self.browse_btn = ctk.CTkButton(
            self.content,
            text="或点击浏览文件",
            command=self._on_browse,
            fg_color="transparent",
            hover_color=Colors.BG_SECONDARY,
            text_color=Colors.BRAND,
            font=Fonts.body(),
            corner_radius=Dimensions.CORNER_RADIUS_SMALL,
            height=40
        )
        self.browse_btn.pack(pady=(20, 0))

        # File list frame (hidden initially)
        self.file_list_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.file_list_frame.grid(row=1, column=0, padx=24, pady=(0, 24), sticky="ew")
        self.file_list_frame.grid_remove()

        self.file_labels: List[ctk.CTkLabel] = []
        self.selected_files: List[str] = []

    def _on_browse(self):
        """Open file dialog to select files."""
        from tkinter import filedialog
        files = filedialog.askopenfilenames(
            filetypes=[("Word Documents", "*.docx")],
            title="选择要处理的文档"
        )
        if files:
            self.set_files(list(files))

    def set_files(self, files: List[str]):
        """Set the selected files and update UI."""
        self.selected_files = files
        self.has_files = len(files) > 0

        # Clear existing labels
        for label in self.file_labels:
            label.destroy()
        self.file_labels = []

        if files:
            self.file_list_frame.grid()
            self.configure(**Styles.DROP_ZONE_SUCCESS)

            # File count header
            count_label = ctk.CTkLabel(
                self.file_list_frame,
                text=f"已选择 {len(files)} 个文档",
                font=Fonts.headline(),
                text_color=Colors.SUCCESS
            )
            count_label.pack(anchor="w", pady=(0, 12))
            self.file_labels.append(count_label)

            # File list
            for file_path in files[:5]:  # Show max 5 files
                filename = Path(file_path).name
                label = ctk.CTkLabel(
                    self.file_list_frame,
                    text=f"  • {filename}",
                    font=Fonts.body_small(),
                    text_color=Colors.TEXT_SECONDARY
                )
                label.pack(anchor="w", pady=3)
                self.file_labels.append(label)

            if len(files) > 5:
                more_label = ctk.CTkLabel(
                    self.file_list_frame,
                    text=f"  ... 还有 {len(files) - 5} 个文件",
                    font=Fonts.body_small(),
                    text_color=Colors.TEXT_TERTIARY
                )
                more_label.pack(anchor="w", pady=3)
                self.file_labels.append(more_label)

            # Update title
            self.icon_label.configure(text="✅")
            self.title_label.configure(text=f"已选择 {len(files)} 个文档")
            self.title_label.configure(text_color=Colors.SUCCESS)
            self.subtitle_label.configure(text="点击浏览可添加或替换文件")
        else:
            self._reset_state()

        if self.on_files_dropped:
            self.on_files_dropped(files)

    def _reset_state(self):
        """Reset to initial state."""
        self.file_list_frame.grid_remove()
        self.configure(**Styles.DROP_ZONE)
        self.icon_label.configure(text="📄")
        self.title_label.configure(text="拖放文档到这里")
        self.title_label.configure(text_color=Colors.TEXT_PRIMARY)
        self.subtitle_label.configure(text="支持 Word 文档 (.docx) · 本地处理，数据不出设备")

    def get_files(self) -> List[str]:
        """Get the list of selected files."""
        return self.selected_files

    def set_drag_active(self, active: bool):
        """Set visual state for drag hover."""
        self.is_dragging = active
        if active:
            self.configure(**Styles.DROP_ZONE_ACTIVE)
            self.title_label.configure(text="释放以添加文件")
            self.icon_label.configure(text="📥")
        else:
            if self.has_files:
                self.configure(**Styles.DROP_ZONE_SUCCESS)
                count = len(self.selected_files)
                self.title_label.configure(text=f"已选择 {count} 个文档")
                self.icon_label.configure(text="✅")
            else:
                self.configure(**Styles.DROP_ZONE)
                self.title_label.configure(text="拖放文档到这里")
                self.icon_label.configure(text="📄")


class ProgressCard(ctk.CTkFrame):
    """Modern progress card with detailed stats."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **Styles.CARD_BORDERED)

        self.grid_columnconfigure(0, weight=1)

        # Status header with icon
        self.status_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.status_frame.grid(row=0, column=0, padx=24, pady=(20, 12), sticky="ew")
        self.status_frame.grid_columnconfigure(1, weight=1)

        self.status_icon = ctk.CTkLabel(
            self.status_frame,
            text="⏳",
            font=ctk.CTkFont(size=24)
        )
        self.status_icon.grid(row=0, column=0, padx=(0, 12))

        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="准备就绪",
            font=Fonts.headline(),
            text_color=Colors.TEXT_PRIMARY
        )
        self.status_label.grid(row=0, column=1, sticky="w")

        self.status_detail = ctk.CTkLabel(
            self.status_frame,
            text="等待文档处理",
            font=Fonts.body_small(),
            text_color=Colors.TEXT_SECONDARY
        )
        self.status_detail.grid(row=1, column=1, sticky="w", pady=(4, 0))

        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(self, **Styles.PROGRESS_BAR)
        self.progress_bar.grid(row=1, column=0, padx=24, pady=12, sticky="ew")
        self.progress_bar.set(0)

        # Stats row
        self.stats_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.stats_frame.grid(row=2, column=0, padx=24, pady=(8, 20), sticky="ew")
        self.stats_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        self.tps_label = self._create_stat(self.stats_frame, 0, "处理速度", "—", "TPS")
        self.memory_label = self._create_stat(self.stats_frame, 1, "内存占用", "—", "MB")
        self.entities_label = self._create_stat(self.stats_frame, 2, "识别实体", "—", "个")
        self.phase_label = self._create_stat(self.stats_frame, 3, "当前阶段", "—", "")

    def _create_stat(self, parent, column: int, title: str, value: str, unit: str):
        """Create a stat display."""
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.grid(row=0, column=column, padx=8)

        title_label = ctk.CTkLabel(
            frame,
            text=title,
            font=Fonts.caption(),
            text_color=Colors.TEXT_TERTIARY
        )
        title_label.pack()

        value_container = ctk.CTkFrame(frame, fg_color="transparent")
        value_container.pack()

        value_label = ctk.CTkLabel(
            value_container,
            text=value,
            font=Fonts.body(),
            text_color=Colors.TEXT_PRIMARY
        )
        value_label.pack(side="left")

        if unit:
            unit_label = ctk.CTkLabel(
                value_container,
                text=f" {unit}",
                font=Fonts.caption(),
                text_color=Colors.TEXT_SECONDARY
            )
            unit_label.pack(side="left")

        return value_label

    def update_progress(self, progress: float, status: str = "", detail: str = ""):
        """Update progress bar and status."""
        self.progress_bar.set(progress)
        if status:
            self.status_label.configure(text=status)
        if detail:
            self.status_detail.configure(text=detail)

        # Update icon based on status
        if "完成" in status or "成功" in status:
            self.status_icon.configure(text="✅")
            self.status_label.configure(text_color=Colors.SUCCESS)
        elif "错误" in status or "失败" in status:
            self.status_icon.configure(text="❌")
            self.status_label.configure(text_color=Colors.ERROR)
        elif "处理" in status or "扫描" in status or "反思" in status:
            self.status_icon.configure(text="⚙️")
            self.status_label.configure(text_color=Colors.BRAND)
        else:
            self.status_icon.configure(text="⏳")
            self.status_label.configure(text_color=Colors.TEXT_PRIMARY)

    def update_stats(self, tps: float = 0, memory: float = 0, entities: int = 0, phase: str = ""):
        """Update statistics display."""
        if tps > 0:
            self.tps_label.configure(text=f"{tps:.1f}")
        if memory > 0:
            self.memory_label.configure(text=f"{memory:.0f}")
        if entities >= 0:
            self.entities_label.configure(text=f"{entities}")
        if phase:
            self.phase_label.configure(text=phase)

    def reset(self):
        """Reset to initial state."""
        self.progress_bar.set(0)
        self.status_icon.configure(text="⏳")
        self.status_label.configure(text="准备就绪", text_color=Colors.TEXT_PRIMARY)
        self.status_detail.configure(text="等待文档处理")
        self.tps_label.configure(text="—")
        self.memory_label.configure(text="—")
        self.entities_label.configure(text="—")
        self.phase_label.configure(text="—")


class EntityTag(ctk.CTkFrame):
    """Modern tag for displaying identified entities."""

    # Color mapping for different entity types
    COLORS = {
        "company": (Colors.BLUE, Colors.BLUE_LIGHT),
        "person": (Colors.GREEN, Colors.GREEN_LIGHT),
        "address": (Colors.ORANGE, Colors.ORANGE_LIGHT),
        "contact": (Colors.PURPLE, Colors.PURPLE_LIGHT),
        "financial": (Colors.RED, Colors.RED_LIGHT),
        "legal": (Colors.TEAL, Colors.TEAL_LIGHT),
        "default": (Colors.TEXT_SECONDARY, Colors.BG_SECONDARY),
    }

    def __init__(self, master, entity_type: str, entity_text: str, **kwargs):
        # Determine colors based on entity type
        entity_key = self._get_entity_key(entity_type)
        text_color, bg_color = self.COLORS.get(entity_key, self.COLORS["default"])

        super().__init__(
            master,
            fg_color=bg_color,
            corner_radius=Dimensions.CORNER_RADIUS_SMALL,
            height=32,
            **kwargs
        )

        # Entity type badge
        self.type_badge = ctk.CTkLabel(
            self,
            text=entity_type,
            font=Fonts.caption_medium(),
            text_color=text_color,
            width=90
        )
        self.type_badge.pack(side="left", padx=(12, 8))

        # Separator
        separator = ctk.CTkFrame(self, width=1, height=16, fg_color=Colors.BORDER)
        separator.pack(side="left")

        # Entity text
        self.text_label = ctk.CTkLabel(
            self,
            text=entity_text[:30] + ("..." if len(entity_text) > 30 else ""),
            font=Fonts.body_small(),
            text_color=Colors.TEXT_PRIMARY
        )
        self.text_label.pack(side="left", padx=(8, 12))

    def _get_entity_key(self, entity_type: str) -> str:
        """Map entity type to color key."""
        entity_lower = entity_type.lower()
        if any(x in entity_lower for x in ["公司", "company", "企业", "机构"]):
            return "company"
        elif any(x in entity_lower for x in ["人名", "person", "姓名", "个人"]):
            return "person"
        elif any(x in entity_lower for x in ["地址", "address", "地点", "位置"]):
            return "address"
        elif any(x in entity_lower for x in ["联系", "contact", "电话", "邮件", "方式", "手机"]):
            return "contact"
        elif any(x in entity_lower for x in ["金融", "financial", "银行", "账户", "金额", "资金"]):
            return "financial"
        elif any(x in entity_lower for x in ["法律", "legal", "实体", "entity"]):
            return "legal"
        return "default"


class SettingsPanel(ctk.CTkFrame):
    """Modern settings panel with clean layout."""

    def __init__(self, master, title: str = "设置", **kwargs):
        super().__init__(master, **Styles.CARD)

        self.is_expanded = True

        # Header
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.pack(fill="x", padx=20, pady=16)
        self.header.bind("<Button-1>", lambda e: self.toggle())

        self.icon_label = ctk.CTkLabel(
            self.header,
            text="⚙️",
            font=Fonts.body()
        )
        self.icon_label.pack(side="left", padx=(0, 8))
        self.icon_label.bind("<Button-1>", lambda e: self.toggle())

        self.title_label = ctk.CTkLabel(
            self.header,
            text=title,
            font=Fonts.headline(),
            text_color=Colors.TEXT_PRIMARY
        )
        self.title_label.pack(side="left")
        self.title_label.bind("<Button-1>", lambda e: self.toggle())

        self.toggle_btn = ctk.CTkLabel(
            self.header,
            text="▼",
            font=Fonts.body_small(),
            text_color=Colors.TEXT_TERTIARY,
            width=20
        )
        self.toggle_btn.pack(side="right")
        self.toggle_btn.bind("<Button-1>", lambda e: self.toggle())

        # Content frame
        self.content = ctk.CTkFrame(self, fg_color="transparent")
        self.content.pack(fill="x", padx=20, pady=(0, 20))

    def toggle(self):
        """Toggle panel expansion."""
        self.is_expanded = not self.is_expanded
        if self.is_expanded:
            self.content.pack(fill="x", padx=20, pady=(0, 20))
            self.toggle_btn.configure(text="▼")
        else:
            self.content.pack_forget()
            self.toggle_btn.configure(text="▶")

    def get_content_frame(self) -> ctk.CTkFrame:
        """Get the content frame to add widgets to."""
        return self.content


class LogPanel(ctk.CTkFrame):
    """Modern log panel with clean styling."""

    def __init__(self, master, **kwargs):
        super().__init__(master, **Styles.CARD_BORDERED)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # Header
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.grid(row=0, column=0, padx=20, pady=(16, 12), sticky="ew")

        self.icon_label = ctk.CTkLabel(
            self.header,
            text="📝",
            font=Fonts.body()
        )
        self.icon_label.pack(side="left", padx=(0, 8))

        self.title_label = ctk.CTkLabel(
            self.header,
            text="处理日志",
            font=Fonts.headline(),
            text_color=Colors.TEXT_PRIMARY
        )
        self.title_label.pack(side="left")

        self.clear_btn = ctk.CTkButton(
            self.header,
            text="清除",
            command=self.clear,
            width=60,
            height=32,
            fg_color="transparent",
            hover_color=Colors.BG_SECONDARY,
            text_color=Colors.TEXT_SECONDARY,
            font=Fonts.caption(),
            corner_radius=Dimensions.CORNER_RADIUS_SMALL
        )
        self.clear_btn.pack(side="right")

        # Text widget with modern styling
        self.text_widget = ctk.CTkTextbox(
            self,
            font=Fonts.body_small(),
            text_color=Colors.TEXT_SECONDARY,
            fg_color=Colors.BG_TERTIARY,
            corner_radius=Dimensions.CORNER_RADIUS_SMALL,
            wrap="word"
        )
        self.text_widget.grid(row=1, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.text_widget.configure(state="disabled")

    def log(self, message: str, tag: str = ""):
        """Add a log message."""
        self.text_widget.configure(state="normal")

        # Add timestamp
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.text_widget.insert("end", f"[{timestamp}] ", "timestamp")
        self.text_widget.insert("end", message + "\n", tag)
        self.text_widget.configure(state="disabled")
        self.text_widget.see("end")

    def clear(self):
        """Clear all log messages."""
        self.text_widget.configure(state="normal")
        self.text_widget.delete("1.0", "end")
        self.text_widget.configure(state="disabled")


class SidebarItem(ctk.CTkFrame):
    """Sidebar navigation item."""

    def __init__(self, master, icon: str, text: str, active: bool = False, command=None, **kwargs):
        self.is_active = active
        self.command = command

        bg_color = Colors.BRAND_LIGHT if active else "transparent"
        text_color = Colors.BRAND if active else Colors.TEXT_PRIMARY

        super().__init__(
            master,
            fg_color=bg_color,
            corner_radius=Dimensions.CORNER_RADIUS_SMALL,
            height=Dimensions.SIDEBAR_ITEM_HEIGHT,
            **kwargs
        )

        self.icon_label = ctk.CTkLabel(
            self,
            text=icon,
            font=Fonts.body()
        )
        self.icon_label.pack(side="left", padx=(16, 12))

        self.text_label = ctk.CTkLabel(
            self,
            text=text,
            font=Fonts.body(),
            text_color=text_color
        )
        self.text_label.pack(side="left")

        # Indicator for active state
        if active:
            self.indicator = ctk.CTkFrame(
                self,
                width=3,
                height=20,
                fg_color=Colors.BRAND,
                corner_radius=1.5
            )
            self.indicator.place(relx=0, rely=0.5, anchor="w")

        self.bind("<Button-1>", self._on_click)
        self.icon_label.bind("<Button-1>", self._on_click)
        self.text_label.bind("<Button-1>", self._on_click)

    def _on_click(self, event):
        """Handle click event."""
        if self.command:
            self.command()

    def set_active(self, active: bool):
        """Set active state."""
        self.is_active = active
        if active:
            self.configure(fg_color=Colors.BRAND_LIGHT)
            self.text_label.configure(text_color=Colors.BRAND)
        else:
            self.configure(fg_color="transparent")
            self.text_label.configure(text_color=Colors.TEXT_PRIMARY)
