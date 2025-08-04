import json
import requests
import time
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from datetime import datetime
import os
import sqlite3
from pathlib import Path

@dataclass
class ApiKey:
    id: str
    name: str
    type: str  # api_key, secret, token, bearer
    key: str
    secret: Optional[str] = None
    token: Optional[str] = None
    description: str = ""
    status: bool = True
    created_at: str = ""
    updated_at: str = ""

@dataclass
class ApiConfig:
    id: str
    name: str
    url: str
    method: str
    key_id: Optional[str] = None
    headers: List[Dict[str, str]] = None
    params: List[Dict[str, str]] = None
    body: str = ""
    timeout: int = 30
    status: bool = True
    created_at: str = ""
    updated_at: str = ""

@dataclass
class ApiTestResult:
    status_code: int
    duration: float
    headers: Dict[str, str]
    data: Any
    error: Optional[str] = None

class ApiManager:
    def __init__(self, db_path: str = "api_data.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建API密钥表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS api_keys (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                type TEXT NOT NULL,
                key TEXT NOT NULL,
                secret TEXT,
                token TEXT,
                description TEXT,
                status BOOLEAN DEFAULT 1,
                created_at TEXT,
                updated_at TEXT
            )
        ''')
        
        # 创建API配置表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS api_configs (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                url TEXT NOT NULL,
                method TEXT NOT NULL,
                key_id TEXT,
                headers TEXT,
                params TEXT,
                body TEXT,
                timeout INTEGER DEFAULT 30,
                status BOOLEAN DEFAULT 1,
                created_at TEXT,
                updated_at TEXT,
                FOREIGN KEY (key_id) REFERENCES api_keys (id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def _get_timestamp(self) -> str:
        """获取当前时间戳"""
        return datetime.now().isoformat()
    
    # API密钥管理方法
    def create_api_key(self, key_data: Dict[str, Any]) -> ApiKey:
        """创建API密钥"""
        key_id = str(int(time.time() * 1000))
        timestamp = self._get_timestamp()
        
        api_key = ApiKey(
            id=key_id,
            name=key_data['name'],
            type=key_data['type'],
            key=key_data['key'],
            secret=key_data.get('secret'),
            token=key_data.get('token'),
            description=key_data.get('description', ''),
            status=key_data.get('status', True),
            created_at=timestamp,
            updated_at=timestamp
        )
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO api_keys 
            (id, name, type, key, secret, token, description, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            api_key.id, api_key.name, api_key.type, api_key.key,
            api_key.secret, api_key.token, api_key.description,
            api_key.status, api_key.created_at, api_key.updated_at
        ))
        conn.commit()
        conn.close()
        
        return api_key
    
    def get_api_keys(self) -> List[ApiKey]:
        """获取所有API密钥"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM api_keys ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()
        
        keys = []
        for row in rows:
            key = ApiKey(
                id=row[0], name=row[1], type=row[2], key=row[3],
                secret=row[4], token=row[5], description=row[6],
                status=bool(row[7]), created_at=row[8], updated_at=row[9]
            )
            keys.append(key)
        
        return keys
    
    def get_api_key(self, key_id: str) -> Optional[ApiKey]:
        """根据ID获取API密钥"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM api_keys WHERE id = ?', (key_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return ApiKey(
                id=row[0], name=row[1], type=row[2], key=row[3],
                secret=row[4], token=row[5], description=row[6],
                status=bool(row[7]), created_at=row[8], updated_at=row[9]
            )
        return None
    
    def update_api_key(self, key_id: str, key_data: Dict[str, Any]) -> Optional[ApiKey]:
        """更新API密钥"""
        timestamp = self._get_timestamp()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE api_keys SET
            name = ?, type = ?, key = ?, secret = ?, token = ?,
            description = ?, status = ?, updated_at = ?
            WHERE id = ?
        ''', (
            key_data['name'], key_data['type'], key_data['key'],
            key_data.get('secret'), key_data.get('token'),
            key_data.get('description', ''), key_data.get('status', True),
            timestamp, key_id
        ))
        conn.commit()
        conn.close()
        
        return self.get_api_key(key_id)
    
    def delete_api_key(self, key_id: str) -> bool:
        """删除API密钥"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM api_keys WHERE id = ?', (key_id,))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return affected > 0
    
    # API配置管理方法
    def create_api_config(self, config_data: Dict[str, Any]) -> ApiConfig:
        """创建API配置"""
        config_id = str(int(time.time() * 1000))
        timestamp = self._get_timestamp()
        
        api_config = ApiConfig(
            id=config_id,
            name=config_data['name'],
            url=config_data['url'],
            method=config_data['method'],
            key_id=config_data.get('key_id'),
            headers=config_data.get('headers', []),
            params=config_data.get('params', []),
            body=config_data.get('body', ''),
            timeout=config_data.get('timeout', 30),
            status=config_data.get('status', True),
            created_at=timestamp,
            updated_at=timestamp
        )
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO api_configs 
            (id, name, url, method, key_id, headers, params, body, timeout, status, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            api_config.id, api_config.name, api_config.url, api_config.method,
            api_config.key_id, json.dumps(api_config.headers), json.dumps(api_config.params),
            api_config.body, api_config.timeout, api_config.status,
            api_config.created_at, api_config.updated_at
        ))
        conn.commit()
        conn.close()
        
        return api_config
    
    def get_api_configs(self) -> List[ApiConfig]:
        """获取所有API配置"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM api_configs ORDER BY created_at DESC')
        rows = cursor.fetchall()
        conn.close()
        
        configs = []
        for row in rows:
            config = ApiConfig(
                id=row[0], name=row[1], url=row[2], method=row[3],
                key_id=row[4], headers=json.loads(row[5]) if row[5] else [],
                params=json.loads(row[6]) if row[6] else [],
                body=row[7], timeout=row[8], status=bool(row[9]),
                created_at=row[10], updated_at=row[11]
            )
            configs.append(config)
        
        return configs
    
    def get_api_config(self, config_id: str) -> Optional[ApiConfig]:
        """根据ID获取API配置"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM api_configs WHERE id = ?', (config_id,))
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return ApiConfig(
                id=row[0], name=row[1], url=row[2], method=row[3],
                key_id=row[4], headers=json.loads(row[5]) if row[5] else [],
                params=json.loads(row[6]) if row[6] else [],
                body=row[7], timeout=row[8], status=bool(row[9]),
                created_at=row[10], updated_at=row[11]
            )
        return None
    
    def update_api_config(self, config_id: str, config_data: Dict[str, Any]) -> Optional[ApiConfig]:
        """更新API配置"""
        timestamp = self._get_timestamp()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE api_configs SET
            name = ?, url = ?, method = ?, key_id = ?, headers = ?,
            params = ?, body = ?, timeout = ?, status = ?, updated_at = ?
            WHERE id = ?
        ''', (
            config_data['name'], config_data['url'], config_data['method'],
            config_data.get('key_id'), json.dumps(config_data.get('headers', [])),
            json.dumps(config_data.get('params', [])), config_data.get('body', ''),
            config_data.get('timeout', 30), config_data.get('status', True),
            timestamp, config_id
        ))
        conn.commit()
        conn.close()
        
        return self.get_api_config(config_id)
    
    def delete_api_config(self, config_id: str) -> bool:
        """删除API配置"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('DELETE FROM api_configs WHERE id = ?', (config_id,))
        affected = cursor.rowcount
        conn.commit()
        conn.close()
        
        return affected > 0
    
    # API测试方法
    def test_api(self, config_id: str) -> ApiTestResult:
        """测试API调用"""
        config = self.get_api_config(config_id)
        if not config:
            return ApiTestResult(
                status_code=0,
                duration=0,
                headers={},
                data=None,
                error="API配置不存在"
            )
        
        try:
            start_time = time.time()
            
            # 构建请求配置
            request_config = {
                'method': config.method,
                'timeout': config.timeout
            }
            
            # 添加请求头
            headers = {}
            if config.headers:
                for header in config.headers:
                    if header.get('key') and header.get('value'):
                        headers[header['key']] = header['value']
            
            # 添加认证信息
            if config.key_id:
                api_key = self.get_api_key(config.key_id)
                if api_key:
                    if api_key.type == 'api_key':
                        headers['X-API-Key'] = api_key.key
                    elif api_key.type == 'secret':
                        headers['X-API-Key'] = api_key.key
                        headers['X-API-Secret'] = api_key.secret
                    elif api_key.type == 'token':
                        headers['Authorization'] = f"Token {api_key.token}"
                    elif api_key.type == 'bearer':
                        headers['Authorization'] = f"Bearer {api_key.token}"
            
            request_config['headers'] = headers
            
            # 构建URL参数
            url = config.url
            if config.params:
                params = {}
                for param in config.params:
                    if param.get('key') and param.get('value'):
                        params[param['key']] = param['value']
                if params:
                    url += '?' + '&'.join([f"{k}={v}" for k, v in params.items()])
            
            # 添加请求体
            if config.method != 'GET' and config.body:
                try:
                    request_config['json'] = json.loads(config.body)
                except json.JSONDecodeError:
                    request_config['data'] = config.body
            
            # 发送请求
            response = requests.request(url=url, **request_config)
            end_time = time.time()
            
            # 解析响应数据
            try:
                response_data = response.json()
            except json.JSONDecodeError:
                response_data = response.text
            
            return ApiTestResult(
                status_code=response.status_code,
                duration=round((end_time - start_time) * 1000, 2),
                headers=dict(response.headers),
                data=response_data
            )
            
        except Exception as e:
            return ApiTestResult(
                status_code=0,
                duration=0,
                headers={},
                data=None,
                error=str(e)
            )

# 创建全局API管理器实例
api_manager = ApiManager() 