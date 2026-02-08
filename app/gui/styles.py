"""
Apple Glassmorphism Theme for ShieldDocs
Modern transparent glass aesthetic with frosted effects
"""

import customtkinter as ctk

# =============================================================================
# Color Palette - Glassmorphism Light Theme
# =============================================================================

class Colors:
    """
    Apple-inspired glassmorphism color palette.
    Light, airy, with frosted glass effects and subtle gradients.
    """

    # Base Background Colors
    BG_PRIMARY = "#FFFFFF"           # Pure white - CC Switch style
    BG_SECONDARY = "#F5F5F7"         # macOS systemGray6 for cards
    BG_TERTIARY = "#FAFAFA"          # Slightly off-white

    # Glass Effect Colors (with transparency simulation)
    GLASS_BG = "#FFFFFF"             # Semi-transparent white
    GLASS_BG_DARK = "rgba(255,255,255,0.72)"
    GLASS_BG_LIGHT = "rgba(255,255,255,0.40)"

    # Section Background Colors - CC Switch style
    SECTION_BG = "#F8F9FA"           # Light gray section background
    CARD_BG = "#FFFFFF"              # Card background
    INPUT_BG = "#F5F5F7"             # Input field background

    # Sidebar - Frosted effect
    SIDEBAR_BG = "#F5F5F7"
    SIDEBAR_ACTIVE = "#FFFFFF"
    SIDEBAR_HOVER = "#E8E8ED"

    # Brand Colors - Apple Style Blue
    BRAND = "#007AFF"                # iOS systemBlue
    BRAND_HOVER = "#0051D5"
    BRAND_LIGHT = "#E8F4FF"          # Light blue tint
    BRAND_GLASS = "rgba(0,122,255,0.15)"

    # Accent Colors - iOS System Colors
    PURPLE = "#AF52DE"               # iOS systemPurple
    PURPLE_LIGHT = "#F5E8FA"
    PINK = "#FF2D55"                 # iOS systemPink
    PINK_LIGHT = "#FFE8EC"
    ORANGE = "#FF9500"               # iOS systemOrange
    ORANGE_LIGHT = "#FFF4E8"
    TEAL = "#5AC8FA"                 # iOS systemTeal
    TEAL_LIGHT = "#E8F7FE"
    GREEN = "#34C759"                # iOS systemGreen
    GREEN_LIGHT = "#E8F9EF"
    INDIGO = "#5856D6"               # iOS systemIndigo
    INDIGO_LIGHT = "#ECECFC"

    # Text Colors
    TEXT_PRIMARY = "#1D1D1F"         # iOS label
    TEXT_SECONDARY = "#6E6E73"       # iOS secondaryLabel
    TEXT_TERTIARY = "#8E8E93"        # iOS tertiaryLabel
    TEXT_QUATERNARY = "#C7C7CC"      # iOS quaternaryLabel
    TEXT_WHITE = "#FFFFFF"

    # Glass Border & Shadow
    BORDER = "rgba(0,0,0,0.08)"      # Subtle border
    BORDER_LIGHT = "rgba(0,0,0,0.05)"
    BORDER_STRONG = "rgba(0,0,0,0.12)"

    # Divider
    DIVIDER = "#E5E5EA"              # iOS separator
    DIVIDER_LIGHT = "#F2F2F7"

    # Shadow Colors (for depth)
    SHADOW_LIGHT = "#0000000D"       # 5% opacity
    SHADOW_MEDIUM = "#0000001A"      # 10% opacity
    SHADOW_HEAVY = "#00000026"       # 15% opacity

    # Semantic Colors
    SUCCESS = "#34C759"
    SUCCESS_LIGHT = "#E8F9EF"
    GREEN = SUCCESS
    GREEN_LIGHT = SUCCESS_LIGHT
    
    WARNING = "#FF9500"
    WARNING_LIGHT = "#FFF4E8"
    ORANGE = WARNING
    ORANGE_LIGHT = WARNING_LIGHT
    
    ERROR = "#FF3B30"
    ERROR_LIGHT = "#FFEBEA"
    RED = ERROR
    RED_LIGHT = ERROR_LIGHT
    
    INFO = "#007AFF"
    INFO_LIGHT = "#E8F4FF"
    BLUE = INFO
    BLUE_LIGHT = INFO_LIGHT
    
    # Gradient Overlay Colors
    GRADIENT_TOP = "#FFFFFF"
    GRADIENT_BOTTOM = "#F5F5F7"

    # Icon Badge Colors - CC Switch style rounded icon backgrounds
    ICON_BLUE = "#007AFF"
    ICON_BLUE_BG = "#E8F4FF"
    ICON_PURPLE = "#AF52DE"
    ICON_PURPLE_BG = "#F5E8FA"
    ICON_PINK = "#FF2D55"
    ICON_PINK_BG = "#FFE8EC"
    ICON_ORANGE = "#FF9500"
    ICON_ORANGE_BG = "#FFF4E8"
    ICON_GREEN = "#34C759"
    ICON_GREEN_BG = "#E8F9EF"
    ICON_TEAL = "#5AC8FA"
    ICON_TEAL_BG = "#E8F7FE"
    ICON_INDIGO = "#5856D6"
    ICON_INDIGO_BG = "#ECECFC"
    ICON_GRAY = "#8E8E93"
    ICON_GRAY_BG = "#F2F2F7"

    # Segmented Control Colors
    SEGMENT_BG = "#F2F2F7"           # Unselected segment background
    SEGMENT_SELECTED = "#007AFF"     # Selected segment background
    SEGMENT_TEXT = "#6E6E73"         # Unselected text
    SEGMENT_TEXT_SELECTED = "#FFFFFF" # Selected text

