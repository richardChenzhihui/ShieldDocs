"""
ShieldDocs Configuration
General Document Anonymizer - Privacy-First Local AI Processing
"""

import os
import sys
import json
from pathlib import Path
from typing import Dict, Any, Optional

# =============================================================================
# Application Info
# =============================================================================

APP_NAME = "ShieldDocs"
APP_TAGLINE = "Local AI Document Anonymization"
APP_VERSION = "1.0.0"

# =============================================================================
# Cross-platform Path Resolution
# =============================================================================

def get_app_dir() -> Path:
    """Get application directory (supports development and PyInstaller)"""
    if getattr(sys, 'frozen', False):
        # Frozen environment (PyInstaller)
        return Path(sys.executable).parent
    else:
        # Development environment
        return Path(os.path.dirname(os.path.abspath(__file__)))

def get_models_dir() -> Path:
    """Get models directory (portable mode preferred)"""
    app_dir = get_app_dir()
    
    # Strategy 1: Check sibling directory (ShieldDocs-Package/models & dev)
    # Dev: legal_anonymizer_app/../models -> project_root/models
    # Frozen: ShieldDocs/../models -> ShieldDocs-Package/models
    sibling_models = app_dir.parent / "models"
    if sibling_models.exists():
        return sibling_models
        
    # Strategy 2: Check inner directory (Single folder distro)
    # ShieldDocs/models
    inner_models = app_dir / "models"
    if inner_models.exists():
        return inner_models
        
    # Default: Create in sibling (Maintain portability)
    if getattr(sys, 'frozen', False):
        # Default to sibling in frozen
        return sibling_models
    else:
        # Default to sibling in dev
        return sibling_models

def get_settings_dir() -> Path:
    """Get settings directory"""
    app_dir = get_app_dir()
    # After packaging, settings file in config folder
    if getattr(sys, 'frozen', False):
        settings_dir = app_dir / "config"
    else:
        # Use app directory in dev
        settings_dir = app_dir
    settings_dir.mkdir(parents=True, exist_ok=True)
    return settings_dir

# =============================================================================
# File Paths (must be defined before model configuration)
# =============================================================================

APP_DIR = get_app_dir()
MODELS_DIR = get_models_dir()
SETTINGS_DIR = get_settings_dir()
LOG_FILE = SETTINGS_DIR / "ner_trace.jsonl"
SETTINGS_FILE = SETTINGS_DIR / "settings.json"

# =============================================================================
# Model Configuration
# =============================================================================

