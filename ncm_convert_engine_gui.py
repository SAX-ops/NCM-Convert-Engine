import os
import threading
import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext
from ncm_convert_engine import decrypt_ncm

class NCMConverterApp:
    def __init__(self, root):
        self.root = root
        self.root.title("NCM 音频转换引擎 v1.0")
        self.root.geometry("800x680") # 稍微调高一点高度以容纳底部文字
        self.root.configure(bg="#F0F2F5")
        
        self.font_zh = ("微软雅黑", 10)
        self.font_title = ("微软雅黑", 16, "bold")
        self.font_log = ("Consolas", 10)

        self.setup_styles()
        self.setup_ui()
        self.cancel_flag = False

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('vista')
        style.configure("Action.TButton", font=("微软雅黑", 10, "bold"), padding=10)
        style.configure("Green.Horizontal.TProgressbar", troughcolor='#E1E1E1', background='#28A745', thickness=20)

    def setup_ui(self):
        # 1. 蓝色顶部 Header
        header_frame = tk.Frame(self.root, bg="#3F51B5", height=80)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)
        tk.Label(header_frame, text="NCM 音频转换引擎", font=self.font_title, bg="#3F51B5", fg="white").pack(expand=True)

        # 2. 主内容区
        main_content = tk.Frame(self.root, padx=30, pady=20, bg="#F0F2F5")
        main_content.pack(fill=tk.BOTH, expand=True)

        # 3. 任务配置卡片
        config_card = tk.LabelFrame(main_content, text=" 任务配置 ", font=("微软雅黑", 9, "bold"),
                                    bg="white", padx=20, pady=15, relief="flat", bd=1)
        config_card.pack(fill=tk.X, pady=(0, 15))
        
        tk.Label(config_card, text="单个文件:", font=self.font_zh, bg="white").grid(row=0, column=0, sticky=tk.W, pady=8)
        self.file_path = tk.StringVar()
        ttk.Entry(config_card, textvariable=self.file_path, width=62).grid(row=0, column=1, padx=10)
        ttk.Button(config_card, text="选择文件", command=self.select_file).grid(row=0, column=2)

        tk.Label(config_card, text="批量目录:", font=self.font_zh, bg="white").grid(row=1, column=0, sticky=tk.W, pady=8)
        self.dir_path = tk.StringVar()
        ttk.Entry(config_card, textvariable=self.dir_path, width=62).grid(row=1, column=1, padx=10)
        ttk.Button(config_card, text="选择目录", command=self.select_dir).grid(row=1, column=2)

        # 4. 按钮控制
        ctrl_frame = tk.Frame(main_content, bg="#F0F2F5")
        ctrl_frame.pack(fill=tk.X, pady=5)
        self.btn_start = ttk.Button(ctrl_frame, text=" 执行转换 ", style="Action.TButton", command=self.start)
        self.btn_start.pack(side=tk.LEFT, padx=(0, 15))
        self.btn_stop = ttk.Button(ctrl_frame, text="停止", state=tk.DISABLED, command=self.stop)
        self.btn_stop.pack(side=tk.LEFT)

        # 5. 进度条
        self.progress_var = tk.DoubleVar()
        self.bar = ttk.Progressbar(main_content, variable=self.progress_var, style="Green.Horizontal.TProgressbar")
        self.bar.pack(fill=tk.X, pady=(20, 5))
        self.status_text = tk.Label(main_content, text="就绪", font=self.font_zh, bg="#F0F2F5", fg="#666666")
        self.status_text.pack(anchor=tk.W)

        # 6. 深色日志区
        log_label = tk.Label(main_content, text=" 运行日志 ", font=("微软雅黑", 9, "bold"), bg="#F0F2F5", fg="#333333")
        log_label.pack(anchor=tk.W, pady=(15, 5))
        self.log_area = scrolledtext.ScrolledText(main_content, font=self.font_log, bg="#1E1E1E", fg="#D4D4D4", 
                                                 padx=10, pady=10, borderwidth=0, state=tk.DISABLED)
        self.log_area.pack(fill=tk.BOTH, expand=True)

        # --- 7. 底部水印与免责声明 (新增部分) ---
        footer_frame = tk.Frame(main_content, bg="#F0F2F5")
        footer_frame.pack(fill=tk.X, pady=(15, 0))

        # 这里的 fg="#BFBFBF" 是浅灰色，起到水印效果
        tk.Label(footer_frame, text="© 2026 SAX-ops | 开发者", font=("微软雅黑", 8), 
                 bg="#F0F2F5", fg="#BFBFBF").pack(side=tk.LEFT)

        tk.Label(footer_frame, text="* 本工具仅供学习交流使用，严禁用于任何商业用途 *", 
                 font=("微软雅黑", 8, "italic"), bg="#F0F2F5", fg="#BFBFBF").pack(side=tk.RIGHT)

    # ... (start, run, process_file 等逻辑函数保持不变) ...
    def log(self, msg):
        self.root.after(0, lambda: self._update_log(msg))

    def _update_log(self, msg):
        self.log_area.config(state=tk.NORMAL)
        self.log_area.insert(tk.END, f" {msg}\n")
        self.log_area.see(tk.END)
        self.log_area.config(state=tk.DISABLED)

    def select_file(self):
        p = filedialog.askopenfilename(filetypes=[("NCM文件", "*.ncm")])
        if p: self.file_path.set(p); self.dir_path.set("")

    def select_dir(self):
        p = filedialog.askdirectory()
        if p: self.dir_path.set(p); self.file_path.set("")

    def stop(self):
        self.cancel_flag = True
        self.log("[提示] 正在停止任务...")

    def start(self):
        f, d = self.file_path.get(), self.dir_path.get()
        if not f and not d: return
        self.btn_start.config(state=tk.DISABLED)
        self.btn_stop.config(state=tk.NORMAL)
        self.cancel_flag = False
        self.progress_var.set(0)
        threading.Thread(target=self.run, args=(f, d), daemon=True).start()

    def run(self, f, d):
        self.log(">>> 引擎启动...")
        if f:
            self.process_file(f)
            self.progress_var.set(100)
            self.status_text.config(text="单任务完成")
        else:
            files = [os.path.join(r, n) for r, _, fs in os.walk(d) for n in fs if n.lower().endswith('.ncm')]
            total = len(files)
            for i, p in enumerate(files):
                if self.cancel_flag: break
                self.status_text.config(text=f"处理中: {i+1}/{total}")
                self.process_file(p)
                self.progress_var.set(((i+1)/total)*100)
        self.log(">>> 任务结束。")
        self.root.after(0, lambda: self.btn_start.config(state=tk.NORMAL))
        self.root.after(0, lambda: self.btn_stop.config(state=tk.DISABLED))

    def process_file(self, p):
        success, out = decrypt_ncm(p, os.path.splitext(p)[0])
        self.log(f"[{'成功' if success else '失败'}] {out if success else p}")

if __name__ == "__main__":
    root = tk.Tk()
    app = NCMConverterApp(root)
    root.mainloop()