#!/usr/bin/env python3
"""
License Generator Tool
用于生成My Tools Assistant的授权码
"""

import argparse
import json
import sys
import os
from datetime import datetime, timedelta

# 添加backend目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))
from modules.license_module import LicenseManager

def main():
    parser = argparse.ArgumentParser(description='My Tools Assistant License Generator')
    parser.add_argument('--type', '-t', choices=['trial', 'basic', 'pro', 'enterprise'], 
                       default='trial', help='授权类型')
    parser.add_argument('--days', '-d', type=int, default=30, help='有效期天数')
    parser.add_argument('--machine-code', '-m', help='机器码')
    parser.add_argument('--output', '-o', help='输出文件路径')
    parser.add_argument('--list', '-l', action='store_true', help='列出所有授权类型')
    
    args = parser.parse_args()
    
    if args.list:
        print_license_types()
        return
    
    if not args.machine_code:
        print("错误: 生成授权码需要提供机器码 (--machine-code)")
        sys.exit(1)
    
    # 创建License管理器
    license_mgr = LicenseManager("backend/api_data.db")
    
    try:
        # 生成授权
        license_info = license_mgr.create_license(
            machine_code=args.machine_code,
            license_type=args.type,
            days=args.days
        )
        
        # 输出结果
        result = {
            'license_key': license_info.license_key,
            'machine_code': license_info.machine_code,
            'type': license_info.type,
            'expire_date': license_info.expire_date,
            'features': json.loads(license_info.features),
            'created_at': license_info.created_at
        }
        
        if args.output:
            with open(args.output, 'w', encoding='utf-8') as f:
                json.dump(result, f, indent=2, ensure_ascii=False)
            print(f"授权信息已保存到: {args.output}")
        else:
            print("\n=== 授权生成成功 ===")
            print(f"授权码: {result['license_key']}")
            print(f"机器码: {result['machine_code']}")
            print(f"类型: {result['type']}")
            print(f"到期时间: {result['expire_date']}")
            print(f"功能: {', '.join(result['features'])}")
            print(f"创建时间: {result['created_at']}")
            
    except Exception as e:
        print(f"生成授权失败: {e}", file=sys.stderr)
        sys.exit(1)

def print_license_types():
    """打印授权类型说明"""
    print("=== My Tools Assistant 授权类型 ===")
    print()
    
    types_info = {
        'trial': {
            'name': '试用版',
            'duration': '7-30天',
            'features': ['基础API管理', '基础脚本执行'],
            'price': '免费'
        },
        'basic': {
            'name': '基础版',
            'duration': '1年',
            'features': ['基础API管理', '基础脚本执行', '基础RPA功能'],
            'price': '¥299/年'
        },
        'pro': {
            'name': '专业版',
            'duration': '1年',
            'features': ['基础API管理', '基础脚本执行', '基础RPA功能', '高级RPA功能', '定时任务'],
            'price': '¥599/年'
        },
        'enterprise': {
            'name': '企业版',
            'duration': '1年',
            'features': ['基础API管理', '基础脚本执行', '基础RPA功能', '高级RPA功能', '定时任务', '多用户支持', 'API分析'],
            'price': '¥1299/年'
        }
    }
    
    for license_type, info in types_info.items():
        print(f"类型: {license_type}")
        print(f"名称: {info['name']}")
        print(f"有效期: {info['duration']}")
        print(f"价格: {info['price']}")
        print(f"功能: {', '.join(info['features'])}")
        print("-" * 50)

if __name__ == '__main__':
    main() 