# =============================================================================
# Typography - SF Pro Style System
# =============================================================================

class Fonts:
    """
    Apple San Francisco typography system.
    Clean, modern, optimized for glassmorphism backgrounds.
    """

    _fonts_cache = {}
    _system_family = None

    @classmethod
    def _get_system_family(cls):
        """Get the best available system font family."""
        if cls._system_family is None:
            import platform
            system = platform.system()
            if system == "Darwin":  # macOS
                cls._system_family = None  # Use system default (SF Pro)
            elif system == "Windows":
                cls._system_family = "Segoe UI"
            else:  # Linux
                cls._system_family = "Inter"
        return cls._system_family

    @classmethod
    def get_font(cls, size=14, weight="normal", family=None):
        """Get a CTkFont with specified parameters (cached)."""
        key = (size, weight, family)
        if key not in cls._fonts_cache:
            font_family = family or cls._get_system_family()
            kwargs = {"size": size, "weight": weight}
            if font_family:
                kwargs["family"] = font_family
            cls._fonts_cache[key] = ctk.CTkFont(**kwargs)
        return cls._fonts_cache[key]

    # Display Typography
    @classmethod
    def display_large(cls):
        """40pt - Hero headlines."""
        return cls.get_font(size=40, weight="bold")

    @classmethod
    def large_title(cls):
        """Alias for compatibility."""
        return cls.display_large()

    @classmethod
    def display(cls):
        """32pt - Large display."""
        return cls.get_font(size=32, weight="bold")

    # Headings
    @classmethod
    def heading_large(cls):
        """28pt - Main headings."""
        return cls.get_font(size=28, weight="bold")

    @classmethod
    def heading(cls):
        """24pt - Section headings."""
        return cls.get_font(size=24, weight="bold")

    @classmethod
    def headline(cls):
        """Alias for compatibility."""
        return cls.get_font(size=17, weight="bold")

    @classmethod
    def heading_small(cls):
        """20pt - Sub-section headings."""
        return cls.get_font(size=20, weight="bold")

    # Titles
    @classmethod
    def title_1(cls):
        """18pt - Card titles."""
        return cls.get_font(size=18, weight="bold")

    @classmethod
    def title_2(cls):
        """16pt - Subtitles."""
        return cls.get_font(size=16, weight="bold")

    @classmethod
    def title_3(cls):
        """15pt - Small titles."""
        return cls.get_font(size=15, weight="bold")

    @classmethod
    def title_small(cls):
        """Alias for compatibility."""
        return cls.title_3()

    # Body
    @classmethod
    def body_large(cls):
        """17pt - Emphasized body."""
        return cls.get_font(size=17, weight="normal")

    @classmethod
    def body(cls):
        """15pt - Standard body text."""
        return cls.get_font(size=15, weight="normal")

    @classmethod
    def body_small(cls):
        """13pt - Secondary body."""
        return cls.get_font(size=13, weight="normal")

    @classmethod
    def body_xsmall(cls):
        """12pt - Fine print."""
        return cls.get_font(size=12, weight="normal")

    # Captions
    @classmethod
    def caption(cls):
        """11pt - Annotations."""
        return cls.get_font(size=11, weight="normal")

    @classmethod
    def caption_medium(cls):
        """11pt medium - Emphasized captions."""
        return cls.get_font(size=11, weight="bold")

    @classmethod
    def caption_bold(cls):
        """12pt bold - Card captions."""
        return cls.get_font(size=12, weight="bold")

    @classmethod
    def overline(cls):
        """10pt uppercase - Overline text."""
        return cls.get_font(size=10, weight="bold")

    # Stats Numbers
    @classmethod
    def stat_number(cls):
        """32pt bold - Large statistics numbers."""
        return cls.get_font(size=32, weight="bold")

    @classmethod
    def stat_label(cls):
        """13pt - Statistics labels."""
        return cls.get_font(size=13, weight="normal")

    # Interactive
    @classmethod
    def button_large(cls):
        """16pt semibold - Primary buttons."""
        return cls.get_font(size=16, weight="bold")

    @classmethod
    def button(cls):
        """15pt semibold - Standard buttons."""
        return cls.get_font(size=15, weight="bold")

    @classmethod
    def button_small(cls):
        """13pt medium - Small buttons."""
        return cls.get_font(size=13, weight="bold")

