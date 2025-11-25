#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
百度语音识别API客户端（简化版）
使用标准库实现语音转文字功能
依赖: pip install requests
"""

import os
import sys
import time
import json
import base64
import requests
import wave
import io

class BaiduSpeechRecognizer:
    def __init__(self, api_key, secret_key):
        """
        初始化百度语音识别客户端
        :param api_key: 百度云API Key
        :param secret_key: 百度云Secret Key
        """
        self.api_key = api_key
        self.secret_key = secret_key
        self.access_token = None
        self.token_expire_time = 0
        
    def get_access_token(self):
        """
        获取百度API访问令牌
        """
        # 检查token是否过期
        if self.access_token and time.time() < self.token_expire_time:
            return self.access_token
            
        # 获取新token
        token_url = "https://aip.baidubce.com/oauth/2.0/token"
        params = {
            'grant_type': 'client_credentials',
            'client_id': self.api_key,
            'client_secret': self.secret_key
        }
        
        try:
            response = requests.post(token_url, params=params)
            result = response.json()
            
            if 'access_token' in result:
                self.access_token = result['access_token']
                self.token_expire_time = time.time() + result['expires_in'] - 300  # 提前5分钟过期
                return self.access_token
            else:
                raise Exception(f"获取token失败: {result.get('error_description', '未知错误')}")
                
        except Exception as e:
            raise Exception(f"获取access_token错误: {str(e)}")
    
    def recognize_audio(self, audio_data, format='wav', sample_rate=16000):
        """
        识别语音数据
        :param audio_data: 音频二进制数据
        :param format: 音频格式
        :param sample_rate: 采样率
        """
        try:
            # 获取访问令牌
            token = self.get_access_token()
            
            # 准备API请求
            url = f"https://aip.baidubce.com/rest/2.0/ocr/v1/general_basic?access_token={token}"
            headers = {'Content-Type': 'application/x-www-form-urlencoded'}
            
            # 准备请求数据
            data = {
                'format': format,
                'rate': sample_rate,
                'channel': 1,
                'cuid': 'python_client',
                'token': token,
                'speech': base64.b64encode(audio_data).decode('utf-8'),
                'len': len(audio_data)
            }
            
            # 发送请求
            response = requests.post(url, headers=headers, data=data)
            result = response.json()
            
            # 处理响应
            if result.get('err_no') == 0:
                return result.get('result', [])[0] if result.get('result') else "识别无结果"
            else:
                return f"识别错误: {result.get('err_msg', '未知错误')}"
                
        except Exception as e:
            return f"识别过程中发生错误: {str(e)}"
    
    def recognize_from_file(self, file_path):
        """
        从音频文件识别
        """
        try:
            with open(file_path, 'rb') as f:
                audio_data = f.read()
            return self.recognize_audio(audio_data)
        except Exception as e:
            return f"读取文件错误: {str(e)}"
    
    def create_test_audio(self, text="测试音频"):
        """
        创建测试音频文件（使用系统say命令）
        """
        try:
            import subprocess
            temp_file = f"test_{int(time.time())}.wav"
            subprocess.run(['say', '-o', temp_file, text])
            return temp_file
        except:
            return None

def main():
    print("=" * 50)
    print("百度语音识别工具（简化版）")
    print("=" * 50)
    
    # 获取API密钥
    api_key = os.getenv('BAIDU_API_KEY') or input("请输入百度云API Key: ")
    secret_key = os.getenv('BAIDU_SECRET_KEY') or input("请输入百度云Secret Key: ")
    
    if not api_key or not secret_key:
        print("错误: API Key和Secret Key不能为空")
        return
    
    # 初始化识别器
    recognizer = BaiduSpeechRecognizer(api_key, secret_key)
    
    while True:
        print("\n请选择操作:")
        print("1. 从音频文件识别")
        print("2. 创建测试音频并识别")
        print("3. 退出")
        
        choice = input("请输入选择 (1-3): ").strip()
        
        if choice == '1':
            file_path = input("请输入音频文件路径: ").strip()
            if os.path.exists(file_path):
                result = recognizer.recognize_from_file(file_path)
                print(f"识别结果: {result}")
            else:
                print("文件不存在")
                
        elif choice == '2':
            text = input("请输入要转换为语音的文本: ").strip()
            if text:
                audio_file = recognizer.create_test_audio(text)
                if audio_file:
                    print(f"已创建测试音频: {audio_file}")
                    result = recognizer.recognize_from_file(audio_file)
                    print(f"识别结果: {result}")
                    # 清理临时文件
                    try:
                        os.remove(audio_file)
                    except:
                        pass
                else:
                    print("创建测试音频失败（可能需要macOS系统）")
            else:
                print("文本不能为空")
                
        elif choice == '3':
            print("感谢使用，再见！")
            break
            
        else:
            print("无效选择，请重新输入")

if __name__ == "__main__":
    # 检查依赖
    try:
        import requests
    except ImportError:
        print("请安装requests: pip install requests")
        sys.exit(1)
    
    main()