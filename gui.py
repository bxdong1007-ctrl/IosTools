import tkinter as tk
from tkinter import filedialog
import threading
import os

from device import get_devices
from installer import install_ipa
from downloader import download_ipa


class App:

    def __init__(self, root):

        self.root = root
        root.title("Ios安装工具 dio v1.0")
        root.geometry("520x420")
        root.configure(bg="#2b2b2b")

        # 设备状态
        self.device_label = tk.Label(
            root,
            text="设备: 未检测",
            fg="white",
            bg="#2b2b2b",
            font=("Arial", 11)
        )
        self.device_label.pack(pady=5)

        # 刷新按钮
        self.refresh_btn = tk.Button(
            root,
            text="刷新设备",
            command=self.refresh,
            bg="#3498db",
            fg="white",
            width=20
        )
        self.refresh_btn.pack(pady=5)

        # IPA路径
        self.path_entry = tk.Entry(
            root,
            width=60,
            bg="#3c3f41",
            fg="white",
            insertbackground="white"
        )
        self.path_entry.pack(pady=5)

        # 选择文件
        self.file_btn = tk.Button(
            root,
            text="选择本地ipa包体",
            command=self.choose_file,
            bg="#27ae60",
            fg="white",
            width=20
        )
        self.file_btn.pack(pady=5)

        # 安装按钮
        self.install_btn = tk.Button(
            root,
            text="安装",
            command=self.install_thread,
            bg="#e67e22",
            fg="white",
            width=20
        )
        self.install_btn.pack(pady=5)

        # 日志框
        self.log = tk.Text(
            root,
            height=15,
            bg="#1e1e1e",
            fg="white"
        )
        self.log.pack(padx=10, pady=10, fill="both", expand=True)

        # 日志颜色标签
        self.log.tag_config("info", foreground="white")
        self.log.tag_config("success", foreground="#2ecc71")
        self.log.tag_config("error", foreground="#e74c3c")
        self.log.tag_config("warn", foreground="#f1c40f")

        self.device = None

        self.refresh()

    # 日志输出
    def log_msg(self, msg, tag="info"):

        self.log.insert(tk.END, msg + "\n", tag)
        self.log.see(tk.END)

    # 刷新设备
    def refresh(self):

        devices = get_devices()

        if devices:
            self.device = devices[0]

            self.device_label.config(
                text=f"设备UDID: {self.device}",
                fg="#2ecc71"
            )

            self.log_msg("已检测到设备，可以进行安装操作，支持本地指定ipa文件与指定ipa的下载链接进行安装", "success")

        else:
            self.device_label.config(
                text="未检测到设备",
                fg="#e74c3c"
            )

            self.log_msg("未检测到设备", "error")

    # 选择文件
    def choose_file(self):

        path = filedialog.askopenfilename(filetypes=[("IPA", "*.ipa")])

        if path:
            self.path_entry.delete(0, tk.END)
            self.path_entry.insert(0, path)

            self.log_msg(f"已选择: {path}", "info")

    # 启动安装线程
    def install_thread(self):

        t = threading.Thread(target=self.install)
        t.start()

    # 安装
    def install(self):

        if not self.device:
            self.log_msg("未检测到设备", "error")
            return

        path = self.path_entry.get()

        if path.startswith("http"):

            self.log_msg("正在下载ipa中...请保持设备链接。", "warn")

            path = download_ipa(path, self.log_msg)

        if not os.path.exists(path):
            self.log_msg("ipa文件不存在，请检查路径", "error")
            return
        if path is None:
            self.log_msg("ipa 下载失败，请检查下载链接", "error")
            return

        self.log_msg("安装中...请耐心等耐。请保持设备链接，否则会安装失败。提示安装完成，才是真正的安装完毕！", "warn")

        install_ipa(self.device, path, self.log_msg)

        self.log_msg("安装完成！！！太好了 ~qwq~ 大人 请享用@@@", "success")


def start_gui():

    root = tk.Tk()

    App(root)

    root.mainloop()