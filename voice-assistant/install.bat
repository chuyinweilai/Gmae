@echo off
chcp 65001 >nul
title 赫尔墨斯语音助手 - 安装程序

echo ========================================
echo   🤖 赫尔墨斯语音助手 - 安装程序
echo ========================================
echo.

:: 检查 Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ 未检测到 Python，请先安装 Python 3.8+
    echo 下载地址: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo ✅ Python 已安装
echo.

:: 安装依赖
echo 📦 正在安装依赖...
echo 这可能需要几分钟，请耐心等待...
echo.

pip install openai-whisper pyaudio keyboard edge-tts pygame

if errorlevel 1 (
    echo.
    echo ❌ 安装失败，尝试使用镜像源...
    pip install -i https://pypi.tuna.tsinghua.edu.cn/simple openai-whisper pyaudio keyboard edge-tts pygame
)

echo.
echo ✅ 依赖安装完成
echo.

:: 询问是否立即运行
set /p run="是否立即运行语音助手? (Y/N): "
if /i "%run%"=="Y" (
    echo.
    echo 🚀 启动语音助手...
    python voice_assistant.py
) else (
    echo.
    echo 安装完成！运行以下命令启动:
    echo python voice_assistant.py
)

pause
