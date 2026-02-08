# ShieldDocs 资源替换指引 (Asset Replacement Guide)

致晖医生，为了保持应用的精品感，您可以根据以下说明替换应用中的图标和视觉元素。

## 🎨 图标替换指引

应用目前默认使用系统 Emoji 作为图标（如 🛡️, ⚙️, 📄），这确保了极佳的跨平台兼容性。如果您希望替换为自定义图像，请遵循以下步骤：

### 1. 准备图像资源
- **格式**：推荐使用 `.png` (带透明度) 或 `.webp`。
- **尺寸**：
    - **Logo**: 128x128 px
    - **Sidebar Icons**: 48x48 px
    - **Status Icons**: 64x64 px
- **命名规范**：请使用英文小写和下划线（如 `logo_main.png`, `icon_settings.png`）。

### 2. 放置资源
将您的图像文件放入本目录 (`legal_anonymizer_app/assets/`)。

### 3. 代码修改
在 `legal_anonymizer_app/gui/components.py` 或 `main_window.py` 中，将对应的 `ctk.CTkLabel` 或 `ctk.CTkButton` 的 `text` 参数替换为 `image` 参数。

**示例代码：**
```python
# 修改前 (Emoji)
logo = ctk.CTkLabel(brand_frame, text="🛡️", font=ctk.CTkFont(size=32))

# 修改后 (自定义图像)
from PIL import Image
logo_image = ctk.CTkImage(
    light_image=Image.open("legal_anonymizer_app/assets/logo_main.png"),
    dark_image=Image.open("legal_anonymizer_app/assets/logo_main_dark.png"),
    size=(32, 32)
)
logo = ctk.CTkLabel(brand_frame, image=logo_image, text="")
```

## 🌈 视觉风格调整
如果您想进一步自定义颜色，请修改 `legal_anonymizer_app/gui/styles.py` 中的 `Colors` 类。

---
*注：ShieldDocs 遵循 Apple Design 规范，建议保持简洁、高对比度的设计风格。*
