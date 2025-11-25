#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
DeepSeek文本总结服务
使用DeepSeek API对输入文本进行智能总结
依赖: pip install requests
"""

import os
import sys
import json
import requests
from typing import Dict, Any, Optional

class DeepSeekService:
    def __init__(self, api_key: Optional[str] = None):
        """
        初始化DeepSeek服务
        :param api_key: DeepSeek API密钥，默认为环境变量DEEPSEEK_API_KEY
        """
        self.api_key = api_key or os.getenv('DEEPSEEK_API_KEY')
        self.base_url = "https://api.deepseek.com"
        self.headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        if not self.api_key:
            raise ValueError("请设置DeepSeek API Key或设置环境变量DEEPSEEK_API_KEY")
    
    def summarize_text(self, text: str, 
                      model: str = "deepseek-reasoner",
                      max_tokens: int = 500,
                      temperature: float = 0.7) -> Dict[str, Any]:
        """
        对文本进行智能总结
        :param text: 需要总结的文本
        :param model: 使用的模型，默认deepseek-reasoner
        :param max_tokens: 最大输出token数
        :param temperature: 生成温度，控制随机性
        :return: 总结结果字典
        """
        if not text or len(text.strip()) < 10:
            return {"error": "输入文本太短，至少需要10个字符"}
        
        try:
            # 构造请求数据
            data = {
                "model": model,
                "messages": [
                    {
                        "role": "system",
                        "content": "你是一个专业的文本总结助手。请用简洁明了的语言对用户输入的文本进行总结，保留关键信息，去除冗余内容。总结应该准确反映原文的核心观点和重要细节。"
                    },
                    {
                        "role": "user",
                        "content": f"请对以下文本进行总结：\n\n{text}"
                    }
                ],
                "max_tokens": max_tokens,
                "temperature": temperature,
                "stream": False
            }
            
            # 发送API请求
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=data,
                timeout=30
            )
            
            # 检查响应状态
            if response.status_code != 200:
                return {
                    "error": f"API请求失败: {response.status_code}",
                    "details": response.text
                }
            
            result = response.json()
            
            # 提取总结结果
            if "choices" in result and len(result["choices"]) > 0:
                summary = result["choices"][0]["message"]["content"]
                usage = result.get("usage", {})
                
                return {
                    "summary": summary,
                    "usage": usage,
                    "model": result.get("model", model),
                    "success": True
                }
            else:
                return {"error": "API响应格式异常", "response": result}
                
        except requests.exceptions.Timeout:
            return {"error": "API请求超时，请稍后重试"}
        except requests.exceptions.ConnectionError:
            return {"error": "网络连接错误，请检查网络连接"}
        except requests.exceptions.RequestException as e:
            return {"error": f"请求异常: {str(e)}"}
        except Exception as e:
            return {"error": f"处理异常: {str(e)}"}
    
    def batch_summarize(self, texts: list, **kwargs) -> list:
        """
        批量总结多个文本
        :param texts: 文本列表
        :param kwargs: 其他参数传递给summarize_text
        :return: 总结结果列表
        """
        results = []
        for i, text in enumerate(texts):
            print(f"正在处理第 {i+1}/{len(texts)} 个文本...")
            result = self.summarize_text(text, **kwargs)
            results.append({
                "index": i,
                "text_preview": text[:100] + "..." if len(text) > 100 else text,
                "result": result
            })
        return results
    
    def analyze_summary_quality(self, original_text: str, summary: str) -> Dict[str, Any]:
        """
        分析总结质量
        :param original_text: 原文
        :param summary: 总结文本
        :return: 质量分析结果
        """
        if not summary or "error" in summary:
            return {"error": "无效的总结文本"}
        
        prompt = f"""
        请分析以下总结文本的质量：
        
        原文（前200字符）: {original_text[:200]}...
        总结: {summary}
        
        请从以下几个方面评估：
        1. 信息完整性（是否包含关键信息）
        2. 准确性（是否准确反映原文）
        3. 简洁性（是否去除冗余）
        4. 可读性（语言是否流畅）
        
        请给出1-5分的评分和简要评语。
        """
        
        try:
            data = {
                "model": "deepseek-reasoner",
                "messages": [
                    {"role": "user", "content": prompt}
                ],
                "max_tokens": 300,
                "temperature": 0.3
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                headers=self.headers,
                json=data,
                timeout=20
            )
            
            if response.status_code == 200:
                result = response.json()
                if "choices" in result and result["choices"]:
                    analysis = result["choices"][0]["message"]["content"]
                    return {
                        "analysis": analysis,
                        "original_length": len(original_text),
                        "summary_length": len(summary),
                        "compression_ratio": f"{len(summary)/len(original_text)*100:.1f}%"
                    }
            
            return {"error": "质量分析失败"}
            
        except Exception as e:
            return {"error": f"质量分析异常: {str(e)}"}

def main():
    """命令行交互界面"""
    print("=" * 50)
    print("DeepSeek文本总结服务")
    print("=" * 50)
    
    # 获取API密钥
    api_key = os.getenv('DEEPSEEK_API_KEY')
    if not api_key:
        api_key = input("请输入DeepSeek API Key: ").strip()
        if not api_key:
            print("错误: API Key不能为空")
            return
    
    # 初始化服务
    try:
        service = DeepSeekService(api_key)
        print("✓ 服务初始化成功")
    except Exception as e:
        print(f"✗ 服务初始化失败: {e}")
        return
    
    while True:
        print("\n请选择操作:")
        print("1. 总结单段文本")
        print("2. 批量总结文本")
        print("3. 退出")
        
        choice = input("请输入选择 (1-3): ").strip()
        
        if choice == '1':
            text = input("请输入要总结的文本: ").strip()
            if text:
                print("正在生成总结...")
                result = service.summarize_text(text)
                
                if "error" in result:
                    print(f"错误: {result['error']}")
                else:
                    print("\n" + "=" * 50)
                    print("总结结果:")
                    print("=" * 50)
                    print(result["summary"])
                    print("\n统计信息:")
                    print(f"- 模型: {result['model']}")
                    print(f"- 使用token: {result['usage']}")
                    
                    # 可选质量分析
                    if input("\n是否进行质量分析? (y/n): ").lower() == 'y':
                        analysis = service.analyze_summary_quality(text, result["summary"])
                        if "analysis" in analysis:
                            print("\n质量分析:")
                            print(analysis["analysis"])
                            print(f"\n原文长度: {analysis['original_length']} 字符")
                            print(f"总结长度: {analysis['summary_length']} 字符")
                            print(f"压缩率: {analysis['compression_ratio']}")
            
        elif choice == '2':
            texts = []
            print("请输入多段文本（输入'完成'结束）:")
            while True:
                text = input(f"文本 {len(texts)+1}: ").strip()
                if text.lower() == '完成':
                    break
                if text:
                    texts.append(text)
            
            if texts:
                print(f"开始批量处理 {len(texts)} 个文本...")
                results = service.batch_summarize(texts)
                
                print("\n批量处理完成:")
                for i, result in enumerate(results):
                    print(f"\n{i+1}. {result['text_preview']}")
                    if "error" in result["result"]:
                        print(f"   错误: {result['result']['error']}")
                    else:
                        print(f"   总结: {result['result']['summary'][:100]}...")
            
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