# =============================================================================
# Dimensions & Spacing
# =============================================================================

class Dimensions:
    """
    Spacious layout with glassmorphism-friendly spacing.
    """

    # Window
    WINDOW_WIDTH = 1200
    WINDOW_HEIGHT = 850
    WINDOW_MIN_WIDTH = 1000
    WINDOW_MIN_HEIGHT = 750

    # Sidebar
    SIDEBAR_WIDTH = 260
    SIDEBAR_COLLAPSED = 80

    # Corner Radius - iOS Style
    CORNER_RADIUS_XLARGE = 24    # Large modals
    CORNER_RADIUS_LARGE = 20     # Main cards (glass effect)
    CORNER_RADIUS_MEDIUM = 16    # Standard cards
    CORNER_RADIUS_SMALL = 12     # Buttons, inputs
    CORNER_RADIUS_XSMALL = 8     # Tags
    CORNER_RADIUS_PILL = 1000    # Pill buttons

    # Padding - Generous spacing
    PADDING_XXLARGE = 64
    PADDING_XLARGE = 48
    PADDING_LARGE = 32
    PADDING_MEDIUM = 24
    PADDING_SMALL = 16
    PADDING_XSMALL = 12
    PADDING_XXSMALL = 8

    # Component Heights
    BUTTON_HEIGHT_LARGE = 52
    BUTTON_HEIGHT = 44
    BUTTON_HEIGHT_SMALL = 36
    INPUT_HEIGHT = 48
    INPUT_HEIGHT_SMALL = 40
    HEADER_HEIGHT = 72
    SIDEBAR_ITEM_HEIGHT = 44
    CARD_HEIGHT = 140
    PROGRESS_HEIGHT = 6

    # Icon sizes
    ICON_XLARGE = 48
    ICON_LARGE = 32
    ICON_MEDIUM = 24
    ICON_SMALL = 20
    ICON_XSMALL = 16

