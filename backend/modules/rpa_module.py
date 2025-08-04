import sqlite3
import time
import json
import subprocess
import threading
import os
import tempfile
from datetime import datetime
from dataclasses import dataclass, asdict
from typing import Dict, Any, Optional, List
import schedule
import logging

@dataclass
class RpaProcess:
    id: str
    name: str
    description: str
    type: str  # web, desktop, data, file
    script: str
    status: str  # stopped, running, error
    scheduled: bool
    schedule_time: str  # HH:MM format
    created_at: str
    updated_at: str
    last_run: str = ''
    next_run: str = ''

@dataclass
class RpaLog:
    id: str
    process_id: str
    time: str
    level: str  # INFO, SUCCESS, ERROR, WARNING
    message: str
    details: str = ''

@dataclass
class RpaExecutionResult:
    success: bool
    output: str
    error: str = ''
    execution_time: int = 0
    logs: List[Dict] = None

@dataclass
class RpaExecutionHistory:
    id: str
    process_id: str
    execution_time: int
    success: bool
    output: str
    error: str
    started_at: str
    finished_at: str
    logs: str = ''  # JSON格式存储日志

class RpaManager:
    def __init__(self, db_path: str = "api_data.db"):
        self.db_path = db_path
        self.running_processes = {}  # 存储正在运行的进程
        self.init_database()
        self.setup_scheduler()
    
    def init_database(self):
        """初始化数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 创建RPA流程表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rpa_processes (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                type TEXT NOT NULL,
                script TEXT NOT NULL,
                status TEXT DEFAULT 'stopped',
                scheduled BOOLEAN DEFAULT FALSE,
                schedule_time TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                last_run TEXT,
                next_run TEXT
            )
        ''')
        
        # 创建RPA日志表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rpa_logs (
                id TEXT PRIMARY KEY,
                process_id TEXT NOT NULL,
                time TEXT NOT NULL,
                level TEXT NOT NULL,
                message TEXT NOT NULL,
                details TEXT,
                FOREIGN KEY (process_id) REFERENCES rpa_processes (id)
            )
        ''')
        
        # 创建RPA执行历史表
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS rpa_execution_history (
                id TEXT PRIMARY KEY,
                process_id TEXT NOT NULL,
                execution_time INTEGER NOT NULL,
                success BOOLEAN NOT NULL,
                output TEXT,
                error TEXT,
                started_at TEXT NOT NULL,
                finished_at TEXT NOT NULL,
                logs TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def setup_scheduler(self):
        """设置定时任务调度器"""
        def run_scheduled_processes():
            processes = self.get_scheduled_processes()
            for process in processes:
                if self.should_run_now(process):
                    self.execute_process(process.id)
        
        # 每分钟检查一次定时任务
        schedule.every().minute.do(run_scheduled_processes)
        
        # 启动调度器线程
        scheduler_thread = threading.Thread(target=self._run_scheduler, daemon=True)
        scheduler_thread.start()
    
    def _run_scheduler(self):
        """运行调度器"""
        while True:
            schedule.run_pending()
            time.sleep(60)
    
    def should_run_now(self, process: RpaProcess) -> bool:
        """检查流程是否应该现在运行"""
        if not process.scheduled or not process.schedule_time:
            return False
        
        now = datetime.now()
        schedule_time = datetime.strptime(process.schedule_time, "%H:%M").time()
        current_time = now.time()
        
        # 检查是否到了执行时间
        if current_time.hour == schedule_time.hour and current_time.minute == schedule_time.minute:
            # 检查是否已经运行过（避免重复运行）
            if process.last_run:
                last_run = datetime.fromisoformat(process.last_run)
                if (now - last_run).total_seconds() < 3600:  # 1小时内不重复运行
                    return False
            return True
        
        return False
    
    def get_rpa_processes(self) -> List[RpaProcess]:
        """获取所有RPA流程"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM rpa_processes ORDER BY created_at DESC')
        rows = cursor.fetchall()
        
        processes = []
        for row in rows:
            process = RpaProcess(
                id=row[0],
                name=row[1],
                description=row[2],
                type=row[3],
                script=row[4],
                status=row[5],
                scheduled=bool(row[6]),
                schedule_time=row[7] or '',
                created_at=row[8],
                updated_at=row[9],
                last_run=row[10] or '',
                next_run=row[11] or ''
            )
            processes.append(process)
        
        conn.close()
        return processes
    
    def get_rpa_process(self, process_id: str) -> Optional[RpaProcess]:
        """获取单个RPA流程"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM rpa_processes WHERE id = ?', (process_id,))
        row = cursor.fetchone()
        
        conn.close()
        
        if row:
            return RpaProcess(
                id=row[0],
                name=row[1],
                description=row[2],
                type=row[3],
                script=row[4],
                status=row[5],
                scheduled=bool(row[6]),
                schedule_time=row[7] or '',
                created_at=row[8],
                updated_at=row[9],
                last_run=row[10] or '',
                next_run=row[11] or ''
            )
        return None
    
    def create_rpa_process(self, data: Dict[str, Any]) -> RpaProcess:
        """创建RPA流程"""
        process_id = str(int(time.time() * 1000))
        now = datetime.now().isoformat()
        
        process = RpaProcess(
            id=process_id,
            name=data['name'],
            description=data.get('description', ''),
            type=data['type'],
            script=data['script'],
            status='stopped',
            scheduled=data.get('scheduled', False),
            schedule_time=data.get('schedule_time', ''),
            created_at=now,
            updated_at=now
        )
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO rpa_processes (id, name, description, type, script, status, scheduled, schedule_time, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            process.id, process.name, process.description, process.type, process.script,
            process.status, process.scheduled, process.schedule_time, process.created_at, process.updated_at
        ))
        
        conn.commit()
        conn.close()
        
        return process
    
    def update_rpa_process(self, process_id: str, data: Dict[str, Any]) -> Optional[RpaProcess]:
        """更新RPA流程"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        now = datetime.now().isoformat()
        
        cursor.execute('''
            UPDATE rpa_processes 
            SET name = ?, description = ?, type = ?, script = ?, scheduled = ?, schedule_time = ?, updated_at = ?
            WHERE id = ?
        ''', (
            data['name'], data.get('description', ''), data['type'], data['script'],
            data.get('scheduled', False), data.get('schedule_time', ''), now, process_id
        ))
        
        if cursor.rowcount > 0:
            conn.commit()
            conn.close()
            return self.get_rpa_process(process_id)
        
        conn.close()
        return None
    
    def delete_rpa_process(self, process_id: str) -> bool:
        """删除RPA流程"""
        # 先停止运行中的流程
        if process_id in self.running_processes:
            self.stop_process(process_id)
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 删除相关日志
        cursor.execute('DELETE FROM rpa_logs WHERE process_id = ?', (process_id,))
        
        # 删除流程
        cursor.execute('DELETE FROM rpa_processes WHERE id = ?', (process_id,))
        
        success = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return success
    
    def execute_process(self, process_id: str) -> RpaExecutionResult:
        """执行RPA流程"""
        process = self.get_rpa_process(process_id)
        if not process:
            return RpaExecutionResult(
                success=False,
                output='',
                error='流程不存在'
            )
        
        # 检查是否已经在运行
        if process_id in self.running_processes:
            return RpaExecutionResult(
                success=False,
                output='',
                error='流程正在运行中'
            )
        
        # 更新状态为运行中
        self._update_process_status(process_id, 'running')
        self.running_processes[process_id] = True
        
        start_time = time.time()
        started_at = datetime.now().isoformat()
        
        try:
            # 记录开始日志
            self.add_log(process_id, 'INFO', f'开始执行流程: {process.name}')
            
            # 根据类型执行不同的脚本
            if process.type == 'web':
                result = self._execute_web_script(process)
            elif process.type == 'browser':
                result = self._execute_browser_script(process)
            elif process.type == 'desktop':
                result = self._execute_desktop_script(process)
            elif process.type == 'data':
                result = self._execute_data_script(process)
            elif process.type == 'file':
                result = self._execute_file_script(process)
            else:
                result = RpaExecutionResult(
                    success=False,
                    output='',
                    error=f'不支持的流程类型: {process.type}'
                )
            
            execution_time = int((time.time() - start_time) * 1000)
            result.execution_time = execution_time
            
            # 记录执行结果
            if result.success:
                self.add_log(process_id, 'SUCCESS', f'流程执行成功，耗时: {execution_time}ms')
            else:
                self.add_log(process_id, 'ERROR', f'流程执行失败: {result.error}')
            
            # 更新最后运行时间
            self._update_last_run(process_id)
            
            # 保存执行历史记录
            finished_at = datetime.now().isoformat()
            self.save_execution_history(process_id, result, started_at, finished_at)
            
            return result
            
        except Exception as e:
            execution_time = int((time.time() - start_time) * 1000)
            self.add_log(process_id, 'ERROR', f'流程执行异常: {str(e)}')
            
            error_result = RpaExecutionResult(
                success=False,
                output='',
                error=str(e),
                execution_time=execution_time
            )
            
            # 保存错误执行历史记录
            finished_at = datetime.now().isoformat()
            self.save_execution_history(process_id, error_result, started_at, finished_at)
            
            return error_result
        finally:
            # 更新状态为已停止
            self._update_process_status(process_id, 'stopped')
            if process_id in self.running_processes:
                del self.running_processes[process_id]
    
    def stop_process(self, process_id: str) -> bool:
        """停止RPA流程"""
        if process_id not in self.running_processes:
            return False
        
        # 这里可以实现更复杂的停止逻辑，比如终止子进程
        # 目前简单地从运行列表中移除
        del self.running_processes[process_id]
        self._update_process_status(process_id, 'stopped')
        self.add_log(process_id, 'INFO', '流程已停止')
        
        return True
    
    def _execute_web_script(self, process: RpaProcess) -> RpaExecutionResult:
        """执行网页自动化脚本"""
        try:
            # 创建临时Python文件
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(process.script)
                temp_file = f.name
            
            # 执行脚本
            process = subprocess.Popen(
                ['python', temp_file],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            stdout, stderr = process.communicate()
            
            # 清理临时文件
            os.unlink(temp_file)
            
            return RpaExecutionResult(
                success=process.returncode == 0,
                output=stdout,
                error=stderr
            )
            
        except Exception as e:
            return RpaExecutionResult(
                success=False,
                output='',
                error=str(e)
            )
    
    def _execute_browser_script(self, process: RpaProcess) -> RpaExecutionResult:
        """执行浏览器自动化脚本"""
        try:
            # 创建临时Python文件
            with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                f.write(process.script)
                temp_file = f.name
            
            # 执行脚本
            process = subprocess.Popen(
                ['python', temp_file],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            
            stdout, stderr = process.communicate()
            
            # 清理临时文件
            os.unlink(temp_file)
            
            return RpaExecutionResult(
                success=process.returncode == 0,
                output=stdout,
                error=stderr
            )
            
        except Exception as e:
            return RpaExecutionResult(
                success=False,
                output='',
                error=str(e)
            )
    
    def _execute_desktop_script(self, process: RpaProcess) -> RpaExecutionResult:
        """执行桌面应用自动化脚本"""
        # 类似网页脚本的执行方式
        return self._execute_web_script(process)
    
    def _execute_data_script(self, process: RpaProcess) -> RpaExecutionResult:
        """执行数据处理脚本"""
        # 类似网页脚本的执行方式
        return self._execute_web_script(process)
    
    def _execute_file_script(self, process: RpaProcess) -> RpaExecutionResult:
        """执行文件操作脚本"""
        # 类似网页脚本的执行方式
        return self._execute_web_script(process)
    
    def get_scheduled_processes(self) -> List[RpaProcess]:
        """获取所有定时执行的流程"""
        processes = self.get_rpa_processes()
        return [p for p in processes if p.scheduled]
    
    def get_process_logs(self, process_id: str, limit: int = 100) -> List[RpaLog]:
        """获取流程执行日志"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM rpa_logs 
            WHERE process_id = ? 
            ORDER BY time DESC 
            LIMIT ?
        ''', (process_id, limit))
        
        rows = cursor.fetchall()
        
        logs = []
        for row in rows:
            log = RpaLog(
                id=row[0],
                process_id=row[1],
                time=row[2],
                level=row[3],
                message=row[4],
                details=row[5] or ''
            )
            logs.append(log)
        
        conn.close()
        return logs
    
    def add_log(self, process_id: str, level: str, message: str, details: str = ''):
        """添加日志"""
        log_id = str(int(time.time() * 1000))
        now = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO rpa_logs (id, process_id, time, level, message, details)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (log_id, process_id, now, level, message, details))
        
        conn.commit()
        conn.close()
    
    def _update_process_status(self, process_id: str, status: str):
        """更新流程状态"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('UPDATE rpa_processes SET status = ? WHERE id = ?', (status, process_id))
        conn.commit()
        conn.close()
    
    def _update_last_run(self, process_id: str):
        """更新最后运行时间"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        current_time = datetime.now().isoformat()
        cursor.execute(
            'UPDATE rpa_processes SET last_run = ? WHERE id = ?',
            (current_time, process_id)
        )
        conn.commit()
        conn.close()

    def save_execution_history(self, process_id: str, result: RpaExecutionResult, started_at: str, finished_at: str):
        """保存执行历史记录"""
        import uuid
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        history_id = str(uuid.uuid4())
        logs_json = json.dumps(result.logs) if result.logs else ''
        
        cursor.execute('''
            INSERT INTO rpa_execution_history 
            (id, process_id, execution_time, success, output, error, started_at, finished_at, logs)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            history_id, process_id, result.execution_time, result.success,
            result.output, result.error, started_at, finished_at, logs_json
        ))
        
        conn.commit()
        conn.close()
        return history_id

    def get_execution_history(self, process_id: str, limit: int = 50) -> List[RpaExecutionHistory]:
        """获取执行历史记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, process_id, execution_time, success, output, error, started_at, finished_at, logs
            FROM rpa_execution_history 
            WHERE process_id = ? 
            ORDER BY started_at DESC 
            LIMIT ?
        ''', (process_id, limit))
        
        results = []
        for row in cursor.fetchall():
            results.append(RpaExecutionHistory(
                id=row[0],
                process_id=row[1],
                execution_time=row[2],
                success=bool(row[3]),
                output=row[4] or '',
                error=row[5] or '',
                started_at=row[6],
                finished_at=row[7],
                logs=row[8] or ''
            ))
        
        conn.close()
        return results

    def get_execution_history_by_id(self, history_id: str) -> Optional[RpaExecutionHistory]:
        """根据ID获取执行历史记录"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, process_id, execution_time, success, output, error, started_at, finished_at, logs
            FROM rpa_execution_history 
            WHERE id = ?
        ''', (history_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return RpaExecutionHistory(
                id=row[0],
                process_id=row[1],
                execution_time=row[2],
                success=bool(row[3]),
                output=row[4] or '',
                error=row[5] or '',
                started_at=row[6],
                finished_at=row[7],
                logs=row[8] or ''
            )
        return None

# 创建全局实例
rpa_manager = RpaManager() 