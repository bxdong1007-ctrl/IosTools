import subprocess
import os
import sys
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.join(BASE_DIR, "tools")

# def run_as_admin(cmd):
#     """直接以管理员权限运行命令"""
#     # 将命令列表转换为字符串
#     cmd_str = ' '.join(f'"{c}"' if ' ' in c else c for c in cmd)
    
#     # 使用ShellExecuteW以管理员权限运行
#     ctypes.windll.shell32.ShellExecuteW(
#         None,
#         "runas",        # 以管理员权限运行
#         cmd[0],         # 可执行文件路径
#         ' '.join(cmd[1:]),  # 参数
#         None,           # 工作目录
#         1               # 正常显示窗口
#     )

def install_ipa(udid, ipa_path, log):

    exe = os.path.join(TOOLS, "ideviceinstaller.exe")

    cmd = [
        exe,
        "-u",
        udid,
        "-i",
        ipa_path
    ]

    # log("安装中...请耐心等待。/n请保持设备链接，否则会安装失败。/n提示安装完成，才是真正的安装完毕！")

    process = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        creationflags=subprocess.CREATE_NO_WINDOW
    )

    for line in process.stdout:
        log(line.strip())

    process.wait()

    if process.returncode == 0:
        # log("安装成功！！！qaq！！！")
        return True
    else:
        # log("安装失败")
        return False