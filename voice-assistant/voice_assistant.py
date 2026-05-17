#!/usr/bin/env python3
"""
赫尔墨斯语音助手 (Hermes Voice Assistant)
类似小爱同学的语音交互功能
"""

import os
import sys
import json
import time
import queue
import threading
import tempfile
import wave
from pathlib import Path

# 尝试导入依赖，如果失败则提示安装
try:
    import pyaudio
    import keyboard
    import whisper
    import edge_tts
    import pygame
except ImportError as e:
    print(f"❌ 缺少依赖: {e}")
    print("\n请运行以下命令安装:")
    print("pip install openai-whisper pyaudio keyboard edge-tts pygame")
    sys.exit(1)

import asyncio

# ============== 配置 ==============
CONFIG = {
    "hotkey": "right ctrl",      # 按住说话的热键
    "wakeword": "小赫",           # 唤醒词
    "language": "zh",             # 语言
    "whisper_model": "base",      # whisper 模型 (tiny/base/small/medium/large)
    "tts_voice": "zh-CN-XiaoxiaoNeural",  # TTS 语音
    "tts_rate": "+0%",            # 语速
    "sample_rate": 16000,         # 采样率
    "channels": 1,                # 声道数
    "chunk_size": 1024,           # 音频块大小
    "silence_threshold": 500,     # 静音阈值
    "silence_duration": 1.5,      # 静音检测时长(秒)
}

# ============== 全局变量 ==============
audio_queue = queue.Queue()
is_recording = False
is_running = True
mode = "hotkey"  # "hotkey" 或 "wakeword"

class AudioRecorder:
    """音频录制器"""
    
    def __init__(self, config):
        self.config = config
        self.audio = pyaudio.PyAudio()
        self.frames = []
        self.is_recording = False
        
    def start(self):
        """开始录制"""
        self.frames = []
        self.is_recording = True
        
        self.stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=self.config["channels"],
            rate=self.config["sample_rate"],
            input=True,
            frames_per_buffer=self.config["chunk_size"]
        )
        
        # 在后台线程录制
        self.record_thread = threading.Thread(target=self._record)
        self.record_thread.start()
        
    def _record(self):
        """录制音频数据"""
        while self.is_recording:
            try:
                data = self.stream.read(self.config["chunk_size"])
                self.frames.append(data)
            except Exception as e:
                print(f"录制错误: {e}")
                break
                
    def stop(self):
        """停止录制并返回音频文件路径"""
        self.is_recording = False
        if hasattr(self, 'record_thread'):
            self.record_thread.join(timeout=2)
            
        if hasattr(self, 'stream'):
            self.stream.stop_stream()
            self.stream.close()
            
        if not self.frames:
            return None
            
        # 保存为临时 WAV 文件
        temp_file = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
        with wave.open(temp_file.name, 'wb') as wf:
            wf.setnchannels(self.config["channels"])
            wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
            wf.setframerate(self.config["sample_rate"])
            wf.writeframes(b''.join(self.frames))
            
        return temp_file.name
        
    def cleanup(self):
        """清理资源"""
        self.audio.terminate()


class SpeechRecognizer:
    """语音识别器 (使用 Whisper)"""
    
    def __init__(self, config):
        print(f"🔄 正在加载 Whisper 模型 ({config['whisper_model']})...")
        self.model = whisper.load_model(config["whisper_model"])
        self.language = config["language"]
        print("✅ Whisper 模型加载完成")
        
    def recognize(self, audio_file):
        """识别音频文件"""
        if not audio_file or not os.path.exists(audio_file):
            return ""
            
        try:
            result = self.model.transcribe(
                audio_file,
                language=self.language,
                fp16=False  # CPU 模式
            )
            
            # 删除临时文件
            os.unlink(audio_file)
            
            text = result["text"].strip()
            return text
        except Exception as e:
            print(f"识别错误: {e}")
            return ""


class TextToSpeech:
    """文本转语音 (使用 Edge TTS)"""
    
    def __init__(self, config):
        self.voice = config["tts_voice"]
        self.rate = config["tts_rate"]
        pygame.mixer.init()
        
    async def speak(self, text):
        """播放语音"""
        if not text:
            return
            
        temp_file = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
        temp_file.close()
        
        try:
            # 生成语音
            communicate = edge_tts.Communicate(
                text, 
                self.voice,
                rate=self.rate
            )
            await communicate.save(temp_file.name)
            
            # 播放
            pygame.mixer.music.load(temp_file.name)
            pygame.mixer.music.play()
            
            # 等待播放完成
            while pygame.mixer.music.get_busy():
                time.sleep(0.1)
                
        finally:
            # 清理
            try:
                os.unlink(temp_file.name)
            except:
                pass
                
    def sync_speak(self, text):
        """同步播放"""
        asyncio.run(self.speak(text))


