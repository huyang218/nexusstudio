from flask import Flask, request, jsonify
from flask_cors import CORS
from modules.api_module import api_manager, ApiKey, ApiConfig, ApiTestResult
from modules.scripts_module import script_manager, environment_manager, Script, ExecutionResult
from modules.rpa_module import rpa_manager, RpaProcess, RpaLog, RpaExecutionResult, RpaExecutionHistory
from modules.license_module import license_manager, LicenseInfo, LicenseHistory
import json
from dataclasses import asdict

app = Flask(__name__)
CORS(app)  # 启用CORS支持

# 不需要授权验证的路径
PUBLIC_PATHS = [
    '/',
    '/api/license/status',
    '/api/license/info',
    '/api/license/machine-code',
    '/api/license/activate',
    '/api/license/history'
]

def check_license_required():
    """检查是否需要授权验证"""
    path = request.path
    method = request.method
    
    # 公开路径不需要验证
    if path in PUBLIC_PATHS:
        return True
    
    # 检查授权状态
    try:
        status = license_manager.check_license_validity()
        if not status['valid']:
            return False
        
        # 检查功能权限
        if not check_feature_permission(path, status['license_info']):
            return False
            
        return True
    except Exception as e:
        print(f"授权检查异常: {e}")
        return False

def check_feature_permission(path: str, license_info: dict) -> bool:
    """检查功能权限"""
    if not license_info:
        return False
    
    features = json.loads(license_info.get('features', '[]'))
    license_type = license_info.get('type', '')
    
    # 功能权限映射
    feature_permissions = {
        # API管理功能
        '/api/keys': ['basic_api'],
        '/api/configs': ['basic_api'],
        '/api/test/': ['basic_api'],
        
        # 脚本管理功能
        '/api/scripts': ['basic_scripts'],
        '/api/scripts/': ['basic_scripts'],
        
        # RPA功能
        '/api/rpa/processes': ['basic_rpa'],
        '/api/rpa/processes/': ['basic_rpa'],
        
        # 高级RPA功能
        '/api/rpa/processes/': ['advanced_rpa'],  # 某些高级RPA功能需要advanced_rpa权限
        
        # 定时任务功能
        '/api/rpa/processes/': ['scheduling'],  # 定时任务需要scheduling权限
        
        # 多用户功能
        '/api/users': ['multi_user'],
        '/api/analytics': ['api_analytics']
    }
    
    # 检查路径权限
    for pattern, required_features in feature_permissions.items():
        if path.startswith(pattern):
            # 检查是否有足够的权限
            for feature in required_features:
                if feature not in features:
                    print(f"权限不足: 需要 {feature} 权限，当前授权类型 {license_type} 不支持")
                    return False
    
    return True

@app.before_request
def before_request():
    """请求前检查授权"""
    if not check_license_required():
        return jsonify({
            "success": False,
            "error": "授权验证失败，请先激活授权",
            "code": "LICENSE_REQUIRED"
        }), 403

@app.route('/')
def index():
    return jsonify({
        "message": "My Tools Assistant API",
        "version": "1.0.0",
        "modules": ["api", "rpa", "scripts", "license"]
    })

