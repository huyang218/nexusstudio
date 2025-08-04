#!/usr/bin/env python3
"""
License Checker
用于在软件启动时检查授权状态
"""

import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from modules.license_module import license_manager

def check_license_on_startup():
    """在软件启动时检查授权状态"""
    print("=== My Tools Assistant 授权检查 ===")
    
    try:
        # 检查授权状态
        status = license_manager.check_license_validity()
        
        if not status['valid']:
            print("❌ 授权检查失败")
            print(f"错误信息: {status['message']}")
            print("\n请按照以下步骤激活授权:")
            print("1. 获取机器码")
            print("2. 联系管理员获取授权码")
            print("3. 在软件中激活授权")
            
            # 获取机器码
            machine_code = license_manager.generate_machine_code()
            print(f"\n您的机器码: {machine_code}")
            
            return False
        
        # 授权有效
        license_info = status['license_info']
        print("✅ 授权检查通过")
        print(f"授权类型: {license_info['type']}")
        print(f"到期时间: {license_info['expire_date']}")
        print(f"剩余天数: {status['days_remaining']}天")
        
        # 显示功能列表
        features = eval(license_info['features'])
        print(f"授权功能: {', '.join(features)}")
        
        return True
        
    except Exception as e:
        print(f"❌ 授权检查异常: {e}")
        return False

def get_machine_code():
    """获取机器码"""
    try:
        machine_code = license_manager.generate_machine_code()
        print(f"机器码: {machine_code}")
        return machine_code
    except Exception as e:
        print(f"获取机器码失败: {e}")
        return None

def main():
    """主函数"""
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "check":
            success = check_license_on_startup()
            sys.exit(0 if success else 1)
        elif command == "machine-code":
            get_machine_code()
            sys.exit(0)
        else:
            print("用法:")
            print("  python license_checker.py check      # 检查授权状态")
            print("  python license_checker.py machine-code # 获取机器码")
            sys.exit(1)
    else:
        # 默认检查授权
        success = check_license_on_startup()
        sys.exit(0 if success else 1)

if __name__ == '__main__':
    main() 