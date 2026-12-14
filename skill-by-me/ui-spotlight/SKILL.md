---
name: ui-spotlight
description: 仅当用户指名时调用，不自行调用。利用大模型自身的视觉能力识别目标区域坐标，并调用内置脚本高亮标出并展示给用户。优先使用图片路径，支持剪贴板。
---

# UI Spotlight

识别用户截图中指定功能或按钮的位置，并在图上高亮标注。

## 核心原则（重要）

- **单步直达**：观察图片后直接估算坐标并单步执行脚本，**严禁编写任何辅助测试脚本去探测像素或二次验证**。
- **容许目测误差**：标注只需圈出大致区域即可，有适度误差完全可以接受。
- **输出到桌面**：统一通过 `--output` 将标注图保存到用户桌面（`~/Desktop/`），文件名采用带时间戳或简短描述的命名方式，避免覆盖历史标注（脚本支持 `~` 自动展开，兼容 Windows 与 macOS）。

## 工作流程

1. **识别坐标**：凭视觉直觉直接估算目标控件的归一化坐标 `[ymin, xmin, ymax, xmax]`（数值范围 0~1000）。
2. **运行标注脚本**（一步完成，必须传入 `--output` 桌面路径，例如 `~/Desktop/ui_spotlight_20261214_1628.png`）：
   - **优先方式（推荐）**：使用用户粘贴/上传时系统提供的图片路径：
     ```bash
     <Python 解释器路径> <skill_dir>/scripts/annotate.py --image "<图片路径>" --box <ymin> <xmin> <ymax> <xmax> --output "~/Desktop/ui_spotlight_<简短标识或时间戳>.png"
     ```
   - **备用方式（剪贴板模式）**：当且仅当无法获取图片本地路径时使用：
     ```bash
     <Python 解释器路径> <skill_dir>/scripts/annotate.py --clipboard --box <ymin> <xmin> <ymax> <xmax> --output "~/Desktop/ui_spotlight_<简短标识或时间戳>.png"
     ```
3. **反馈用户**：用一两句话简明说明该功能在界面的位置，并附上输出到桌面的图片路径/链接方便查看。