# Available models configuration
AVAILABLE_MODELS = {
    #  "gemma-3-1b-it-Q8_0.gguf": {
    #     "id": "gemma-3-1b-it-Q8_0.gguf",
    #     "name": "Gemma3-1B-IT",
    #     "description": "Gemma3-1B-IT端侧轻量模型，适合本地推理及低配设备，响应迅速",
    #     "size": "约 1.1 GB",
    #     "filename": "gemma-3-1b-it-Q8_0.gguf",
    #     "type": "lightweight",  # lightweight | standard
    #     "urls": [
    #         {
    #             "url": "https://huggingface.co/unsloth/gemma-3-1b-it-GGUF/resolve/main/gemma-3-1b-it-Q8_0.gguf?download=true",
    #             "source": "HuggingFace",
    #             "priority": 1
    #         },
    #     ]
    # },
    # "youtullm-2b": {
    #     "id": "youtullm-2b",
    #     "name": "Youtu-LLM-2B",
    #     "description": "腾讯优图2B端侧轻量模型，适合本地推理及低配设备，响应迅速",
    #     "size": "约 2.0 GB",
    #     "filename": "Youtu-LLM-2B-Q8_0.gguf",
    #     "type": "lightweight",  # lightweight | standard
    #     "urls": [
    #         {
    #             "url": "https://huggingface.co/tencent/Youtu-LLM-2B-GGUF/resolve/main/Youtu-LLM-2B-Q8_0.gguf?download=true",
    #             "source": "HuggingFace",
    #             "priority": 1
    #         },
    #         {
    #             "url": "https://modelscope.cn/models/Tencent-YouTu-Research/Youtu-LLM-2B-GGUF/resolve/master/Youtu-LLM-2B-Q8_0.gguf",
    #             "source": "ModelScope",
    #             "priority": 2
    #         }
    #     ]
    # },
    "qwen3-1.7b": {
        "id": "qwen3-1.7b",
        "name": "Qwen3-1.7B",
        "description": "Qwen 1.7B lightweight model, suitable for local inference on lower-end devices, fast response.",
        "size": "Approx 1.7 GB",
        "filename": "Qwen3-1.7B-Q8_0.gguf",
        "type": "lightweight",
        "urls": [
            {
                "url": "https://huggingface.co/unsloth/Qwen3-1.7B-GGUF/resolve/main/Qwen3-1.7B-Q8_0.gguf?download=true",
                "source": "HuggingFace",
                "priority": 1
            },
            {
                "url": "https://modelscope.cn/models/unsloth/Qwen3-1.7B-GGUF/resolve/master/Qwen3-1.7B-Q8_0.gguf",
                "source": "ModelScope",
                "priority": 2
            }
        ]
    },
    "qwen3-4b": {
        "id": "qwen3-4b",
        "name": "Qwen3-4B-Instruct",
        "description": "Qwen 4B model, higher precision, suitable for complex documents.",
        "size": "Approx 2.5 GB",
        "filename": "Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
        "type": "standard",
        "urls": [
            {
                "url": "https://huggingface.co/unsloth/Qwen3-4B-Instruct-2507-GGUF/resolve/main/Qwen3-4B-Instruct-2507-Q4_K_M.gguf?download=true",
                "source": "HuggingFace",
                "priority": 1
            },
            {
                "url": "https://modelscope.cn/models/unsloth/Qwen3-4B-Instruct-2507-GGUF/resolve/master/Qwen3-4B-Instruct-2507-Q4_K_M.gguf",
                "source": "ModelScope",
                "priority": 2
            }
        ]
    },
    "qwen3-8b": {
        "id": "qwen3-8b",
        "name": "Qwen3-8B",
        "description": "Qwen 8B model, best precision for large scale document processing.",
        "size": "Approx 4.8 GB",
        "filename": "Qwen3-8B-Q4_K_M.gguf",
        "type": "standard",
        "urls": [
            {
                "url": "https://huggingface.co/unsloth/Qwen3-8B-GGUF/resolve/main/Qwen3-8B-Q4_K_M.gguf?download=true",
                "source": "HuggingFace",
                "priority": 1
            }
        ]
    },
    "custom": {
        "id": "custom",
        "name": "Custom Model",
        "description": "Manually selected GGUF model file.",
        "size": "Unknown",
        "filename": "",
        "type": "custom",
        "urls": []
    }
}

# Verify model config is not empty (Fail Fast)
if not AVAILABLE_MODELS:
    raise RuntimeError("AVAILABLE_MODELS configuration is empty. No models defined.")

# Default model ID - Auto get first available
DEFAULT_MODEL_ID = list(AVAILABLE_MODELS.keys())[0]

# Verify default model ID exists (Fail Fast)
if DEFAULT_MODEL_ID not in AVAILABLE_MODELS:
    raise KeyError(f"DEFAULT_MODEL_ID '{DEFAULT_MODEL_ID}' not found in AVAILABLE_MODELS. Available models: {list(AVAILABLE_MODELS.keys())}")

# Legacy MODEL_CONFIG for backward compatibility (points to default model)
MODEL_CONFIG = AVAILABLE_MODELS[DEFAULT_MODEL_ID]

# Legacy defaults for backward compatibility
# Use dynamic path to ensure correctness after packaging
DEFAULT_MODEL_PATH = str(MODELS_DIR / AVAILABLE_MODELS[DEFAULT_MODEL_ID]["filename"])
FALLBACK_MODEL_URL = "https://huggingface.co/unsloth/gemma-3-1b-it-GGUF/resolve/main/gemma-3-1b-it-Q8_0.gguf?download=true"
FALLBACK_MODEL_FILENAME = AVAILABLE_MODELS[DEFAULT_MODEL_ID]["filename"]

