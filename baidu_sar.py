#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
百度语音识别API客户端
用于将网页输入的语音内容转换为文字
需要安装: pip install baidu-aip pyaudio
"""

import os
import sys
import time
import json
import wave
import threading
from aip import AipSpeech
import pyaudio

class BaiduSpeechRecognizer:
    def __init__(self, app_id, api_key, secret_key):
        """
        初始化百度语音识别客户端
        :param app_id: 百度云应用ID
        :param api_key: 百度云API Key
        :param secret_key: 百度云Secret Key
        """
        self.client = AipSpeech(app_id, api_key, secret_key)
        self.audio = pyaudio.PyAudio()
        self.is_recording = False
        self.frames = []
        
    def record_audio(self, duration=5, sample_rate=16000, channels=1, chunk=1024):
        """
        录制音频
        :param duration: 录制时长(秒)
        :param sample_rate: 采样率
        :param channels: 声道数
        :param chunk: 每次读取的块大小
        """
        print(f"开始录音，请说话...（{duration}秒）")
        self.is_recording = True
        self.frames = []
        
        # 打开音频流
        stream = self.audio.open(
            format=pyaudio.paInt16,
            channels=channels,
            rate=sample_rate,
            input=True,
            frames_per_buffer=chunk
        )
        
        # 录制音频
        for _ in range(0, int(sample_rate / chunk * duration)):
            if self.is_recording:
                data = stream.read(chunk)
                self.frames.append(data)
            else:
                break
        
        # 停止录制
        stream.stop_stream()
        stream.close()
        print("录音结束")
        
        return self.frames
    
    def save_audio(self, frames, filename="output.wav", sample_rate=16000, channels=1):
        """
        保存录音为WAV文件
        """
        with wave.open(filename, 'wb') as wf:
            wf.setnchannels(channels)
            wf.setsampwidth(self.audio.get_sample_size(pyaudio.paInt16))
            wf.setframerate(sample_rate)
            wf.writeframes(b''.join(frames))
        
        return filename
    
    def recognize_from_file(self, audio_file, format='wav'):
        """
        从音频文件进行语音识别
        :param audio_file: 音频文件路径
        :param format: 音频格式
        """
        try:
            # 读取音频文件
            with open(audio_file, 'rb') as f:
                audio_data = f.read()
            
            # 调用百度语音识别API
            result = self.client.asr(audio_data, format, 16000, {
                'dev_pid': 1537,  # 1537表示识别普通话，支持其他语言
            })
            
            if result['err_no'] == 0:
                return result['result'][0]
            else:
                return f"识别错误: {result['err_msg']}"
                
        except Exception as e:
            return f"识别过程中发生错误: {str(e)}"
    
    def recognize_from_microphone(self, duration=5):
        """
        从麦克风实时录音并识别
        """
        # 录制音频
        frames = self.record_audio(duration)
        
        # 保存临时文件
        temp_file = f"temp_{int(time.time())}.wav"
        self.save_audio(frames, temp_file)
        
        # 识别语音
        result = self.recognize_from_file(temp_file)
        
        # 删除临时文件
        try:
            os.remove(temp_file)
        except:
            pass
            
        return result
    
    def recognize_text_input(self, text_input):
        """
        如果用户输入的是文本而不是语音文件，直接返回文本
        """
        return text_input.strip()

def main():
    # 从环境变量获取百度云认证信息，如果没有则提示用户输入
    app_id = os.getenv('BAIDU_APP_ID') or input("请输入百度云App ID: ")
    api_key = os.getenv('BAIDU_API_KEY') or input("请输入百度云API Key: ")
    secret_key = os.getenv('BAIDU_SECRET_KEY') or input("请输入百度云Secret Key: ")
    
    # 初始化识别器
    recognizer = BaiduSpeechRecognizer(app_id, api_key, secret_key)
    
    print("=" * 50)
    print("百度语音识别工具")
    print("=" * 50)
    print("1. 从麦克风录音识别")
    print("2. 输入文本内容")
    print("3. 从音频文件识别")
    print("4. 退出")
    print("=" * 50)
    
    while True:
        try:
            choice = input("请选择操作 (1-4): ").strip()
            
            if choice == '1':
                # 麦克风录音识别
                duration = input("请输入录音时长(秒，默认5秒): ").strip()
                duration = int(duration) if duration.isdigit() else 5
                
                result = recognizer.recognize_from_microphone(duration)
                print(f"识别结果: {result}")
                
            elif choice == '2':
                # 文本输入
                text = input("请输入文本内容: ")
                result = recognizer.recognize_text_input(text)
                print(f"输入内容: {result}")
                
            elif choice == '3':
                # 文件识别
                file_path = input("请输入音频文件路径: ").strip()
                if os.path.exists(file_path):
                    result = recognizer.recognize_from_file(file_path)
                    print(f"识别结果: {result}")
                else:
                    print("文件不存在")
                    
            elif choice == '4':
                print("感谢使用，再见！")
                break
                
            else:
                print("无效选择，请重新输入")
                
            print("-" * 50)
            
        except KeyboardInterrupt:
            print("\n程序已终止")
            break
        except Exception as e:
            print(f"发生错误: {str(e)}")

def recognize_web_input(text_or_file_path):
    """
    Web应用调用的函数
    :param text_or_file_path: 文本内容或音频文件路径
    :return: 识别结果
    """
    # 从环境变量获取认证信息
    app_id = os.getenv('BAIDU_APP_ID')
    api_key = os.getenv('BAIDU_API_KEY')
    secret_key = os.getenv('BAIDU_SECRET_KEY')
    
    if not all([app_id, api_key, secret_key]):
        raise ValueError("请设置环境变量: BAIDU_APP_ID, BAIDU_API_KEY, BAIDU_SECRET_KEY")
    
    recognizer = BaiduSpeechRecognizer(app_id, api_key, secret_key)
    
    # 检查输入是文件路径还是文本
    if os.path.exists(text_or_file_path):
        # 是文件路径，进行语音识别
        return recognizer.recognize_from_file(text_or_file_path)
    else:
        # 是文本内容，直接返回
        return recognizer.recognize_text_input(text_or_file_path)

if __name__ == "__main__":
    # 检查依赖
    try:
        import pyaudio
        from aip import AipSpeech
    except ImportError as e:
        print(f"缺少依赖: {e}")
        print("请安装依赖: pip install baidu-aip pyaudio")
        sys.exit(1)
    
    main()