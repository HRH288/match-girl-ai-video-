# 基于《卖火柴的小女孩》的AI短视频自动生成系统

## 项目简介
基于《卖火柴的小女孩》的AI短视频自动生成系统，实现从文案到分镜、语音、画面，并最终合成完整的视频全自动流水线，输出 `final.mp4`。

## 技术栈
- **Opencode (AI编程助手, 底层通义千问)**
- **通义千问 Qwen Max (分镜生成)**
- **Sambert/CosyVoice (TTS)**
- **百炼 wanx 文生图**
- **moviepy (视频合成)**
- **Python**

**注：仅使用阿里云/DeepSeek模型，未使用OpenAI等其他厂商模型；除Opencode外未使用任何独立软件工具。**

## 项目结构
```
my python project/
├── src/
│   ├── tts_generator.py
│   ├── image_generator.py
│   └── video_composer.py
├── assets/
│   ├── audio/
│   ├── images/
│   └── music/
├── output/
├── data/
│   ├── storyboard_template.json
│   └── storyboard.json
├── requirements.txt
└── README.md
```

- `src/`: 存放三个核心脚本。
- `assets/`: 存放生成的音频、图像和背景音乐文件。
- `output/`: 存放最终生成的视频文件。
- `data/`: 存放分镜数据模板和实际分镜数据。

## 架构与流水线
```
storyboard_template.json
  ↓
tts_generator.py (→assets/audio)
  ↓
image_generator.py (→assets/images)
  ↓
video_composer.py (→output/final.mp4)
```

- **输入**: `storyboard_template.json` 包含分镜信息。
- **输出**: `output/final.mp4` 为最终生成的视频文件。

## 环境准备与运行
### 前置条件
1. 安装 Python 3.x。
2. 设置环境变量 `DASHSCOPE_API_KEY`。
3. 安装依赖库：
   ```bash
   pip install -r requirements.txt
   ```

### 运行步骤
按顺序运行以下命令：
1. 生成音频：
   ```bash
   python src\\tts_generator.py
   ```
2. 生成图片：
   ```bash
   python src\\image_generator.py
   ```
3. 合成视频：
   ```bash
   python src\\video_composer.py
   ```

### 输出位置
- 最终生成的视频文件位于 `output/final.mp4`。

## Opencode使用记录
详见导出的对话记录文件。
- 项目初始化
- 分镜JSON设计与补全
- 三个脚本编写
- moviepy 2.x API适配（如 `resize` → `resized` 等）
- 字幕定位与音画同步修复

## 已知限制与可改进项
- 各分镜中的小女孩形象不统一。
- 文案可扩展更长。
- BGM为可选本地文件（版权未入库）。
- 依赖联网API。

如有任何问题或需要进一步的帮助，请联系项目维护者。