@echo off
chcp 65001 >nul
title 赫尔墨斯语音助手

echo 🚀 启动赫尔墨斯语音助手...
python voice_assistant.py

if errorlevel 1 (
    echo.
    echo ❌ 启动失败，请确保已运行 install.bat 安装依赖
    pause
)
