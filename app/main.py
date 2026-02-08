"""
ShieldDocs - Apple Glassmorphism Edition
Transparent glass aesthetic with frosted effects
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def main():
    """Main entry point for the glassmorphism theme application."""
    import customtkinter as ctk
    from gui.main_window import MainWindow
    from config import APP_NAME, APP_VERSION

    print(f"🛡️  {APP_NAME} v{APP_VERSION} (Glass Edition)")
    print("🔒 Privacy-first Local AI Document Anonymization Tool")
    print("🎨 Apple Glassmorphism Style\n")

    # Create and run the application
    app = MainWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
