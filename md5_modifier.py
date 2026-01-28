#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量修改文件MD5值的轻量级脚本
原理：在文件末尾追加少量数据来改变文件内容，从而改变MD5值
"""

import os
import hashlib
import argparse
from pathlib import Path


def calculate_md5(file_path):
    """计算文件的MD5值"""
    hash_md5 = hashlib.md5()
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    except Exception as e:
        print(f"计算MD5失败 {file_path}: {e}")
        return None


def modify_file_md5(file_path, append_data=b' '):
    """
    修改文件的MD5值
    
    Args:
        file_path: 文件路径
        append_data: 要追加的数据，默认为一个空格字节
    
    Returns:
        (old_md5, new_md5) 元组，如果失败返回 (None, None)
    """
    try:
        # 计算原始MD5
        old_md5 = calculate_md5(file_path)
        if old_md5 is None:
            return None, None
        
        # 在文件末尾追加数据
        with open(file_path, 'ab') as f:
            f.write(append_data)
        
        # 计算新的MD5
        new_md5 = calculate_md5(file_path)
        if new_md5 is None:
            return None, None
        
        return old_md5, new_md5
    except Exception as e:
        print(f"修改文件失败 {file_path}: {e}")
        return None, None


def batch_modify_md5(directory, recursive=False, file_extensions=None, dry_run=False):
    """
    批量修改目录下文件的MD5值
    
    Args:
        directory: 目标目录路径
        recursive: 是否递归处理子目录
        file_extensions: 文件扩展名列表，如 ['.mp4', '.avi']，None表示处理所有文件
        dry_run: 是否为试运行模式（只显示，不实际修改）
    """
    directory = Path(directory)
    if not directory.exists():
        print(f"错误：目录不存在 {directory}")
        return
    
    # 收集要处理的文件
    files_to_process = []
    if recursive:
        if file_extensions:
            # 递归查找指定扩展名的文件
            for ext in file_extensions:
                files_to_process.extend(directory.rglob(f'*{ext}'))
        else:
            # 递归查找所有文件
            files_to_process = list(directory.rglob('*'))
    else:
        if file_extensions:
            files_to_process = [f for ext in file_extensions for f in directory.glob(f'*{ext}')]
        else:
            files_to_process = [f for f in directory.iterdir() if f.is_file()]
    
    # 过滤出文件（排除目录）
    files_to_process = [f for f in files_to_process if f.is_file()]
    
    if not files_to_process:
        print(f"未找到要处理的文件")
        return
    
    print(f"找到 {len(files_to_process)} 个文件")
    if dry_run:
        print("【试运行模式】不会实际修改文件\n")
    
    success_count = 0
    fail_count = 0
    
    for file_path in files_to_process:
        print(f"处理: {file_path.name}")
        
        if dry_run:
            old_md5 = calculate_md5(file_path)
            if old_md5:
                print(f"  当前MD5: {old_md5}")
                print(f"  [试运行] 将追加数据修改MD5")
            print()
            continue
        
        old_md5, new_md5 = modify_file_md5(file_path)
        
        if old_md5 and new_md5:
            if old_md5 != new_md5:
                print(f"  ✓ 成功")
                print(f"  原MD5: {old_md5}")
                print(f"  新MD5: {new_md5}")
                success_count += 1
            else:
                print(f"  ⚠ MD5未改变（可能文件已包含追加的数据）")
                fail_count += 1
        else:
            print(f"  ✗ 失败")
            fail_count += 1
        print()
    
    if not dry_run:
        print(f"\n处理完成：成功 {success_count} 个，失败 {fail_count} 个")


def main():
    parser = argparse.ArgumentParser(
        description='批量修改文件MD5值的轻量级工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  # 交互式输入文件夹路径
  python md5_modifier.py

  # 修改当前目录下所有文件的MD5
  python md5_modifier.py .

  # 修改指定目录下所有视频文件的MD5（递归）
  python md5_modifier.py /path/to/videos -r -e .mp4 .avi .mkv

  # 试运行模式（只查看，不实际修改）
  python md5_modifier.py . --dry-run
        """
    )
    
    parser.add_argument('directory', nargs='?', help='目标目录路径（不提供则进入交互模式）')
    parser.add_argument('-r', '--recursive', action='store_true', 
                       help='递归处理子目录（交互模式下默认启用）')
    parser.add_argument('-e', '--extensions', nargs='+', 
                       help='指定文件扩展名（如 .mp4 .avi），不指定则处理所有文件')
    parser.add_argument('--dry-run', action='store_true',
                       help='试运行模式，只显示将要处理的文件，不实际修改')
    
    args = parser.parse_args()
    
    # 如果没有提供目录路径，进入交互模式
    if args.directory is None:
        print("=" * 60)
        print("批量修改文件MD5值工具 - 交互模式")
        print("=" * 60)
        print()
        
        # 获取文件夹路径
        while True:
            directory = input("请输入要处理的文件夹路径（支持相对路径和绝对路径）: ").strip()
            if not directory:
                print("路径不能为空，请重新输入。")
                continue
            
            # 移除可能的引号
            directory = directory.strip('"').strip("'")
            
            dir_path = Path(directory)
            if not dir_path.exists():
                print(f"错误：路径不存在 '{directory}'")
                retry = input("是否重新输入？(y/n): ").strip().lower()
                if retry != 'y':
                    print("已取消操作。")
                    return
                continue
            
            if not dir_path.is_dir():
                print(f"错误：'{directory}' 不是一个文件夹")
                retry = input("是否重新输入？(y/n): ").strip().lower()
                if retry != 'y':
                    print("已取消操作。")
                    return
                continue
            
            break
        
        # 询问是否递归处理（默认是）
        recursive_input = input("是否递归处理子文件夹？(Y/n，默认Y): ").strip().lower()
        recursive = recursive_input != 'n'
        
        # 询问文件扩展名过滤
        extensions_input = input("指定文件扩展名（用空格分隔，如 .mp4 .avi，留空则处理所有文件）: ").strip()
        file_extensions = extensions_input.split() if extensions_input else None
        
        # 询问是否试运行
        dry_run_input = input("是否试运行模式（只查看不修改）？(y/N，默认N): ").strip().lower()
        dry_run = dry_run_input == 'y'
        
        print()
        print("-" * 60)
        
        # 执行处理
        batch_modify_md5(
            directory=directory,
            recursive=recursive,
            file_extensions=file_extensions,
            dry_run=dry_run
        )
    else:
        # 命令行模式
        batch_modify_md5(
            directory=args.directory,
            recursive=args.recursive,
            file_extensions=args.extensions,
            dry_run=args.dry_run
        )


if __name__ == '__main__':
    main()
