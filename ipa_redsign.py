#!/usr/bin/env python3
"""
IPA重签名脚本
适用于macOS系统
需要安装：xcode-select, security, codesign, zip, unzip
"""

import os
import sys
import shutil
import subprocess
import plistlib
import argparse
from pathlib import Path

class IPAResigner:
    def __init__(self, ipa_path, bundle_id, certificate_name, provisioning_profile, output_path=None):
        self.ipa_path = Path(ipa_path)
        self.bundle_id = bundle_id
        self.certificate_name = certificate_name
        self.provisioning_profile = Path(provisioning_profile)
        self.output_path = Path(output_path) if output_path else self.ipa_path.parent / f"resigned_{self.ipa_path.name}"
        
        # 工作目录
        self.work_dir = Path("/tmp/ipa_resign")
        self.payload_dir = self.work_dir / "Payload"
        
        # 验证环境
        self._verify_environment()
    
    def _verify_environment(self):
        """验证必要工具和环境"""
        required_tools = ['codesign', 'security', 'zip', 'unzip']
        for tool in required_tools:
            if not shutil.which(tool):
                raise Exception(f"必要工具未安装: {tool}")
        
        if not self.ipa_path.exists():
            raise Exception(f"IPA文件不存在: {self.ipa_path}")
        
        if not self.provisioning_profile.exists():
            raise Exception(f"描述文件不存在: {self.provisioning_profile}")
        
        # 验证证书
        try:
            result = subprocess.run([
                'security', 'find-identity', '-p', 'codesigning', '-v'
            ], capture_output=True, text=True, check=True)
            
            if self.certificate_name not in result.stdout:
                print("可用证书:")
                print(result.stdout)
                raise Exception(f"未找到证书: {self.certificate_name}")
        except subprocess.CalledProcessError as e:
            raise Exception(f"证书验证失败: {e}")
    
    def _run_command(self, command, description=""):
        """执行命令行工具"""
        if description:
            print(f"🔧 {description}...")
        
        try:
            result = subprocess.run(command, shell=True, capture_output=True, text=True, check=True)
            return result
        except subprocess.CalledProcessError as e:
            print(f"❌ 命令执行失败: {command}")
            print(f"错误输出: {e.stderr}")
            raise
    
    def _extract_ipa(self):
        """解压IPA文件"""
        if self.work_dir.exists():
            shutil.rmtree(self.work_dir)
        
        self.work_dir.mkdir(parents=True, exist_ok=True)
        
        self._run_command(
            f'unzip -q "{self.ipa_path}" -d "{self.work_dir}"',
            "解压IPA文件"
        )
        
        # 查找.app目录
        app_dirs = list(self.payload_dir.glob("*.app"))
        if not app_dirs:
            raise Exception("未找到.app目录")
        
        self.app_dir = app_dirs[0]
        self.app_name = self.app_dir.name
        print(f"📱 应用名称: {self.app_name}")
    
    def _read_info_plist(self):
        """读取Info.plist文件"""
        info_plist_path = self.app_dir / "Info.plist"
        
        # 可能需要进行格式转换
        try:
            with open(info_plist_path, 'rb') as f:
                # 尝试读取为二进制plist
                self.info_plist = plistlib.load(f)
        except:
            # 尝试使用plutil转换
            self._run_command(
                f'plutil -convert xml1 "{info_plist_path}"',
                "转换Info.plist格式"
            )
            with open(info_plist_path, 'rb') as f:
                self.info_plist = plistlib.load(f)
        
        return self.info_plist
    
    def _modify_info_plist(self):
        """修改Info.plist文件"""
        info_plist = self._read_info_plist()
        
        print(f"📝 原Bundle ID: {info_plist.get('CFBundleIdentifier', '未找到')}")
        info_plist['CFBundleIdentifier'] = self.bundle_id
        print(f"📝 新Bundle ID: {self.bundle_id}")
        
        # 写入修改后的plist
        with open(self.app_dir / "Info.plist", 'wb') as f:
            plistlib.dump(info_plist, f)
    
    def _remove_old_signature(self):
        """移除旧签名"""
        signature_dir = self.app_dir / "_CodeSignature"
        old_profile = self.app_dir / "embedded.mobileprovision"
        
        if signature_dir.exists():
            shutil.rmtree(signature_dir)
            print("🗑️  移除旧签名文件")
        
        if old_profile.exists():
            old_profile.unlink()
            print("🗑️  移除旧描述文件")
    
    def _copy_provisioning_profile(self):
        """复制新的描述文件"""
        shutil.copy2(self.provisioning_profile, self.app_dir / "embedded.mobileprovision")
        print("📄 复制新的描述文件")
    
    def _resign_frameworks(self):
        """重签名Framework"""
        frameworks_dir = self.app_dir / "Frameworks"
        
        if frameworks_dir.exists():
            print("🔨 开始重签名Frameworks...")
            for framework in frameworks_dir.glob("*.framework"):
                print(f"  正在签名: {framework.name}")
                self._run_command(
                    f'codesign -f -s "{self.certificate_name}" "{framework}"',
                    f"签名 {framework.name}"
                )
    
    def _resign_plugins(self):
        """重签名插件"""
        plugins_dir = self.app_dir / "PlugIns"
        
        if plugins_dir.exists():
            print("🔨 开始重签名PlugIns...")
            for plugin in plugins_dir.glob("*.appex"):
                print(f"  正在签名: {plugin.name}")
                self._run_command(
                    f'codesign -f -s "{self.certificate_name}" "{plugin}"',
                    f"签名 {plugin.name}"
                )
    
    def _resign_main_app(self):
        """重签名主应用"""
        print("🔨 开始重签名主应用...")
        self._run_command(
            f'codesign -f -s "{self.certificate_name}" --entitlements - "{self.app_dir}"',
            "签名主应用"
        )
    
    def _repack_ipa(self):
        """重新打包为IPA"""
        if self.output_path.exists():
            self.output_path.unlink()
        
        # 切换到工作目录上级，确保路径正确
        cwd = os.getcwd()
        os.chdir(self.work_dir)
        
        try:
            self._run_command(
                f'zip -qr "{self.output_path}" Payload/',
                "重新打包为IPA"
            )
        finally:
            os.chdir(cwd)
    
    def _verify_signature(self):
        """验证签名"""
        print("🔍 验证签名...")
        
        # 验证主应用签名
        result = self._run_command(
            f'codesign -dv "{self.app_dir}"',
            "验证应用签名"
        )
        print("✅ 应用签名验证通过")
        
        # 使用spctl验证
        result = self._run_command(
            f'spctl -a -v "{self.app_dir}" 2>/dev/null || true',
            "系统验证"
        )
        if "accepted" in result.stdout:
            print("✅ 系统验证通过")
        else:
            print("⚠️  系统验证未通过，但应用可能仍可运行")
    
    def resign(self):
        """执行重签名流程"""
        print(f"🚀 开始重签名流程...")
        print(f"📦 输入文件: {self.ipa_path}")
        print(f"🎯 输出文件: {self.output_path}")
        print(f"📛 证书: {self.certificate_name}")
        print(f"🆔 Bundle ID: {self.bundle_id}")
        print("-" * 50)
        
        try:
            # 执行重签名步骤
            self._extract_ipa()
            self._remove_old_signature()
            self._modify_info_plist()
            self._copy_provisioning_profile()
            self._resign_frameworks()
            self._resign_plugins()
            self._resign_main_app()
            self._verify_signature()
            self._repack_ipa()
            
            print("-" * 50)
            print(f"✅ 重签名完成!")
            print(f"📁 输出文件: {self.output_path}")
            
            # 清理临时文件
            if self.work_dir.exists():
                shutil.rmtree(self.work_dir)
                
            return True
            
        except Exception as e:
            print(f"❌ 重签名失败: {e}")
            # 清理临时文件
            if self.work_dir.exists():
                shutil.rmtree(self.work_dir)
            return False

