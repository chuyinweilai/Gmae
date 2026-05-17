# 赫尔墨斯语音助手 (Hermes Voice Assistant)

类似小爱同学的语音交互功能，支持：
- 🎤 按住说话（热键触发）
- 🗣️ 唤醒词触发（"小赫"）
- 🔊 自动播放语音回复

## 安装步骤

### 1. 安装 Python 依赖（在 Windows PowerShell 中执行）

```powershell
cd D:\Mods\MySelf\NTE\voice-assistant
pip install openai-whisper pyaudio keyboard edge-tts pygame
```

### 2. 运行语音助手

```powershell
python voice_assistant.py
```

## 使用方式

### 模式1：热键触发
- 按住 **右 Ctrl** 键说话
- 松开键后自动识别并回复

### 模式2：唤醒词
- 说 **"小赫"** 唤醒
- 然后说出你的指令
- 自动回复

## 快捷键

| 按键 | 功能 |
|------|------|
| 右 Ctrl | 按住说话 |
| F12 | 切换模式 |
| Esc | 退出 |

## 配置

编辑 `config.json` 修改：
- 唤醒词
- 语音类型
- 音量等