# =============================================================================
# Component Styles - CC Switch Modern Style
# =============================================================================

class Styles:
    """
    CC Switch inspired modern component styles.
    Clean white backgrounds with rounded cards and colorful icons.
    """

    # Main Card - CC Switch style (white background, subtle border)
    CARD = {
        "fg_color": Colors.CARD_BG,
        "corner_radius": Dimensions.CORNER_RADIUS_MEDIUM,  # 16px rounded
        "border_width": 1,
        "border_color": "#E8E8ED",  # Subtle border
    }

    # Glass Card - Keep for compatibility
    GLASS_CARD = CARD

    # Bordered Card - More prominent border
    BORDERED_CARD = {
        "fg_color": Colors.CARD_BG,
        "corner_radius": Dimensions.CORNER_RADIUS_MEDIUM,
        "border_width": 1,
        "border_color": "#E5E5EA",
    }

    CARD_BORDERED = BORDERED_CARD

    # Section Card - Light gray background for sections
    SECTION_CARD = {
        "fg_color": Colors.SECTION_BG,
        "corner_radius": Dimensions.CORNER_RADIUS_MEDIUM,
        "border_width": 0,
    }

    # Frosted Card - Keep for compatibility
    FROSTED_CARD = {
        "fg_color": Colors.BG_SECONDARY,
        "corner_radius": Dimensions.CORNER_RADIUS_MEDIUM,
        "border_width": 0,
    }

    # Dark Card - Glass version of dark
    CARD_DARK = {
        "fg_color": Colors.TEXT_PRIMARY,
        "corner_radius": Dimensions.CORNER_RADIUS_LARGE,
        "border_width": 0,
    }

    # Drop Zone - Glass effect with dashed border
    DROP_ZONE = {
        "fg_color": "#FAFAFA",
        "border_color": "#D1D1D6",
        "border_width": 2,
        "corner_radius": Dimensions.CORNER_RADIUS_MEDIUM,
    }

    DROP_ZONE_ACTIVE = {
        "fg_color": Colors.BRAND_LIGHT,
        "border_color": Colors.BRAND,
        "border_width": 2,
        "corner_radius": Dimensions.CORNER_RADIUS_MEDIUM,
    }

    DROP_ZONE_SUCCESS = {
        "fg_color": Colors.SUCCESS_LIGHT,
        "border_color": Colors.SUCCESS,
        "border_width": 2,
        "corner_radius": Dimensions.CORNER_RADIUS_MEDIUM,
    }

    # Input Field - Glass style
    INPUT = {
        "fg_color": "#F5F5F7",
        "text_color": Colors.TEXT_PRIMARY,
        "border_color": "#E5E5EA",
        "border_width": 1,
        "corner_radius": Dimensions.CORNER_RADIUS_SMALL,
        "height": Dimensions.INPUT_HEIGHT,
    }

    INPUT_FOCUSED = {
        "fg_color": Colors.BG_SECONDARY,
        "border_color": Colors.BRAND,
        "border_width": 2,
    }

    # Progress Bar - iOS style
    PROGRESS_BAR = {
        "progress_color": Colors.BRAND,
        "fg_color": "#E5E5EA",
        "height": Dimensions.PROGRESS_HEIGHT,
        "corner_radius": Dimensions.PROGRESS_HEIGHT // 2,
    }

    PROGRESS_BAR_SUCCESS = {
        "progress_color": Colors.SUCCESS,
        "fg_color": "#E5E5EA",
        "height": Dimensions.PROGRESS_HEIGHT,
        "corner_radius": Dimensions.PROGRESS_HEIGHT // 2,
    }

    # Slider - Clean minimal
    SLIDER = {
        "progress_color": Colors.BRAND,
        "fg_color": "#E5E5EA",
        "button_color": Colors.BRAND,
        "button_hover_color": Colors.BRAND_HOVER,
        "height": 6,
    }

    # Primary Button - iOS Style
    @classmethod
    def button_primary(cls, font=None):
        """Primary button with iOS blue."""
        return {
            "fg_color": Colors.BRAND,
            "hover_color": Colors.BRAND_HOVER,
            "text_color": Colors.TEXT_WHITE,
            "corner_radius": Dimensions.CORNER_RADIUS_PILL,
            "height": Dimensions.BUTTON_HEIGHT,
            "font": font or Fonts.button(),
            "border_width": 0,
        }

    @classmethod
    def button_secondary(cls, font=None):
        """Secondary button with glass effect."""
        return {
            "fg_color": Colors.BRAND_LIGHT,
            "hover_color": "#D1E8FF",
            "text_color": Colors.BRAND,
            "corner_radius": Dimensions.CORNER_RADIUS_PILL,
            "height": Dimensions.BUTTON_HEIGHT,
            "font": font or Fonts.button(),
            "border_width": 0,
        }

    @classmethod
    def button_ghost(cls, font=None):
        """Ghost button for subtle actions."""
        return {
            "fg_color": "transparent",
            "hover_color": "#F2F2F7",
            "text_color": Colors.TEXT_SECONDARY,
            "corner_radius": Dimensions.CORNER_RADIUS_SMALL,
            "height": Dimensions.BUTTON_HEIGHT_SMALL,
            "font": font or Fonts.body_small(),
        }

    @classmethod
    def button_dark(cls, font=None):
        """Dark button alias for compatibility."""
        return cls.button_primary(font=font)

    @classmethod
    def button_filled(cls, color, font=None):
        """Filled button with custom color."""
        return {
            "fg_color": color,
            "hover_color": color,
            "text_color": Colors.TEXT_WHITE,
            "corner_radius": Dimensions.CORNER_RADIUS_PILL,
            "height": Dimensions.BUTTON_HEIGHT,
            "font": font or Fonts.button(),
        }

    # Segmented Control - CC Switch style
    @classmethod
    def segmented_control(cls):
        """Segmented control container."""
        return {
            "fg_color": Colors.SEGMENT_BG,
            "corner_radius": Dimensions.CORNER_RADIUS_SMALL,
            "border_width": 0,
        }

    @classmethod
    def segment_item(cls, selected=False, font=None):
        """Segment item button."""
        if selected:
            return {
                "fg_color": Colors.SEGMENT_SELECTED,
                "hover_color": Colors.SEGMENT_SELECTED,
                "text_color": Colors.SEGMENT_TEXT_SELECTED,
                "corner_radius": Dimensions.CORNER_RADIUS_SMALL,
                "height": 36,
                "font": font or Fonts.body_small(),
                "border_width": 0,
            }
        else:
            return {
                "fg_color": "transparent",
                "hover_color": "#E8E8ED",
                "text_color": Colors.SEGMENT_TEXT,
                "corner_radius": Dimensions.CORNER_RADIUS_SMALL,
                "height": 36,
                "font": font or Fonts.body_small(),
                "border_width": 0,
            }

# =============================================================================
# Animation Constants
# =============================================================================

class Animations:
    """Smooth animation timing for glass effects."""

    DURATION_INSTANT = 50
    DURATION_FAST = 150
    DURATION_NORMAL = 250
    DURATION_SLOW = 400
    DURATION_VERY_SLOW = 600

# =============================================================================
# Theme Application
# =============================================================================

def apply_glass_theme():
    """Apply the CC Switch modern light theme."""
    ctk.set_appearance_mode("Light")
    ctk.set_default_color_theme("blue")