class HermesVoiceAssistant:
    """赫尔墨斯语音助手主类"""
    
    def __init__(self, config):
        self.config = config
        self.recorder = AudioRecorder(config)
        self.recognizer = SpeechRecognizer(config)
        self.tts = TextToSpeech(config)
        self.conversation_history = []
        
    def process_text(self, text):
        """处理识别到的文本（这里可以接入 Hermes API）"""
        if not text:
            return ""
            
        print(f"📝 识别结果: {text}")
        
        # 移除唤醒词
        wakeword = self.config["wakeword"]
        if text.startswith(wakeword):
            text = text[len(wakeword):].strip()
            
        if not text:
            return "我在，请说"
            
        # 简单的本地响应（后续可接入 Hermes API）
        responses = {
            "你好": "你好！我是赫尔墨斯，有什么可以帮你的？",
            "时间": f"现在时间是 {time.strftime('%H点%M分')}",
            "天气": "抱歉，我暂时无法查询天气信息",
            "帮助": "你可以说话和我交流，我会用语音回复你",
        }
        
        for keyword, response in responses.items():
            if keyword in text:
                return response
                
        # 默认回复
        return f"你说的是：{text}。如需更智能的回复，请连接 Hermes API。"
        
    def on_hotkey_press(self):
        """热键按下时"""
        global is_recording
        if not is_recording:
            is_recording = True
            print("\n🎤 开始录音...")
            self.recorder.start()
            
    def on_hotkey_release(self):
        """热键释放时"""
        global is_recording
        if is_recording:
            is_recording = False
            print("⏹️ 停止录音，正在识别...")
            
            audio_file = self.recorder.stop()
            if audio_file:
                # 在后台线程处理
                threading.Thread(
                    target=self._process_audio, 
                    args=(audio_file,)
                ).start()
                
    def _process_audio(self, audio_file):
        """处理音频"""
        text = self.recognizer.recognize(audio_file)
        if text:
            response = self.process_text(text)
            if response:
                print(f"💬 回复: {response}")
                self.tts.sync_speak(response)
        else:
            print("❓ 未识别到内容")
            
    def run_hotkey_mode(self):
        """热键模式运行"""
        print(f"\n🎯 热键模式：按住 [{self.config['hotkey']}] 说话")
        print("按 [F12] 切换模式，[Esc] 退出\n")
        
        keyboard.on_press_key(
            self.config["hotkey"], 
            lambda _: self.on_hotkey_press()
        )
        keyboard.on_release_key(
            self.config["hotkey"], 
            lambda _: self.on_hotkey_release()
        )
        
    def run_wakeword_mode(self):
        """唤醒词模式运行"""
        print(f"\n🎯 唤醒词模式：说 [{self.config['wakeword']}] 唤醒")
        print("按 [F12] 切换模式，[Esc] 退出\n")
        print("⚠️ 唤醒词模式需要持续监听，CPU 占用较高")
        
        # 持续录音并检测唤醒词
        def continuous_listen():
            while is_running and mode == "wakeword":
                # 录制短片段检测唤醒词
                temp_file = self.recorder.stop()
                if temp_file:
                    text = self.recognizer.recognize(temp_file)
                    if self.config["wakeword"] in text:
                        print(f"🔔 检测到唤醒词!")
                        self.tts.sync_speak("在呢")
                        # 开始录制用户指令
                        self.on_hotkey_press()
                        time.sleep(3)  # 等待用户说完
                        self.on_hotkey_release()
                        
                time.sleep(0.5)
                
        threading.Thread(target=continuous_listen, daemon=True).start()
        
    def run(self):
        """运行助手"""
        global is_running, mode
        
        print("=" * 50)
        print("🤖 赫尔墨斯语音助手 v1.0")
        print("=" * 50)
        
        # 注册快捷键
        keyboard.on_press_key("f12", lambda _: self.toggle_mode())
        keyboard.on_press_key("esc", lambda _: self.stop())
        
        # 启动默认模式
        self.run_hotkey_mode()
        
        # 主循环
        try:
            while is_running:
                time.sleep(0.1)
        except KeyboardInterrupt:
            self.stop()
            
    def toggle_mode(self):
        """切换模式"""
        global mode
        mode = "wakeword" if mode == "hotkey" else "hotkey"
        print(f"\n🔄 切换到 {mode} 模式")
        
        if mode == "hotkey":
            self.run_hotkey_mode()
        else:
            self.run_wakeword_mode()
            
    def stop(self):
        """停止助手"""
        global is_running
        is_running = False
        print("\n👋 再见!")
        self.recorder.cleanup()
        sys.exit(0)


def main():
    """主函数"""
    assistant = HermesVoiceAssistant(CONFIG)
    assistant.run()


if __name__ == "__main__":
    main()