# =============================================================================
# Default Processing Settings
# =============================================================================

DEFAULT_ENTITIES = "Company Name, Person Name, Organization Name, Contact Info, Address"
DEFAULT_MASK_TEMPLATE = "[{label}]"
DEFAULT_ITERATIONS = 2

# =============================================================================
# Settings Manager
# =============================================================================

class SettingsManager:
    """
    Persistent settings manager with JSON storage.
    Handles first-run detection and user preferences.
    """

    _instance = None
    _settings: Dict[str, Any] = {}

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._load()
        return cls._instance

    def _load(self):
        """Load settings from file."""
        if SETTINGS_FILE.exists():
            try:
                with open(SETTINGS_FILE, 'r', encoding='utf-8') as f:
                    self._settings = json.load(f)
            except Exception as e:
                print(f"[WARN] Failed to load settings: {e}")
                self._settings = self._default_settings()
        else:
            self._settings = self._default_settings()

    def _save(self):
        """Save settings to file."""
        try:
            with open(SETTINGS_FILE, 'w', encoding='utf-8') as f:
                json.dump(self._settings, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"[WARN] Failed to save settings: {e}")

    def _default_settings(self) -> Dict[str, Any]:
        """Get default settings."""
        return {
            "first_run": True,
            "model_path": str(DEFAULT_MODEL_PATH),
            "model_downloaded": False,
            "current_model_id": DEFAULT_MODEL_ID,
            "downloaded_models": [],
            "window_size": {"width": 1000, "height": 800},
            "default_entities": DEFAULT_ENTITIES,
            "default_mask_template": DEFAULT_MASK_TEMPLATE,
            "default_iterations": DEFAULT_ITERATIONS,
            "last_directory": str(Path.home()),
            # AI Model Settings
            "llm_system_prompt": "",
            "llm_temperature": 0.2,
            "llm_max_tokens": 1024,
            # Application Settings
            "auto_save_history": True,
            "history_retention_days": 30,
            # Processing History
            "processing_history": [],
        }

    def get(self, key: str, default=None) -> Any:
        """Get a setting value."""
        return self._settings.get(key, default)

    def set(self, key: str, value: Any):
        """Set a setting value and save."""
        self._settings[key] = value
        self._save()

    def is_first_run(self) -> bool:
        """Check if this is the first run."""
        return self._settings.get("first_run", True)

    def mark_first_run_complete(self):
        """Mark first run as complete."""
        self._settings["first_run"] = False
        self._save()

    def reset_first_run(self):
        """Reset first run flag for testing."""
        self._settings["first_run"] = True
        self._save()

    def get_model_path(self) -> Path:
        """Get the configured model path."""
        path = self._settings.get("model_path", DEFAULT_MODEL_PATH)
        return Path(path)

    def set_model_path(self, path: Path):
        """Set the model path."""
        self._settings["model_path"] = str(path)
        self._save()

    def is_model_downloaded(self) -> bool:
        """Check if model has been downloaded."""
        return self._settings.get("model_downloaded", False)

    def set_model_downloaded(self, downloaded: bool = True):
        """Set model downloaded status."""
        self._settings["model_downloaded"] = downloaded
        self._save()

    def get_window_size(self) -> Dict[str, int]:
        """Get preferred window size."""
        return self._settings.get("window_size", {"width": 1000, "height": 800})

    def set_window_size(self, width: int, height: int):
        """Set preferred window size."""
        self._settings["window_size"] = {"width": width, "height": height}
        self._save()

    # Model management methods
    def get_current_model_id(self) -> str:
        """Get the currently selected model ID."""
        return self._settings.get("current_model_id", DEFAULT_MODEL_ID)

    def set_current_model_id(self, model_id: str):
        """Set the current model ID."""
        if model_id in AVAILABLE_MODELS:
            self._settings["current_model_id"] = model_id
            
            # For standard models, update the path. For custom, we rely on set_model_path being called explicitly.
            if model_id != "custom":
                model_config = AVAILABLE_MODELS[model_id]
                model_path = get_model_dir() / model_config["filename"]
                self._settings["model_path"] = str(model_path)
            
            self._save()

    def get_current_model(self) -> Dict[str, Any]:
        """Get the current model configuration."""
        model_id = self.get_current_model_id()
        return AVAILABLE_MODELS.get(model_id, AVAILABLE_MODELS[DEFAULT_MODEL_ID])

    def get_model_status(self, model_id: str) -> Dict[str, Any]:
        """Get the status of a model (downloaded, path, etc.)."""
        if model_id not in AVAILABLE_MODELS:
            return {"exists": False, "downloaded": False, "path": None}

        # Special handling for custom model
        if model_id == "custom":
            model_path = self.get_model_path()
            exists = model_path.exists() and model_path.is_file()
            return {
                "exists": exists,
                "downloaded": exists, # Treat existing custom file as "downloaded"
                "path": model_path if exists else None,
                "size": f"{model_path.stat().st_size / (1024*1024):.1f} MB" if exists else "Unknown"
            }

        model_config = AVAILABLE_MODELS[model_id]
        model_dir = get_model_dir()
        model_path = model_dir / model_config["filename"]

        # Check if the expected file exists
        exists = model_path.exists()

        # Also check if any .gguf file in the directory matches this model's filename pattern
        # This helps detect models even if the exact filename differs slightly
        if not exists and model_dir.exists():
            for file_path in model_dir.glob("*.gguf"):
                file_name_lower = file_path.name.lower()
                model_name_lower = model_config["filename"].lower()
                # Check if the core model name is in the filename
                if model_id.replace("-", "").lower() in file_name_lower.replace("-", "").lower():
                    model_path = file_path
                    exists = True
                    break

        downloaded = model_id in self._settings.get("downloaded_models", [])

        return {
            "exists": exists,
            "downloaded": downloaded or exists,
            "path": model_path if exists else None,
            "size": model_config["size"]
        }

    def is_model_downloaded(self, model_id: str = None) -> bool:
        """Check if a model has been downloaded."""
        if model_id is None:
            model_id = self.get_current_model_id()
        status = self.get_model_status(model_id)
        return status["downloaded"]

    def set_model_downloaded(self, model_id: str = None, downloaded: bool = True):
        """Mark a model as downloaded."""
        if model_id is None:
            model_id = self.get_current_model_id()

        downloaded_models = self._settings.get("downloaded_models", [])
        if downloaded and model_id not in downloaded_models:
            downloaded_models.append(model_id)
        elif not downloaded and model_id in downloaded_models:
            downloaded_models.remove(model_id)

        self._settings["downloaded_models"] = downloaded_models

        # Also update legacy flag for backward compatibility
        if model_id == self.get_current_model_id():
            self._settings["model_downloaded"] = downloaded

        self._save()

    def get_downloaded_models(self) -> list:
        """Get list of downloaded model IDs."""
        downloaded = []
        for model_id in AVAILABLE_MODELS:
            if self.get_model_status(model_id)["downloaded"]:
                downloaded.append(model_id)
        return downloaded

    def switch_model(self, model_id: str) -> bool:
        """Switch to a different model. Returns True if successful."""
        if model_id not in AVAILABLE_MODELS:
            return False

        status = self.get_model_status(model_id)
        if not status["downloaded"]:
            return False

        self.set_current_model_id(model_id)
        return True

    def ensure_available_model(self) -> bool:
        """
        Ensure current_model_id points to a downloaded model if any exist.
        Returns True if a valid model is now selected.
        """
        current_id = self.get_current_model_id()
        if self.is_model_downloaded(current_id):
            return True

        downloaded = self.get_downloaded_models()
        if downloaded:
            # Switch to the first available model automatically
            self.set_current_model_id(downloaded[0])
            return True
        
        return False


# Global settings instance
settings = SettingsManager()


# =============================================================================
# Helper Functions
# =============================================================================

def get_model_dir() -> Path:
    """Get the models directory."""
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    return MODELS_DIR


def get_log_file() -> Path:
    """Get the log file path."""
    return LOG_FILE