# API密钥管理路由
@app.route('/api/keys', methods=['GET'])
def get_api_keys():
    """获取所有API密钥"""
    try:
        keys = api_manager.get_api_keys()
        return jsonify({
            "success": True,
            "data": [asdict(key) for key in keys]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/keys', methods=['POST'])
def create_api_key():
    """创建API密钥"""
    try:
        data = request.get_json()
        key = api_manager.create_api_key(data)
        return jsonify({
            "success": True,
            "data": asdict(key)
        }), 201
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/keys/<key_id>', methods=['GET'])
def get_api_key(key_id):
    """获取单个API密钥"""
    try:
        key = api_manager.get_api_key(key_id)
        if key:
            return jsonify({
                "success": True,
                "data": asdict(key)
            })
        else:
            return jsonify({
                "success": False,
                "error": "API密钥不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/keys/<key_id>', methods=['PUT'])
def update_api_key(key_id):
    """更新API密钥"""
    try:
        data = request.get_json()
        key = api_manager.update_api_key(key_id, data)
        if key:
            return jsonify({
                "success": True,
                "data": asdict(key)
            })
        else:
            return jsonify({
                "success": False,
                "error": "API密钥不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/keys/<key_id>', methods=['DELETE'])
def delete_api_key(key_id):
    """删除API密钥"""
    try:
        success = api_manager.delete_api_key(key_id)
        if success:
            return jsonify({
                "success": True,
                "message": "删除成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "API密钥不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# API配置管理路由
@app.route('/api/configs', methods=['GET'])
def get_api_configs():
    """获取所有API配置"""
    try:
        configs = api_manager.get_api_configs()
        return jsonify({
            "success": True,
            "data": [asdict(config) for config in configs]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/configs', methods=['POST'])
def create_api_config():
    """创建API配置"""
    try:
        data = request.get_json()
        config = api_manager.create_api_config(data)
        return jsonify({
            "success": True,
            "data": asdict(config)
        }), 201
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/configs/<config_id>', methods=['GET'])
def get_api_config(config_id):
    """获取单个API配置"""
    try:
        config = api_manager.get_api_config(config_id)
        if config:
            return jsonify({
                "success": True,
                "data": asdict(config)
            })
        else:
            return jsonify({
                "success": False,
                "error": "API配置不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/configs/<config_id>', methods=['PUT'])
def update_api_config(config_id):
    """更新API配置"""
    try:
        data = request.get_json()
        config = api_manager.update_api_config(config_id, data)
        if config:
            return jsonify({
                "success": True,
                "data": asdict(config)
            })
        else:
            return jsonify({
                "success": False,
                "error": "API配置不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/configs/<config_id>', methods=['DELETE'])
def delete_api_config(config_id):
    """删除API配置"""
    try:
        success = api_manager.delete_api_config(config_id)
        if success:
            return jsonify({
                "success": True,
                "message": "删除成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "API配置不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# API测试路由
@app.route('/api/test/<config_id>', methods=['POST'])
def test_api(config_id):
    """测试API调用"""
    try:
        result = api_manager.test_api(config_id)
        return jsonify({
            "success": True,
            "data": {
                "status_code": result.status_code,
                "duration": result.duration,
                "headers": result.headers,
                "data": result.data,
                "error": result.error
            }
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# 脚本管理路由
@app.route('/api/scripts', methods=['GET'])
def get_scripts():
    """获取所有脚本"""
    try:
        scripts = script_manager.get_scripts()
        return jsonify({
            "success": True,
            "data": [asdict(script) for script in scripts]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/scripts', methods=['POST'])
def create_script():
    """创建脚本"""
    try:
        data = request.get_json()
        script = script_manager.create_script(data)
        return jsonify({
            "success": True,
            "data": asdict(script)
        }), 201
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/scripts/<script_id>', methods=['GET'])
def get_script(script_id):
    """获取单个脚本"""
    try:
        script = script_manager.get_script(script_id)
        if script:
            return jsonify({
                "success": True,
                "data": asdict(script)
            })
        else:
            return jsonify({
                "success": False,
                "error": "脚本不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/scripts/<script_id>', methods=['PUT'])
def update_script(script_id):
    """更新脚本"""
    try:
        data = request.get_json()
        script = script_manager.update_script(script_id, data)
        if script:
            return jsonify({
                "success": True,
                "data": asdict(script)
            })
        else:
            return jsonify({
                "success": False,
                "error": "脚本不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/scripts/<script_id>', methods=['DELETE'])
def delete_script(script_id):
    """删除脚本"""
    try:
        success = script_manager.delete_script(script_id)
        if success:
            return jsonify({
                "success": True,
                "message": "删除成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "脚本不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/scripts/<script_id>/execute', methods=['POST'])
def execute_script(script_id):
    """执行脚本"""
    try:
        # 获取文本参数
        text_args = request.form.get('text_args', '')
        
        # 获取文件参数
        files = []
        file_index = 0
        while f'file_{file_index}' in request.files:
            file = request.files[f'file_{file_index}']
            file_name = request.form.get(f'file_name_{file_index}', '')
            if file and file_name:
                files.append({
                    'name': file_name,
                    'file': file
                })
            file_index += 1
        
        # 执行脚本，传递参数
        result = script_manager.execute_script(script_id, text_args=text_args, files=files)
        return jsonify({
            "success": True,
            "data": asdict(result)
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/scripts/<script_id>/environment', methods=['POST'])
def setup_environment(script_id):
    """设置脚本环境"""
    try:
        data = request.get_json()
        script = script_manager.get_script(script_id)
        if not script:
            return jsonify({
                "success": False,
                "error": "脚本不存在"
            }), 404
        
        success = False
        if script.language == 'python':
            requirements = data.get('requirements', [])
            success = environment_manager.setup_python_environment(script_id, requirements)
        elif script.language == 'javascript':
            packages = data.get('packages', [])
            success = environment_manager.setup_nodejs_environment(script_id, packages)
        else:
            return jsonify({
                "success": False,
                "error": "不支持的环境类型"
            }), 400
        
        if success:
            return jsonify({
                "success": True,
                "message": "环境设置成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "环境设置失败"
            }), 500
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/scripts/<script_id>/environment', methods=['DELETE'])
def cleanup_environment(script_id):
    """清理脚本环境"""
    try:
        environment_manager.cleanup_environment(script_id)
        return jsonify({
            "success": True,
            "message": "环境清理成功"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# RPA流程管理路由
@app.route('/api/rpa/processes', methods=['GET'])
def get_rpa_processes():
    """获取所有RPA流程"""
    try:
        processes = rpa_manager.get_rpa_processes()
        return jsonify({
            "success": True,
            "data": [asdict(process) for process in processes]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/rpa/processes', methods=['POST'])
def create_rpa_process():
    """创建RPA流程"""
    try:
        data = request.get_json()
        process = rpa_manager.create_rpa_process(data)
        return jsonify({
            "success": True,
            "data": asdict(process)
        }), 201
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/rpa/processes/<process_id>', methods=['GET'])
def get_rpa_process(process_id):
    """获取单个RPA流程"""
    try:
        process = rpa_manager.get_rpa_process(process_id)
        if process:
            return jsonify({
                "success": True,
                "data": asdict(process)
            })
        else:
            return jsonify({
                "success": False,
                "error": "RPA流程不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/rpa/processes/<process_id>', methods=['PUT'])
def update_rpa_process(process_id):
    """更新RPA流程"""
    try:
        data = request.get_json()
        process = rpa_manager.update_rpa_process(process_id, data)
        if process:
            return jsonify({
                "success": True,
                "data": asdict(process)
            })
        else:
            return jsonify({
                "success": False,
                "error": "RPA流程不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/rpa/processes/<process_id>', methods=['DELETE'])
def delete_rpa_process(process_id):
    """删除RPA流程"""
    try:
        success = rpa_manager.delete_rpa_process(process_id)
        if success:
            return jsonify({
                "success": True,
                "message": "删除成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "RPA流程不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/rpa/processes/<process_id>/execute', methods=['POST'])
def execute_rpa_process(process_id):
    """执行RPA流程"""
    try:
        result = rpa_manager.execute_process(process_id)
        return jsonify({
            "success": True,
            "data": asdict(result)
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/rpa/processes/<process_id>/stop', methods=['POST'])
def stop_rpa_process(process_id):
    """停止RPA流程"""
    try:
        success = rpa_manager.stop_process(process_id)
        if success:
            return jsonify({
                "success": True,
                "message": "流程已停止"
            })
        else:
            return jsonify({
                "success": False,
                "error": "流程未在运行"
            }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/rpa/processes/<process_id>/logs', methods=['GET'])
def get_rpa_logs(process_id):
    """获取RPA流程日志"""
    try:
        limit = request.args.get('limit', 100, type=int)
        logs = rpa_manager.get_process_logs(process_id, limit)
        return jsonify({
            "success": True,
            "data": [asdict(log) for log in logs]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/rpa/processes/<process_id>/history', methods=['GET'])
def get_rpa_execution_history(process_id):
    """获取RPA流程执行历史记录"""
    try:
        limit = request.args.get('limit', 50, type=int)
        history = rpa_manager.get_execution_history(process_id, limit)
        return jsonify({
            "success": True,
            "data": [asdict(record) for record in history]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/rpa/history/<history_id>', methods=['GET'])
def get_rpa_execution_record(history_id):
    """获取单个执行历史记录"""
    try:
        record = rpa_manager.get_execution_history_by_id(history_id)
        if record:
            return jsonify({
                "success": True,
                "data": asdict(record)
            })
        else:
            return jsonify({
                "success": False,
                "error": "执行记录不存在"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# License管理路由
@app.route('/api/license/status', methods=['GET'])
def get_license_status():
    """获取授权状态"""
    try:
        status = license_manager.check_license_validity()
        return jsonify({
            "success": True,
            "data": status
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/license/info', methods=['GET'])
def get_license_info():
    """获取授权信息"""
    try:
        license_info = license_manager.get_license_info()
        if license_info:
            return jsonify({
                "success": True,
                "data": asdict(license_info)
            })
        else:
            return jsonify({
                "success": False,
                "error": "未找到授权信息"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/license/machine-code', methods=['GET'])
def get_machine_code():
    """获取机器码"""
    try:
        machine_code = license_manager.generate_machine_code()
        return jsonify({
            "success": True,
            "data": {
                "machine_code": machine_code
            }
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/license/activate', methods=['POST'])
def activate_license():
    """激活授权"""
    try:
        data = request.get_json()
        license_key = data.get('license_key')
        machine_code = data.get('machine_code')
        
        if not license_key or not machine_code:
            return jsonify({
                "success": False,
                "error": "授权码和机器码不能为空"
            }), 400
        
        license_info = license_manager.activate_license(license_key, machine_code)
        if license_info:
            return jsonify({
                "success": True,
                "data": asdict(license_info),
                "message": "授权激活成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "授权激活失败，请检查授权码和机器码"
            }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/license/deactivate', methods=['POST'])
def deactivate_license():
    """停用授权"""
    try:
        data = request.get_json()
        license_key = data.get('license_key')
        
        if not license_key:
            return jsonify({
                "success": False,
                "error": "授权码不能为空"
            }), 400
        
        success = license_manager.deactivate_license(license_key)
        if success:
            return jsonify({
                "success": True,
                "message": "授权已停用"
            })
        else:
            return jsonify({
                "success": False,
                "error": "停用授权失败"
            }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/license/renew', methods=['POST'])
def renew_license():
    """续期授权"""
    try:
        data = request.get_json()
        license_key = data.get('license_key')
        days = data.get('days', 365)
        
        if not license_key:
            return jsonify({
                "success": False,
                "error": "授权码不能为空"
            }), 400
        
        license_info = license_manager.renew_license(license_key, days)
        if license_info:
            return jsonify({
                "success": True,
                "data": asdict(license_info),
                "message": f"授权续期{days}天成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "续期授权失败"
            }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@app.route('/api/license/history', methods=['GET'])
def get_license_history():
    """获取授权历史记录"""
    try:
        limit = request.args.get('limit', 50, type=int)
        history = license_manager.get_license_history(limit)
        return jsonify({
            "success": True,
            "data": [asdict(record) for record in history]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

# 授权生成路由（仅用于开发/管理）
@app.route('/api/license/generate', methods=['POST'])
def generate_license():
    """生成授权码（仅用于开发/管理）"""
    try:
        data = request.get_json()
        machine_code = data.get('machine_code')
        license_type = data.get('type', 'trial')
        days = data.get('days', 30)
        
        if not machine_code:
            return jsonify({
                "success": False,
                "error": "机器码不能为空"
            }), 400
        
        license_info = license_manager.create_license(machine_code, license_type, days)
        return jsonify({
            "success": True,
            "data": asdict(license_info),
            "message": "授权生成成功"
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

if __name__ == '__main__':
    import os
    port = int(os.environ.get('FLASK_PORT', 5001))
    app.run(debug=True, host='0.0.0.0', port=port) 