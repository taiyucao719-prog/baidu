#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
语音处理服务 - 集成语音识别和文本总结
处理voice文件夹中的音频文件，进行语音转文字并总结
依赖: pip install requests
"""

import os
import sys
import json
import time
import base64
import requests
from typing import Dict, List, Any, Optional

class VoiceProcessingService:
    def __init__(self, 
                 baidu_app_id: Optional[str] = None,
                 baidu_api_key: Optional[str] = None,
                 baidu_secret_key: Optional[str] = None,
                 deepseek_api_key: Optional[str] = None):
        """
        初始化语音处理服务
        """
        # 百度语音识别配置
        self.baidu_app_id = baidu_app_id or os.getenv('BAIDU_APP_ID')
        self.baidu_api_key = baidu_api_key or os.getenv('BAIDU_API_KEY')
        self.baidu_secret_key = baidu_secret_key or os.getenv('BAIDU_SECRET_KEY')
        
        # DeepSeek配置
        self.deepseek_api_key = deepseek_api_key or os.getenv('DEEPSEEK_API_KEY')
        
        # 文件夹配置
        self.voice_folder = "voice"
        self.output_folder = "output"
        
        # 创建必要的文件夹
        os.makedirs(self.voice_folder, exist_ok=True)
        os.makedirs(self.output_folder, exist_ok=True)
    
    def get_baidu_access_token(self) -> Optional[str]:
        """
        获取百度语音识别访问令牌
        """
        if not all([self.baidu_api_key, self.baidu_secret_key]):
            return None
            
        try:
            token_url = "https://aip.baidubce.com/oauth/2.0/token"
            params = {
                'grant_type': 'client_credentials',
                'client_id': self.baidu_api_key,
                'client_secret': self.baidu_secret_key
            }
            
            response = requests.post(token_url, params=params, timeout=10)
            result = response.json()
            
            if 'access_token' in result:
                return result['access_token']
            else:
                print(f"百度token获取失败: {result.get('error_description', '未知错误')}")
                return None
                
        except Exception as e:
            print(f"获取百度token异常: {str(e)}")
            return None
    
    def speech_to_text(self, audio_file_path: str) -> Dict[str, Any]:
        """
        语音转文字 - 使用百度语音识别API
        """
        if not all([self.baidu_app_id, self.baidu_api_key, self.baidu_secret_key]):
            return {"error": "百度语音API配置不完整"}
        
        access_token = self.get_baidu_access_token()
        if not access_token:
            return {"error": "获取百度访问令牌失败"}
        
        try:
            # 读取音频文件
            with open(audio_file_path, 'rb') as f:
                audio_data = f.read()
            
            # 准备识别请求
            url = f"https://aip.baidubce.com/rest/2.0/ocr/v1/general_basic?access_token={access_token}"
            headers = {'Content-Type': 'application/x-www-form-urlencoded'}
            
            data = {
                'format': 'wav',
                'rate': 16000,
                'channel': 1,
                'cuid': 'voice_processor',
                'token': access_token,
                'speech': base64.b64encode(audio_data).decode('utf-8'),
                'len': len(audio_data)
            }
            
            # 发送识别请求
            response = requests.post(url, headers=headers, data=data, timeout=30)
            result = response.json()
            
            if result.get('err_no') == 0:
                recognized_text = result.get('result', [])[0] if result.get('result') else ""
                return {
                    "success": True,
                    "text": recognized_text,
                    "file": os.path.basename(audio_file_path)
                }
            else:
                return {
                    "error": f"语音识别失败: {result.get('err_msg', '未知错误')}",
                    "file": os.path.basename(audio_file_path)
                }
                
        except Exception as e:
            return {
                "error": f"语音识别异常: {str(e)}",
                "file": os.path.basename(audio_file_path)
            }
    
    def summarize_text(self, text: str, max_tokens: int = 300) -> Dict[str, Any]:
        """
        使用DeepSeek总结文本
        """
        if not self.deepseek_api_key:
            return {"error": "DeepSeek API Key未配置"}
        
        try:
            headers = {
                "Authorization": f"Bearer {self.deepseek_api_key}",
                "Content-Type": "application/json"
            }
            
            data = {
                "model": "deepseek-reasoner",
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一个专业的文本总结助手。请用简洁明了的语言对文本进行总结，保留关键信息，去除冗余内容。"
                    },
                    {
                        "role": "user",
                        "content": f"请总结以下内容：\n\n{text}"
                    }
                ],
                "max_tokens": max_tokens,
                "temperature": 0.7
            }
            
            response = requests.post(
                "https://api.deepseek.com/chat/completions",
                headers=headers,
                json=data,
                timeout=30
            )
            
            if response.status_code == 200:
                result = response.json()
                if "choices" in result and result["choices"]:
                    summary = result["choices"][0]["message"]["content"]
                    usage = result.get("usage", {})
                    
                    return {
                        "success": True,
                        "summary": summary,
                        "usage": usage
                    }
            
            return {"error": f"总结失败: HTTP {response.status_code}"}
            
        except Exception as e:
            return {"error": f"总结异常: {str(e)}"}
    
    def get_audio_files(self) -> List[str]:
        """
        获取voice文件夹中的所有音频文件
        """
        audio_extensions = ['.wav', '.mp3', '.m4a', '.flac', '.aac']
        audio_files = []
        
        if os.path.exists(self.voice_folder):
            for file in os.listdir(self.voice_folder):
                if any(file.lower().endswith(ext) for ext in audio_extensions):
                    audio_files.append(os.path.join(self.voice_folder, file))
        
        return audio_files
    
    def process_voice_folder(self):
        """
        处理voice文件夹中的所有音频文件
        """
        audio_files = self.get_audio_files()
        
        if not audio_files:
            print(f"在 {self.voice_folder} 文件夹中未找到音频文件")
            print("支持的格式: .wav, .mp3, .m4a, .flac, .aac")
            return
        
        print(f"找到 {len(audio_files)} 个音频文件:")
        for i, file_path in enumerate(audio_files, 1):
            print(f"{i}. {os.path.basename(file_path)}")
        
        results = []
        for file_path in audio_files:
            print(f"\n处理文件: {os.path.basename(file_path)}")
            
            # 语音转文字
            stt_result = self.speech_to_text(file_path)
            if "error" in stt_result:
                print(f"✗ 语音识别失败: {stt_result['error']}")
                results.append(stt_result)
                continue
            
            print(f"✓ 识别成功: {stt_result['text'][:100]}...")
            
            # 文本总结
            if stt_result['text']:
                summary_result = self.summarize_text(stt_result['text'])
                if "error" in summary_result:
                    print(f"✗ 总结失败: {summary_result['error']}")
                else:
                    print(f"✓ 总结完成: {summary_result['summary'][:100]}...")
                
                # 保存结果
                result_data = {
                    "file": stt_result['file'],
                    "recognized_text": stt_result['text'],
                    "summary": summary_result.get('summary', ''),
                    "summary_error": summary_result.get('error', ''),
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
                }
                
                # 保存到输出文件
                output_file = os.path.join(
                    self.output_folder, 
                    f"result_{os.path.splitext(stt_result['file'])[0]}.json"
                )
                
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(result_data, f, ensure_ascii=False, indent=2)
                
                results.append(result_data)
        
        return results
    
    def show_config_status(self):
        """
        显示当前配置状态
        """
        print("=" * 50)
        print("语音处理服务 - 配置状态")
        print("=" * 50)
        
        print("百度语音识别配置:")
        print(f"  App ID: {'✓ 已配置' if self.baidu_app_id else '✗ 未配置'}")
        print(f"  API Key: {'✓ 已配置' if self.baidu_api_key else '✗ 未配置'}")
        print(f"  Secret Key: {'✓ 已配置' if self.baidu_secret_key else '✗ 未配置'}")
        
        print("\nDeepSeek配置:")
        print(f"  API Key: {'✓ 已配置' if self.deepseek_api_key else '✗ 未配置'}")
        
        print(f"\n文件夹配置:")
        print(f"  音频文件夹: {self.voice_folder}")
        print(f"  输出文件夹: {self.output_folder}")
        
        audio_files = self.get_audio_files()
        print(f"  音频文件数: {len(audio_files)}")
        
        print("=" * 50)

def main():
    """主函数"""
    print("=" * 50)
    print("语音处理服务 - 音频文件识别与总结")
    print("=" * 50)
    
    # 初始化服务
    service = VoiceProcessingService()
    service.show_config_status()
    
    # 检查必要配置
    if not all([service.baidu_app_id, service.baidu_api_key, service.baidu_secret_key]):
        print("\n请配置百度语音识别API:")
        print("1. 访问 https://ai.baidu.com/")
        print("2. 创建语音识别应用")
        print("3. 获取App ID, API Key, Secret Key")
        print("4. 设置环境变量:")
        print("   export BAIDU_APP_ID=your_app_id")
        print("   export BAIDU_API_KEY=your_api_key")
        print("   export BAIDU_SECRET_KEY=your_secret_key")
    
    if not service.deepseek_api_key:
        print("\n请配置DeepSeek API:")
        print("1. 访问 https://platform.deepseek.com/")
        print("2. 注册并获取API Key")
        print("3. 设置环境变量:")
        print("   export DEEPSEEK_API_KEY=your_api_key")
    
    # 询问是否继续
    if input("\n是否继续处理音频文件? (y/n): ").lower() == 'y':
        results = service.process_voice_folder()
        
        if results:
            print(f"\n处理完成！结果已保存到 {service.output_folder} 文件夹")
            success_count = sum(1 for r in results if 'recognized_text' in r)
            print(f"成功处理: {success_count}/{len(results)} 个文件")
        else:
            print("\n没有处理任何文件")

if __name__ == "__main__":
    # 检查依赖
    try:
        import requests
    except ImportError:
        print("请安装依赖: pip install requests")
        sys.exit(1)
    
    main()
