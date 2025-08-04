import subprocess
import tempfile
import os
import time
import json
from dataclasses import dataclass, asdict
from typing import Optional, Dict, Any
import sqlite3
from datetime import datetime
import shutil

@dataclass
class Script:
    id: str
    name: str
    description: str
    language: str
    content: str
    working_dir: str
    args: str
    status: str
    created_at: str
    updated_at: str
    environment_config: str = ''  # 环境配置JSON字符串

@dataclass
class ExecutionResult:
    success: bool
    stdout: str
    stderr: str
    exit_code: int
    execution_time: int = 0
    error: Optional[str] = None

class ScriptManager:
    def __init__(self, db_path: str = "api_data.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """初始化数据库表"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS scripts (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                language TEXT NOT NULL,
                content TEXT NOT NULL,
                working_dir TEXT,
                args TEXT,
                status TEXT DEFAULT 'ready',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                environment_config TEXT DEFAULT ''
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def get_scripts(self) -> list[Script]:
        """获取所有脚本"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM scripts ORDER BY created_at DESC')
        rows = cursor.fetchall()
        
        scripts = []
        for row in rows:
            script = Script(
                id=row[0],
                name=row[1],
                description=row[2],
                language=row[3],
                content=row[4],
                working_dir=row[5] or '',
                args=row[6] or '',
                status=row[7],
                created_at=row[8],
                updated_at=row[9],
                environment_config=row[10] if len(row) > 10 else ''
            )
            scripts.append(script)
        
        conn.close()
        return scripts
    
    def get_script(self, script_id: str) -> Optional[Script]:
        """获取单个脚本"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM scripts WHERE id = ?', (script_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return Script(
                id=row[0],
                name=row[1],
                description=row[2],
                language=row[3],
                content=row[4],
                working_dir=row[5] or '',
                args=row[6] or '',
                status=row[7],
                created_at=row[8],
                updated_at=row[9],
                environment_config=row[10] if len(row) > 10 else ''
            )
        return None
    
    def create_script(self, data: Dict[str, Any]) -> Script:
        """创建脚本"""
        script_id = str(int(time.time() * 1000))
        now = datetime.now().isoformat()
        
        script = Script(
            id=script_id,
            name=data['name'],
            description=data.get('description', ''),
            language=data['language'],
            content=data['content'],
            working_dir=data.get('working_dir', ''),
            args=data.get('args', ''),
            status='ready',
            created_at=now,
            updated_at=now,
            environment_config=data.get('environment_config', '')
        )
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO scripts (id, name, description, language, content, working_dir, args, status, created_at, updated_at, environment_config)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            script.id, script.name, script.description, script.language, script.content,
            script.working_dir, script.args, script.status, script.created_at, script.updated_at, script.environment_config
        ))
        
        conn.commit()
        conn.close()
        
        return script
    
    def update_script(self, script_id: str, data: Dict[str, Any]) -> Optional[Script]:
        """更新脚本"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute('''
            UPDATE scripts 
            SET name = ?, description = ?, language = ?, content = ?, working_dir = ?, args = ?, environment_config = ?, updated_at = ?
            WHERE id = ?
        ''', (
            data['name'], data.get('description', ''), data['language'], data['content'],
            data.get('working_dir', ''), data.get('args', ''), data.get('environment_config', ''), now, script_id
        ))
        
        if cursor.rowcount > 0:
            conn.commit()
            conn.close()
            return self.get_script(script_id)
        
        conn.close()
        return None
    
    def delete_script(self, script_id: str) -> bool:
        """删除脚本"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM scripts WHERE id = ?', (script_id,))
        success = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return success
    
    def execute_script(self, script_id: str, text_args: str = '', files: list = None) -> ExecutionResult:
        """执行脚本"""
        script = self.get_script(script_id)
        if not script:
            return ExecutionResult(
                success=False,
                stdout='',
                stderr='',
                exit_code=-1,
                execution_time=0,
                error='脚本不存在'
            )
        
        # 更新脚本状态为执行中
        self._update_script_status(script_id, 'running')
        
        start_time = time.time()
        
        try:
            # 解析环境配置
            env_config = {}
            if script.environment_config:
                try:
                    env_config = json.loads(script.environment_config)
                except json.JSONDecodeError:
                    pass
            
            # 处理文件参数
            file_args = []
            if files:
                # 创建临时目录存放上传的文件
                temp_dir = tempfile.mkdtemp()
                for file_info in files:
                    file = file_info['file']
                    param_name = file_info['name']
                    if file and param_name:
                        # 保存文件到临时目录
                        file_path = os.path.join(temp_dir, file.filename)
                        file.save(file_path)
                        file_args.append(f"{param_name}={file_path}")
            
            # 合并所有参数
            all_args = []
            if script.args:
                all_args.extend(script.args.split())
            if text_args:
                all_args.extend(text_args.split())
            if file_args:
                all_args.extend(file_args)
            
            # 根据语言类型执行脚本
            if script.language == 'python':
                result = self._execute_python_script(script, env_config, all_args)
            elif script.language == 'javascript':
                result = self._execute_javascript_script(script, env_config, all_args)
            elif script.language == 'shell':
                result = self._execute_shell_script(script, all_args)
            elif script.language == 'batch':
                result = self._execute_batch_script(script, all_args)
            else:
                result = ExecutionResult(
                    success=False,
                    stdout='',
                    stderr='',
                    exit_code=-1,
                    execution_time=0,
                    error=f'不支持的语言类型: {script.language}'
                )
            
            execution_time = int((time.time() - start_time) * 1000)
            result.execution_time = execution_time
            
            # 更新脚本状态为就绪
            self._update_script_status(script_id, 'ready')
            
            # 清理临时文件
            if files and 'temp_dir' in locals():
                import shutil
                shutil.rmtree(temp_dir, ignore_errors=True)
            
            return result
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            self._update_script_status(script_id, 'ready')
            
            return ExecutionResult(
                success=False,
                stdout='',
                stderr='',
                exit_code=-1,
                execution_time=execution_time,
                error=str(e)
            )
    
    def _execute_python_script(self, script: Script, env_config: dict, args: list = None) -> ExecutionResult:
        """执行Python脚本"""
        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(script.content)
                temp_file = f.name
            
            # 设置工作目录
            working_dir = script.working_dir if script.working_dir else os.getcwd()
            
            # 检查是否需要设置环境
            python_cmd = ['python']
            if env_config.get('use_virtual_env', False):
                # 设置虚拟环境
                requirements = env_config.get('requirements', [])
                if environment_manager.setup_python_environment(script.id, requirements):
                    # 使用虚拟环境中的Python
                    env_path = environment_manager.get_environment_path(script.id)
                    if os.name == 'nt':  # Windows
                        python_cmd = [os.path.join(env_path, 'Scripts', 'python.exe')]
                    else:  # Unix/Linux/macOS
                        python_cmd = [os.path.join(env_path, 'bin', 'python')]
            
            # 准备参数
            cmd_args = [temp_file]
            if args:
                cmd_args.extend(args)
            
            # 执行脚本
            process = subprocess.Popen(
                python_cmd + cmd_args,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=working_dir,
                text=True
            )
            
            stdout, stderr = process.communicate()
            
            # 清理临时文件
            os.unlink(temp_file)
            
            return ExecutionResult(
                success=process.returncode == 0,
                stdout=stdout,
                stderr=stderr,
                exit_code=process.returncode
            )
            
        except Exception as e:
            return ExecutionResult(
                success=False,
                stdout='',
                stderr='',
                exit_code=-1,
                error=str(e)
            )
    
    def _execute_javascript_script(self, script: Script, env_config: dict, args: list = None) -> ExecutionResult:
        """执行JavaScript脚本"""
        try:
            # 设置工作目录
            working_dir = script.working_dir if script.working_dir else os.getcwd()
            
            # 检查是否需要设置环境
            if env_config.get('use_npm', False):
                # 设置Node.js环境
                packages = env_config.get('packages', [])
                if environment_manager.setup_nodejs_environment(script.id, packages):
                    # 使用环境目录作为工作目录
                    working_dir = environment_manager.get_environment_path(script.id)
            
            # 在环境目录中创建脚本文件
            script_filename = f"script_{script.id}.js"
            script_path = os.path.join(working_dir, script_filename)
            
            with open(script_path, 'w') as f:
                f.write(script.content)
            
            # 准备参数
            cmd_args = [script_filename]
            if args:
                cmd_args.extend(args)
            
            # 执行脚本
            process = subprocess.Popen(
                ['node'] + cmd_args,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=working_dir,
                text=True
            )
            
            stdout, stderr = process.communicate()
            
            # 清理脚本文件
            try:
                os.unlink(script_path)
            except:
                pass
            
            return ExecutionResult(
                success=process.returncode == 0,
                stdout=stdout,
                stderr=stderr,
                exit_code=process.returncode
            )
            
        except Exception as e:
            return ExecutionResult(
                success=False,
                stdout='',
                stderr='',
                exit_code=-1,
                error=str(e)
            )
    
    def _execute_shell_script(self, script: Script, args: list = None) -> ExecutionResult:
        """执行Shell脚本"""
        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(mode='w', suffix='.sh', delete=False) as f:
                f.write('#!/bin/bash\n' + script.content)
                temp_file = f.name
            
            # 设置执行权限
            os.chmod(temp_file, 0o755)
            
            # 设置工作目录
            working_dir = script.working_dir if script.working_dir else os.getcwd()
            
            # 准备参数
            cmd_args = [temp_file]
            if args:
                cmd_args.extend(args)
            
            # 执行脚本
            process = subprocess.Popen(
                cmd_args,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=working_dir,
                text=True
            )
            
            stdout, stderr = process.communicate()
            
            # 清理临时文件
            os.unlink(temp_file)
            
            return ExecutionResult(
                success=process.returncode == 0,
                stdout=stdout,
                stderr=stderr,
                exit_code=process.returncode
            )
            
        except Exception as e:
            return ExecutionResult(
                success=False,
                stdout='',
                stderr='',
                exit_code=-1,
                error=str(e)
            )
    
    def _execute_batch_script(self, script: Script, args: list = None) -> ExecutionResult:
        """执行Batch脚本"""
        try:
            # 创建临时文件
            with tempfile.NamedTemporaryFile(mode='w', suffix='.bat', delete=False) as f:
                f.write(script.content)
                temp_file = f.name
            
            # 设置工作目录
            working_dir = script.working_dir if script.working_dir else os.getcwd()
            
            # 准备参数
            cmd_args = [temp_file]
            if args:
                cmd_args.extend(args)
            
            # 执行脚本
            process = subprocess.Popen(
                cmd_args,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd=working_dir,
                text=True
            )
            
            stdout, stderr = process.communicate()
            
            # 清理临时文件
            os.unlink(temp_file)
            
            return ExecutionResult(
                success=process.returncode == 0,
                stdout=stdout,
                stderr=stderr,
                exit_code=process.returncode
            )
            
        except Exception as e:
            return ExecutionResult(
                success=False,
                stdout='',
                stderr='',
                exit_code=-1,
                error=str(e)
            )
    
    def _update_script_status(self, script_id: str, status: str):
        """更新脚本状态"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('UPDATE scripts SET status = ? WHERE id = ?', (status, script_id))
        conn.commit()
        conn.close()

class EnvironmentManager:
    """环境管理器，负责创建和管理虚拟环境"""
    
    def __init__(self, base_dir: str = "environments"):
        self.base_dir = base_dir
        os.makedirs(base_dir, exist_ok=True)
    
    def get_environment_path(self, script_id: str) -> str:
        """获取脚本的环境路径"""
        return os.path.join(self.base_dir, f"script_{script_id}")
    
    def setup_python_environment(self, script_id: str, requirements: list[str]) -> bool:
        """设置Python环境"""
        try:
            env_path = self.get_environment_path(script_id)
            
            # 创建虚拟环境
            if not os.path.exists(env_path):
                subprocess.run(['python', '-m', 'venv', env_path], check=True)
            
            # 获取Python解释器路径
            if os.name == 'nt':  # Windows
                python_path = os.path.join(env_path, 'Scripts', 'python.exe')
                pip_path = os.path.join(env_path, 'Scripts', 'pip.exe')
            else:  # Unix/Linux/macOS
                python_path = os.path.join(env_path, 'bin', 'python')
                pip_path = os.path.join(env_path, 'bin', 'pip')
            
            # 安装依赖包
            if requirements:
                for package in requirements:
                    subprocess.run([pip_path, 'install', package], check=True)
            
            return True
        except Exception as e:
            print(f"设置Python环境失败: {e}")
            return False
    
    def setup_nodejs_environment(self, script_id: str, packages: list[str]) -> bool:
        """设置Node.js环境"""
        try:
            env_path = self.get_environment_path(script_id)
            os.makedirs(env_path, exist_ok=True)
            
            # 创建package.json
            package_json = {
                "name": f"script-{script_id}",
                "version": "1.0.0",
                "description": "Script environment",
                "dependencies": {}
            }
            
            # 添加依赖包
            for package in packages:
                if '@' in package:  # 带版本的包
                    name, version = package.split('@', 1)
                    package_json["dependencies"][name] = version
                else:
                    package_json["dependencies"][package] = "latest"
            
            # 写入package.json
            with open(os.path.join(env_path, 'package.json'), 'w') as f:
                json.dump(package_json, f, indent=2)
            
            # 安装依赖
            if packages:
                subprocess.run(['npm', 'install'], cwd=env_path, check=True)
            
            return True
        except Exception as e:
            print(f"设置Node.js环境失败: {e}")
            return False
    
    def cleanup_environment(self, script_id: str):
        """清理环境"""
        try:
            env_path = self.get_environment_path(script_id)
            if os.path.exists(env_path):
                shutil.rmtree(env_path)
        except Exception as e:
            print(f"清理环境失败: {e}")

# 创建全局实例
script_manager = ScriptManager()
environment_manager = EnvironmentManager() 