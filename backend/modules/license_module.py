import sqlite3
import hashlib
import json
import uuid
import platform
import time
import base64
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from typing import Dict, Any, Optional, List
import logging

@dataclass
class LicenseInfo:
    id: str
    license_key: str
    machine_code: str
    type: str  # trial, basic, pro, enterprise
    expire_date: str
    features: str  # JSON格式存储功能列表
    created_at: str
    updated_at: str
    is_active: bool = True

@dataclass
class LicenseHistory:
    id: str
    license_id: str
    action: str  # activate, deactivate, renew, expire
    timestamp: str
    details: str

class LicenseManager:
    def __init__(self, db_path: str = "api_data.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建License信息表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS licenses (
                id TEXT PRIMARY KEY,
                license_key TEXT UNIQUE NOT NULL,
                machine_code TEXT NOT NULL,
                type TEXT NOT NULL,
                expire_date TEXT NOT NULL,
                features TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                is_active BOOLEAN DEFAULT TRUE
            )
        ''')
        
        # 创建License历史记录表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS license_history (
                id TEXT PRIMARY KEY,
                license_id TEXT NOT NULL,
                action TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                details TEXT,
                FOREIGN KEY (license_id) REFERENCES licenses (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def generate_machine_code(self) -> str:
        """生成机器码"""
        # 获取系统信息
        system_info = {
            'platform': platform.system(),
            'platform_version': platform.version(),
            'machine': platform.machine(),
            'processor': platform.processor(),
            'node': platform.node()
        }
        
        # 生成唯一标识
        machine_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, str(system_info)))
        
        # 格式化为可读的机器码
        machine_code = f"MACHINE-{machine_id[:8].upper()}-{machine_id[8:12].upper()}-{machine_id[12:16].upper()}"
        return machine_code
    
    def generate_license_key(self, machine_code: str, license_type: str, days: int = 365) -> str:
        """生成授权码"""
        # 创建授权信息
        license_data = {
            'machine_code': machine_code,
            'type': license_type,
            'expire_date': (datetime.now() + timedelta(days=days)).isoformat(),
            'features': self._get_features_by_type(license_type),
            'created_at': datetime.now().isoformat()
        }
        
        # 生成授权码
        data_str = json.dumps(license_data, sort_keys=True)
        hash_obj = hashlib.sha256(data_str.encode())
        license_hash = base64.urlsafe_b64encode(hash_obj.digest()[:16]).decode()
        
        # 格式化为可读的授权码
        license_key = f"LICENSE-{license_type.upper()}-{license_hash[:8]}-{license_hash[8:16]}"
        return license_key
    
    def _get_features_by_type(self, license_type: str) -> str:
        """根据授权类型获取功能列表"""
        features_map = {
            'trial': ['basic_api', 'basic_scripts'],
            'basic': ['basic_api', 'basic_scripts', 'basic_rpa'],
            'pro': ['basic_api', 'basic_scripts', 'basic_rpa', 'advanced_rpa', 'scheduling'],
            'enterprise': ['basic_api', 'basic_scripts', 'basic_rpa', 'advanced_rpa', 'scheduling', 'multi_user', 'api_analytics']
        }
        return json.dumps(features_map.get(license_type, []))
    
    def create_license(self, machine_code: str, license_type: str, days: int = 365) -> LicenseInfo:
        """创建新的授权"""
        license_key = self.generate_license_key(machine_code, license_type, days)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        license_id = str(uuid.uuid4())
        current_time = datetime.now().isoformat()
        expire_date = (datetime.now() + timedelta(days=days)).isoformat()
        features = self._get_features_by_type(license_type)
        
        cursor.execute('''
            INSERT INTO licenses (id, license_key, machine_code, type, expire_date, features, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (license_id, license_key, machine_code, license_type, expire_date, features, current_time, current_time))
        
        # 添加历史记录
        history_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO license_history (id, license_id, action, timestamp, details)
            VALUES (?, ?, ?, ?, ?)
        ''', (history_id, license_id, 'create', current_time, f'创建{license_type}类型授权，有效期{days}天'))
        
        conn.commit()
        conn.close()
        
        return LicenseInfo(
            id=license_id,
            license_key=license_key,
            machine_code=machine_code,
            type=license_type,
            expire_date=expire_date,
            features=features,
            created_at=current_time,
            updated_at=current_time
        )
    
    def activate_license(self, license_key: str, machine_code: str) -> Optional[LicenseInfo]:
        """激活授权"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 查找授权
        cursor.execute('SELECT * FROM licenses WHERE license_key = ?', (license_key,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return None
        
        # 检查机器码是否匹配
        if row[2] != machine_code:
            conn.close()
            return None
        
        # 检查是否过期
        expire_date = datetime.fromisoformat(row[4])
        if expire_date < datetime.now():
            conn.close()
            return None
        
        # 更新激活状态
        current_time = datetime.now().isoformat()
        cursor.execute('''
            UPDATE licenses SET is_active = TRUE, updated_at = ? WHERE id = ?
        ''', (current_time, row[0]))
        
        # 添加历史记录
        history_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO license_history (id, license_id, action, timestamp, details)
            VALUES (?, ?, ?, ?, ?)
        ''', (history_id, row[0], 'activate', current_time, '授权激活成功'))
        
        conn.commit()
        conn.close()
        
        return LicenseInfo(
            id=row[0],
            license_key=row[1],
            machine_code=row[2],
            type=row[3],
            expire_date=row[4],
            features=row[5],
            created_at=row[6],
            updated_at=current_time,
            is_active=True
        )
    
    def get_license_info(self, license_key: str = None) -> Optional[LicenseInfo]:
        """获取授权信息"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if license_key:
            cursor.execute('SELECT * FROM licenses WHERE license_key = ?', (license_key,))
        else:
            cursor.execute('SELECT * FROM licenses WHERE is_active = TRUE ORDER BY created_at DESC LIMIT 1')
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return LicenseInfo(
            id=row[0],
            license_key=row[1],
            machine_code=row[2],
            type=row[3],
            expire_date=row[4],
            features=row[5],
            created_at=row[6],
            updated_at=row[7],
            is_active=bool(row[8])
        )
    
    def check_license_validity(self) -> Dict[str, Any]:
        """检查授权有效性"""
        license_info = self.get_license_info()
        
        if not license_info:
            return {
                'valid': False,
                'message': '未找到有效授权',
                'license_info': None
            }
        
        # 检查是否过期
        expire_date = datetime.fromisoformat(license_info.expire_date)
        is_expired = expire_date < datetime.now()
        
        # 计算剩余天数
        days_remaining = (expire_date - datetime.now()).days if not is_expired else 0
        
        return {
            'valid': license_info.is_active and not is_expired,
            'message': '授权有效' if license_info.is_active and not is_expired else '授权已过期',
            'license_info': asdict(license_info),
            'days_remaining': days_remaining,
            'is_expired': is_expired
        }
    
    def get_license_history(self, limit: int = 50) -> List[LicenseHistory]:
        """获取授权历史记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, license_id, action, timestamp, details
            FROM license_history 
            ORDER BY timestamp DESC 
            LIMIT ?
        ''', (limit,))
        
        results = []
        for row in cursor.fetchall():
            results.append(LicenseHistory(
                id=row[0],
                license_id=row[1],
                action=row[2],
                timestamp=row[3],
                details=row[4]
            ))
        
        conn.close()
        return results
    
    def deactivate_license(self, license_key: str) -> bool:
        """停用授权"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT id FROM licenses WHERE license_key = ?', (license_key,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return False
        
        current_time = datetime.now().isoformat()
        cursor.execute('''
            UPDATE licenses SET is_active = FALSE, updated_at = ? WHERE id = ?
        ''', (current_time, row[0]))
        
        # 添加历史记录
        history_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO license_history (id, license_id, action, timestamp, details)
            VALUES (?, ?, ?, ?, ?)
        ''', (history_id, row[0], 'deactivate', current_time, '授权已停用'))
        
        conn.commit()
        conn.close()
        return True
    
    def renew_license(self, license_key: str, days: int) -> Optional[LicenseInfo]:
        """续期授权"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM licenses WHERE license_key = ?', (license_key,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return None
        
        # 计算新的到期时间
        current_expire = datetime.fromisoformat(row[4])
        new_expire = current_expire + timedelta(days=days)
        
        current_time = datetime.now().isoformat()
        cursor.execute('''
            UPDATE licenses SET expire_date = ?, updated_at = ? WHERE id = ?
        ''', (new_expire.isoformat(), current_time, row[0]))
        
        # 添加历史记录
        history_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO license_history (id, license_id, action, timestamp, details)
            VALUES (?, ?, ?, ?, ?)
        ''', (history_id, row[0], 'renew', current_time, f'授权续期{days}天'))
        
        conn.commit()
        conn.close()
        
        return LicenseInfo(
            id=row[0],
            license_key=row[1],
            machine_code=row[2],
            type=row[3],
            expire_date=new_expire.isoformat(),
            features=row[5],
            created_at=row[6],
            updated_at=current_time,
            is_active=bool(row[8])
        )

# 创建全局实例
license_manager = LicenseManager() 