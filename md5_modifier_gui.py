#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
批量修改文件MD5值的GUI工具
原理：在文件末尾追加少量数据来改变文件内容，从而改变MD5值
"""

import os
import hashlib
import threading
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, scrolledtext, messagebox


class MD5ModifierGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("批量修改文件MD5值工具")
        self.root.geometry("800x600")
        self.root.resizable(True, True)
        
        # 变量
        self.directory_path = tk.StringVar()
        self.recursive_var = tk.BooleanVar(value=True)
        self.extensions_var = tk.StringVar()
        self.dry_run_var = tk.BooleanVar(value=False)
        self.is_processing = False
        
        self.setup_ui()
        
    def setup_ui(self):
        """设置用户界面"""
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(4, weight=1)
        
        # 文件夹选择
        ttk.Label(main_frame, text="目标文件夹:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.directory_path, width=50).grid(
            row=0, column=1, sticky=(tk.W, tk.E), padx=5, pady=5
        )
        ttk.Button(main_frame, text="浏览...", command=self.browse_directory).grid(
            row=0, column=2, padx=5, pady=5
        )
        
        # 递归处理选项
        ttk.Checkbutton(
            main_frame, 
            text="递归处理子文件夹", 
            variable=self.recursive_var
        ).grid(row=1, column=0, columnspan=3, sticky=tk.W, pady=5)
        
        # 文件扩展名过滤
        ttk.Label(main_frame, text="文件扩展名过滤:").grid(row=2, column=0, sticky=tk.W, pady=5)
        ttk.Entry(main_frame, textvariable=self.extensions_var, width=50).grid(
            row=2, column=1, sticky=(tk.W, tk.E), padx=5, pady=5
        )
        ttk.Label(
            main_frame, 
            text="(用空格分隔，如: .mp4 .avi .mkv，留空则处理所有文件)",
            font=("", 8),
            foreground="gray"
        ).grid(row=3, column=1, sticky=tk.W, padx=5)
        
        # 试运行模式
        ttk.Checkbutton(
            main_frame, 
            text="试运行模式（只查看不修改）", 
            variable=self.dry_run_var
        ).grid(row=4, column=0, columnspan=3, sticky=tk.W, pady=5)
        
        # 操作按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=5, column=0, columnspan=3, pady=10)
        
        self.start_button = ttk.Button(
            button_frame, 
            text="开始处理", 
            command=self.start_processing,
            width=15
        )
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(
            button_frame, 
            text="清空日志", 
            command=self.clear_log,
            width=15
        ).pack(side=tk.LEFT, padx=5)
        
        # 进度条
        self.progress_var = tk.StringVar(value="就绪")
        ttk.Label(main_frame, text="状态:").grid(row=6, column=0, sticky=tk.W, pady=5)
        self.progress_label = ttk.Label(main_frame, textvariable=self.progress_var)
        self.progress_label.grid(row=6, column=1, sticky=tk.W, padx=5, pady=5)
        
        self.progress_bar = ttk.Progressbar(
            main_frame, 
            mode='indeterminate',
            length=400
        )
        self.progress_bar.grid(row=7, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        # 日志显示区域
        ttk.Label(main_frame, text="处理日志:").grid(row=8, column=0, columnspan=3, sticky=tk.W, pady=(10, 5))
        
        log_frame = ttk.Frame(main_frame)
        log_frame.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        log_frame.columnconfigure(0, weight=1)
        log_frame.rowconfigure(0, weight=1)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame, 
            height=15, 
            wrap=tk.WORD,
            font=("Consolas", 9)
        )
        self.log_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
    def browse_directory(self):
        """浏览文件夹"""
        directory = filedialog.askdirectory(title="选择要处理的文件夹")
        if directory:
            self.directory_path.set(directory)
            self.log(f"已选择文件夹: {directory}")
    
    def log(self, message):
        """添加日志"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update_idletasks()
    
    def clear_log(self):
        """清空日志"""
        self.log_text.delete(1.0, tk.END)
    
    def calculate_md5(self, file_path):
        """计算文件的MD5值"""
        hash_md5 = hashlib.md5()
        try:
            with open(file_path, 'rb') as f:
                for chunk in iter(lambda: f.read(4096), b''):
                    hash_md5.update(chunk)
            return hash_md5.hexdigest()
        except Exception as e:
            self.log(f"  计算MD5失败: {e}")
            return None
    
    def modify_file_md5(self, file_path, append_data=b' '):
        """修改文件的MD5值"""
        try:
            # 计算原始MD5
            old_md5 = self.calculate_md5(file_path)
            if old_md5 is None:
                return None, None
            
            # 在文件末尾追加数据
            with open(file_path, 'ab') as f:
                f.write(append_data)
            
            # 计算新的MD5
            new_md5 = self.calculate_md5(file_path)
            if new_md5 is None:
                return None, None
            
            return old_md5, new_md5
        except Exception as e:
            self.log(f"  修改文件失败: {e}")
            return None, None
    
    def start_processing(self):
        """开始处理"""
        if self.is_processing:
            messagebox.showwarning("警告", "正在处理中，请稍候...")
            return
        
        directory = self.directory_path.get().strip()
        if not directory:
            messagebox.showerror("错误", "请先选择要处理的文件夹！")
            return
        
        # 移除可能的引号
        directory = directory.strip('"').strip("'")
        dir_path = Path(directory)
        
        if not dir_path.exists():
            messagebox.showerror("错误", f"文件夹不存在: {directory}")
            return
        
        if not dir_path.is_dir():
            messagebox.showerror("错误", f"路径不是文件夹: {directory}")
            return
        
        # 在新线程中处理，避免界面冻结
        self.is_processing = True
        self.start_button.config(state='disabled')
        self.progress_bar.start(10)
        self.progress_var.set("正在处理...")
        
        thread = threading.Thread(target=self.process_files, args=(directory,), daemon=True)
        thread.start()
    
    def process_files(self, directory):
        """处理文件（在后台线程中运行）"""
        try:
            directory = Path(directory)
            recursive = self.recursive_var.get()
            extensions_input = self.extensions_var.get().strip()
            file_extensions = extensions_input.split() if extensions_input else None
            dry_run = self.dry_run_var.get()
            
            self.log("=" * 60)
            self.log(f"开始处理文件夹: {directory}")
            self.log(f"递归处理: {'是' if recursive else '否'}")
            self.log(f"文件扩展名: {file_extensions if file_extensions else '所有文件'}")
            self.log(f"试运行模式: {'是' if dry_run else '否'}")
            self.log("=" * 60)
            self.log("")
            
            # 收集要处理的文件
            files_to_process = []
            if recursive:
                if file_extensions:
                    for ext in file_extensions:
                        files_to_process.extend(directory.rglob(f'*{ext}'))
                else:
                    files_to_process = list(directory.rglob('*'))
            else:
                if file_extensions:
                    files_to_process = [f for ext in file_extensions for f in directory.glob(f'*{ext}')]
                else:
                    files_to_process = [f for f in directory.iterdir() if f.is_file()]
            
            # 过滤出文件（排除目录）
            files_to_process = [f for f in files_to_process if f.is_file()]
            
            if not files_to_process:
                self.log("未找到要处理的文件")
                self.finish_processing(0, 0)
                return
            
            self.log(f"找到 {len(files_to_process)} 个文件")
            if dry_run:
                self.log("【试运行模式】不会实际修改文件")
            self.log("")
            
            success_count = 0
            fail_count = 0
            
            for idx, file_path in enumerate(files_to_process, 1):
                if not self.is_processing:  # 检查是否被取消
                    break
                
                # 更新进度
                self.progress_var.set(f"正在处理 ({idx}/{len(files_to_process)}): {file_path.name}")
                
                self.log(f"[{idx}/{len(files_to_process)}] 处理: {file_path.name}")
                
                if dry_run:
                    old_md5 = self.calculate_md5(file_path)
                    if old_md5:
                        self.log(f"  当前MD5: {old_md5}")
                        self.log(f"  [试运行] 将追加数据修改MD5")
                    self.log("")
                    continue
                
                old_md5, new_md5 = self.modify_file_md5(file_path)
                
                if old_md5 and new_md5:
                    if old_md5 != new_md5:
                        self.log(f"  ✓ 成功")
                        self.log(f"  原MD5: {old_md5}")
                        self.log(f"  新MD5: {new_md5}")
                        success_count += 1
                    else:
                        self.log(f"  ⚠ MD5未改变（可能文件已包含追加的数据）")
                        fail_count += 1
                else:
                    self.log(f"  ✗ 失败")
                    fail_count += 1
                self.log("")
            
            self.finish_processing(success_count, fail_count)
            
        except Exception as e:
            self.log(f"处理过程中发生错误: {e}")
            self.finish_processing(0, 0)
            messagebox.showerror("错误", f"处理失败: {e}")
    
    def finish_processing(self, success_count, fail_count):
        """完成处理"""
        self.is_processing = False
        self.progress_bar.stop()
        self.progress_var.set(f"处理完成：成功 {success_count} 个，失败 {fail_count} 个")
        self.start_button.config(state='normal')
        
        self.log("")
        self.log("=" * 60)
        self.log(f"处理完成：成功 {success_count} 个，失败 {fail_count} 个")
        self.log("=" * 60)
        
        messagebox.showinfo("完成", f"处理完成！\n成功: {success_count} 个\n失败: {fail_count} 个")


def main():
    root = tk.Tk()
    app = MD5ModifierGUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
