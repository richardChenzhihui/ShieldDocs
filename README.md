# ShieldDocs 🛡️

**Privacy-First AI Document Anonymization for Legal Professionals**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Powered by Llama.cpp](https://img.shields.io/badge/Inference-llama.cpp-orange)](https://github.com/abetlen/llama-cpp-python)

ShieldDocs is a desktop application that uses **local Large Language Models (LLMs)** to automatically detect and redact sensitive information from legal documents (`.docx`). 

Built for law firms and legal departments where **data privacy is non-negotiable**. Your documents never leave your device.

---

## 🚀 Features

- **🔒 100% Local Processing**: No cloud APIs, no data upload. All inference happens on your machine.
- **🧠 State-of-the-Art NER**: Powered by quantized LLMs (Qwen, Gemma, etc.) for superior Named Entity Recognition.
- **📄 Native Word Support**: Preserves document formatting while redacting sensitive entities.
- **🎨 Glassmorphism UI**: A modern, beautiful interface built with CustomTkinter.
- **⚡ Hardware Accelerated**: Optimized for Apple Silicon (Metal) and NVIDIA GPUs (CUDA).

## 🛠️ Tech Stack

- **GUI**: Python + CustomTkinter (macOS-inspired design)
- **AI Engine**: `llama-cpp-python` (GGUF format support)
- **Document Processing**: `python-docx`
- **Architecture**: Modular, event-driven, multi-threaded for responsive UI.

## 🏁 Quick Start

### Prerequisites

- Python 3.10 or higher
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ShieldDocs.git
   cd ShieldDocs
   ```

2. **Create a virtual environment (Recommended)**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   
   *Standard installation:*
   ```bash
   pip install -r requirements.txt
   ```

   *For Apple Silicon (M1/M2/M3) acceleration:*
   ```bash
   CMAKE_ARGS="-DLLAMA_METAL=on" pip install llama-cpp-python --force-reinstall --upgrade --no-cache-dir
   pip install -r requirements.txt
   ```

   *For NVIDIA GPU acceleration:*
   ```bash
   CMAKE_ARGS="-DLLAMA_CUBLAS=on" pip install llama-cpp-python --force-reinstall --upgrade --no-cache-dir
   pip install -r requirements.txt
   ```

### Usage

1. **Launch the application**
   ```bash
   python app/main.py
   ```

2. **First Run Setup**
   - The app will prompt you to download a local model (e.g., Qwen-1.5B or Gemma-2B).
   - Models are stored in the `models/` directory.

3. **Anonymize**
   - Drag and drop `.docx` files into the window.
   - Select entities to redact (Names, Dates, Companies, etc.).
   - Click **Start Anonymization**.

## 📦 Project Structure

```
ShieldDocs/
├── app/
│   ├── main.py          # Entry point
│   ├── core.py          # LLM Inference Engine
│   ├── config.py        # Configuration & Settings
│   ├── gui/             # UI Components (CustomTkinter)
│   └── utils/           # Helper utilities
├── models/              # Local GGUF models (auto-created)
├── requirements.txt     # Dependencies
└── README.md            # You are here
```

## 🤝 Contributing

We welcome contributions! Please follow these steps:

1. Fork the repository.
2. Create a feature branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.

---

<div align="center">
  <sub>Built with ❤️ by the ShieldDocs Team.</sub>
</div>
