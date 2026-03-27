import requests
import os
import tempfile
import zipfile


def download_ipa(url, log):

    log("开始检查下载链接...")

    try:
        # 先请求头部，判断链接是否有效
        head = requests.head(url, allow_redirects=True, timeout=10)

        if head.status_code != 200:
            # log(f"下载链接无效， {head.status_code}，请检查链接是否正常")
            return None

        content_type = head.headers.get("Content-Type", "").lower()

        # 简单判断是否可能是ipa
        if "ipa" not in url.lower() and "zip" not in content_type:
            # log("这是ios包安装器，不支持非ipa的文件安装！")
            return None

    except Exception as e:
        # log(f"链接检查失败: {e}")
        return None

    # log("链接有效，开始下载 ipa...")

    try:
        r = requests.get(url, stream=True, timeout=60)

        if r.status_code != 200:
            # log(f"下载失败: {r.status_code}，请加查下载链接或本地网络是否正常")
            return None

        path = os.path.join(tempfile.gettempdir(), "temp.ipa")

        with open(path, "wb") as f:
            for chunk in r.iter_content(8192):
                if chunk:
                    f.write(chunk)

        # log("下载完成，开始校验文件...")

        # IPA 本质是 zip
        if not zipfile.is_zipfile(path):
            os.remove(path)
            return None

        # log("IPA 文件校验成功")
        return path

    except Exception as e:
        # log(f"下载失败: {e}")
        return None