def list_available_certificates():
    """列出可用的代码签名证书"""
    print("🔐 可用的代码签名证书:")
    try:
        result = subprocess.run([
            'security', 'find-identity', '-p', 'codesigning', '-v'
        ], capture_output=True, text=True, check=True)
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print("无法获取证书列表")

def main():
    parser = argparse.ArgumentParser(description='IPA重签名工具')
    parser.add_argument('--ipa', required=True, help='输入的IPA文件路径')
    parser.add_argument('--bundle-id', required=True, help='新的Bundle Identifier')
    parser.add_argument('--certificate', required=True, help='代码签名证书名称')
    parser.add_argument('--profile', required=True, help='描述文件路径(.mobileprovision)')
    parser.add_argument('--output', help='输出IPA文件路径')
    parser.add_argument('--list-certificates', action='store_true', help='列出可用证书')
    
    args = parser.parse_args()
    
    if args.list_certificates:
        list_available_certificates()
        return
    
    # 验证参数
    if not all([args.ipa, args.bundle_id, args.certificate, args.profile]):
        parser.print_help()
        return
    
    # 执行重签名
    resigner = IPAResigner(
        ipa_path=args.ipa,
        bundle_id=args.bundle_id,
        certificate_name=args.certificate,
        provisioning_profile=args.profile,
        output_path=args.output
    )
    
    success = resigner.resign()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
