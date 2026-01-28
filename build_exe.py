#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
打包脚本 - 将GUI程序打包成exe文件
使用方法: python build_exe.py
"""

import subprocess
import sys
import os

def build_exe():
    """使用PyInstaller打包exe"""
    print("开始打包exe文件...")
    print("=" * 60)
    
    # PyInstaller命令
    cmd = [
        'pyinstaller',
        '--onefile',                    # 打包成单个exe文件
        '--windowed',                   # 不显示控制台窗口（GUI程序）
        '--name=MD5修改工具',            # exe文件名
        '--icon=NONE',                  # 图标（如果有的话）
        '--clean',                      # 清理临时文件
        'md5_modifier_gui.py'           # 源文件
    ]
    
    try:
        subprocess.run(cmd, check=True)
        print("\n" + "=" * 60)
        print("打包完成！")
        print("exe文件位置: dist/MD5修改工具.exe")
        print("=" * 60)
    except subprocess.CalledProcessError as e:
        print(f"\n打包失败: {e}")
        print("\n请确保已安装PyInstaller:")
        print("pip install pyinstaller")
        sys.exit(1)
    except FileNotFoundError:
        print("\n错误: 未找到PyInstaller")
        print("请先安装PyInstaller:")
        print("pip install pyinstaller")
        sys.exit(1)

if __name__ == '__main__':
    build_exe()
