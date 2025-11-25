#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
DeepSeek功能统筹管理主程序
集成语音识别、文本总结、网页服务等功能
"""

import os
import sys
import importlib
import subprocess
from typing import Dict, List, Any, Optional

class DeepSeekManager:
    def __init__(self):
        self.voice_folder = "voice"
        self.output_folder = "output"
        self.services = {
            "1": {"name": "语音处理服务", "module": "voice_processing_service", "function": None},
            "2": {"name": "文本总结服务", "module": "deepseek_service", "function": None},
            "3": {"name": "百度语音识别", "module": "baidu_sar_simple", "function": None},
            "4": {"name": "网页服务", "module": None, "function": self.start_web_service},
            "5": {"name": "文件管理", "module": None, "function": self.manage_files}
        }
        
        # 创建必要的文件夹
        os.makedirs(self.voice_folder, exist_ok=True)
        os.makedirs(self.output_folder, exist_ok=True)
    
    def load_module(self, module_name: str):
        """动态加载模块"""
        try:
            return importlib.import_module(module_name)
        except ImportError as e:
            print(f"无法加载模块 {module_name}: {e}")
            return None
        except Exception as e:
            print(f"加载模块时出错: {e}")
            return None
    
    def start_web_service(self):
        """启动网页服务"""
        try:
            if os.path.exists("index.html"):
                print("正在启动网页服务...")
                print("访问地址: http://localhost:8000")
                print("按 Ctrl+C 停止服务")
                subprocess.run(["python3", "-m", "http.server", "8000"])
            else:
                print("未找到 index.html 文件")
        except KeyboardInterrupt:
            print("\n网页服务已停止")
        except Exception as e:
            print(f"启动网页服务失败: {e}")
    
    def manage_files(self):
        """文件管理功能"""
        print("\n文件管理:")
        print("1. 查看voice文件夹")
        print("2. 查看output文件夹")
        print("3. 清理output文件夹")
        print("4. 返回主菜单")
        
        choice = input("请选择: ").strip()
        
        if choice == "1":
            self.show_folder_content(self.voice_folder, "音频文件")
        elif choice == "2":
            self.show_folder_content(self.output_folder, "输出文件")
        elif choice == "3":
            self.clean_output_folder()
        elif choice == "4":
            return
        else:
            print("无效选择")
    
    def show_folder_content(self, folder_path: str, folder_name: str):
        """显示文件夹内容"""
        if os.path.exists(folder_path):
            files = os.listdir(folder_path)
            if files:
                print(f"\n{folder_name} ({len(files)}个):")
                for file in files:
                    file_path = os.path.join(folder_path, file)
                    size = os.path.getsize(file_path)
                    print(f"  {file} ({size} bytes)")
            else:
                print(f"{folder_name}为空")
        else:
            print(f"{folder_name}不存在")
    
    def clean_output_folder(self):
        """清理输出文件夹"""
        if os.path.exists(self.output_folder):
            files = os.listdir(self.output_folder)
            if files:
                confirm = input(f"确定要删除{len(files)}个文件吗? (y/n): ").lower()
                if confirm == 'y':
                    for file in files:
                        os.remove(os.path.join(self.output_folder, file))
                    print("输出文件夹已清理")
            else:
                print("输出文件夹为空")
        else:
            print("输出文件夹不存在")
    
    def check_dependencies(self):
        """检查依赖"""
        try:
            import requests
            print("✓ requests 已安装")
        except ImportError:
            print("✗ requests 未安装，请运行: pip install requests")
        
        # 检查百度语音识别依赖
        try:
            import requests
            print("✓ 百度语音识别依赖满足")
        except ImportError as e:
            print(f"✗ 百度语音识别依赖缺失: {e}")
    
    def show_status(self):
        """显示系统状态"""
        print("\n" + "="*50)
        print("DeepSeek 管理系统 - 状态")
        print("="*50)
        
        # 检查文件
        voice_files = os.listdir(self.voice_folder) if os.path.exists(self.voice_folder) else []
        output_files = os.listdir(self.output_folder) if os.path.exists(self.output_folder) else []
        
        print(f"语音文件夹: {len(voice_files)} 个文件")
        print(f"输出文件夹: {len(output_files)} 个文件")
        
        # 检查环境变量
        env_vars = {
            "BAIDU_APP_ID": os.getenv('BAIDU_APP_ID'),
            "BAIDU_API_KEY": os.getenv('BAIDU_API_KEY'), 
            "BAIDU_SECRET_KEY": os.getenv('BAIDU_SECRET_KEY'),
            "DEEPSEEK_API_KEY": os.getenv('DEEPSEEK_API_KEY')
        }
        
        print("\n环境变量配置:")
        for var, value in env_vars.items():
            status = "✓ 已设置" if value else "✗ 未设置"
            print(f"  {var}: {status}")
        
        print("="*50)
    
    def run_service(self, service_key: str):
        """运行指定服务"""
        service = self.services[service_key]
        
        if service["function"]:
            # 执行内置函数
            service["function"]()
        elif service["module"]:
            # 加载并执行模块
            module = self.load_module(service["module"])
            if module and hasattr(module, 'main'):
                module.main()
            else:
                print(f"模块 {service['module']} 没有 main() 函数")
        else:
            print("该功能暂未实现")
    
    def main_menu(self):
        """显示主菜单"""
        while True:
            print("\n" + "="*50)
            print("DeepSeek 功能管理系统")
            print("="*50)
            
            for key, service in self.services.items():
                print(f"{key}. {service['name']}")
            
            print("s. 系统状态")
            print("d. 检查依赖")
            print("q. 退出")
            print("="*50)
            
            choice = input("请选择功能: ").strip().lower()
            
            if choice == 'q':
                print("感谢使用，再见！")
                break
            elif choice == 's':
                self.show_status()
            elif choice == 'd':
                self.check_dependencies()
            elif choice in self.services:
                self.run_service(choice)
            else:
                print("无效选择，请重新输入")

def main():
    """主函数"""
    print("正在初始化 DeepSeek 管理系统...")
    
    # 检查必要依赖
    try:
        import requests
    except ImportError:
        print("错误: 请先安装依赖: pip install requests")
        return
    
    # 启动管理系统
    manager = DeepSeekManager()
    manager.main_menu()

if __name__ == "__main__":
    main()