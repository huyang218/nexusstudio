from flask import Flask, request, jsonify, Blueprint
from flask_cors import CORS
from modules.api_module import api_manager, ApiKey, ApiConfig, ApiTestResult
from modules.scripts_module import script_manager, environment_manager, Script, ExecutionResult
from modules.rpa_module import rpa_manager, RpaProcess, RpaLog, RpaExecutionResult, RpaExecutionHistory
from modules.license_module import license_manager, LicenseInfo, LicenseHistory
import json
from dataclasses import asdict

# 创建蓝图
api_bp = Blueprint('api', __name__)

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

@api_bp.before_request
def before_request():
    """请求前检查授权"""
    if not check_license_required():
        return jsonify({
            "success": False,
            "error": "授权验证失败，请先激活授权",
            "code": "LICENSE_REQUIRED"
        }), 403

# API密钥管理
@api_bp.route('/keys', methods=['GET'])
def get_api_keys():
    """获取所有API密钥"""
    try:
        keys = api_manager.get_all_keys()
        return jsonify({
            "success": True,
            "data": [asdict(key) for key in keys]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@api_bp.route('/keys', methods=['POST'])
def create_api_key():
    """创建新的API密钥"""
    try:
        data = request.get_json()
        key = api_manager.create_key(
            name=data['name'],
            key_type=data['key_type'],
            value=data['value'],
            description=data.get('description', '')
        )
        return jsonify({
            "success": True,
            "data": asdict(key)
        }), 201
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@api_bp.route('/keys/<key_id>', methods=['GET'])
def get_api_key(key_id):
    """获取特定API密钥"""
    try:
        key = api_manager.get_key(key_id)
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

@api_bp.route('/keys/<key_id>', methods=['PUT'])
def update_api_key(key_id):
    """更新API密钥"""
    try:
        data = request.get_json()
        key = api_manager.update_key(
            key_id,
            name=data.get('name'),
            key_type=data.get('key_type'),
            value=data.get('value'),
            description=data.get('description')
        )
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
        }), 400

@api_bp.route('/keys/<key_id>', methods=['DELETE'])
def delete_api_key(key_id):
    """删除API密钥"""
    try:
        success = api_manager.delete_key(key_id)
        if success:
            return jsonify({
                "success": True,
                "message": "API密钥删除成功"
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

# API配置管理
@api_bp.route('/configs', methods=['GET'])
def get_api_configs():
    """获取所有API配置"""
    try:
        configs = api_manager.get_all_configs()
        return jsonify({
            "success": True,
            "data": [asdict(config) for config in configs]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@api_bp.route('/configs', methods=['POST'])
def create_api_config():
    """创建新的API配置"""
    try:
        data = request.get_json()
        config = api_manager.create_config(
            name=data['name'],
            base_url=data['base_url'],
            headers=data.get('headers', {}),
            description=data.get('description', '')
        )
        return jsonify({
            "success": True,
            "data": asdict(config)
        }), 201
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@api_bp.route('/configs/<config_id>', methods=['GET'])
def get_api_config(config_id):
    """获取特定API配置"""
    try:
        config = api_manager.get_config(config_id)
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

@api_bp.route('/configs/<config_id>', methods=['PUT'])
def update_api_config(config_id):
    """更新API配置"""
    try:
        data = request.get_json()
        config = api_manager.update_config(
            config_id,
            name=data.get('name'),
            base_url=data.get('base_url'),
            headers=data.get('headers'),
            description=data.get('description')
        )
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
        }), 400

@api_bp.route('/configs/<config_id>', methods=['DELETE'])
def delete_api_config(config_id):
    """删除API配置"""
    try:
        success = api_manager.delete_config(config_id)
        if success:
            return jsonify({
                "success": True,
                "message": "API配置删除成功"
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

# API测试
@api_bp.route('/test/<config_id>', methods=['POST'])
def test_api(config_id):
    """测试API配置"""
    try:
        data = request.get_json()
        result = api_manager.test_api(
            config_id,
            endpoint=data['endpoint'],
            method=data.get('method', 'GET'),
            params=data.get('params', {}),
            headers=data.get('headers', {}),
            body=data.get('body')
        )
        return jsonify({
            "success": True,
            "data": asdict(result)
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

# 脚本管理
@api_bp.route('/scripts', methods=['GET'])
def get_scripts():
    """获取所有脚本"""
    try:
        scripts = script_manager.get_all_scripts()
        return jsonify({
            "success": True,
            "data": [asdict(script) for script in scripts]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@api_bp.route('/scripts', methods=['POST'])
def create_script():
    """创建新脚本"""
    try:
        data = request.get_json()
        script = script_manager.create_script(
            name=data['name'],
            description=data.get('description', ''),
            language=data['language'],
            content=data['content'],
            environment_config=data.get('environment_config', {})
        )
        return jsonify({
            "success": True,
            "data": asdict(script)
        }), 201
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@api_bp.route('/scripts/<script_id>', methods=['GET'])
def get_script(script_id):
    """获取特定脚本"""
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

@api_bp.route('/scripts/<script_id>', methods=['PUT'])
def update_script(script_id):
    """更新脚本"""
    try:
        data = request.get_json()
        script = script_manager.update_script(
            script_id,
            name=data.get('name'),
            description=data.get('description'),
            language=data.get('language'),
            content=data.get('content'),
            environment_config=data.get('environment_config')
        )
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
        }), 400

@api_bp.route('/scripts/<script_id>', methods=['DELETE'])
def delete_script(script_id):
    """删除脚本"""
    try:
        success = script_manager.delete_script(script_id)
        if success:
            return jsonify({
                "success": True,
                "message": "脚本删除成功"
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

@api_bp.route('/scripts/<script_id>/execute', methods=['POST'])
def execute_script(script_id):
    """执行脚本"""
    try:
        data = request.get_json() or {}
        result = script_manager.execute_script(
            script_id,
            text_args=data.get('text_args', ''),
            files=data.get('files', [])
        )
        return jsonify({
            "success": True,
            "data": asdict(result)
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@api_bp.route('/scripts/<script_id>/environment', methods=['POST'])
def setup_environment(script_id):
    """设置脚本环境"""
    try:
        data = request.get_json()
        success = environment_manager.setup_environment(
            script_id,
            language=data['language'],
            requirements=data.get('requirements', []),
            packages=data.get('packages', [])
        )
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
        }), 400

@api_bp.route('/scripts/<script_id>/environment', methods=['DELETE'])
def cleanup_environment(script_id):
    """清理脚本环境"""
    try:
        success = environment_manager.cleanup_environment(script_id)
        if success:
            return jsonify({
                "success": True,
                "message": "环境清理成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "环境清理失败"
            }), 500
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

# RPA管理
@api_bp.route('/rpa/processes', methods=['GET'])
def get_rpa_processes():
    """获取所有RPA流程"""
    try:
        processes = rpa_manager.get_all_processes()
        return jsonify({
            "success": True,
            "data": [asdict(process) for process in processes]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@api_bp.route('/rpa/processes', methods=['POST'])
def create_rpa_process():
    """创建新RPA流程"""
    try:
        data = request.get_json()
        process = rpa_manager.create_process(
            name=data['name'],
            description=data.get('description', ''),
            process_type=data['process_type'],
            script_content=data['script_content'],
            schedule=data.get('schedule', '')
        )
        return jsonify({
            "success": True,
            "data": asdict(process)
        }), 201
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@api_bp.route('/rpa/processes/<process_id>', methods=['GET'])
def get_rpa_process(process_id):
    """获取特定RPA流程"""
    try:
        process = rpa_manager.get_process(process_id)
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

@api_bp.route('/rpa/processes/<process_id>', methods=['PUT'])
def update_rpa_process(process_id):
    """更新RPA流程"""
    try:
        data = request.get_json()
        process = rpa_manager.update_process(
            process_id,
            name=data.get('name'),
            description=data.get('description'),
            process_type=data.get('process_type'),
            script_content=data.get('script_content'),
            schedule=data.get('schedule')
        )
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
        }), 400

@api_bp.route('/rpa/processes/<process_id>', methods=['DELETE'])
def delete_rpa_process(process_id):
    """删除RPA流程"""
    try:
        success = rpa_manager.delete_process(process_id)
        if success:
            return jsonify({
                "success": True,
                "message": "RPA流程删除成功"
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

@api_bp.route('/rpa/processes/<process_id>/execute', methods=['POST'])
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
        }), 400

@api_bp.route('/rpa/processes/<process_id>/stop', methods=['POST'])
def stop_rpa_process(process_id):
    """停止RPA流程"""
    try:
        success = rpa_manager.stop_process(process_id)
        if success:
            return jsonify({
                "success": True,
                "message": "RPA流程停止成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "RPA流程不存在或未运行"
            }), 404
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@api_bp.route('/rpa/processes/<process_id>/logs', methods=['GET'])
def get_rpa_logs(process_id):
    """获取RPA流程日志"""
    try:
        logs = rpa_manager.get_process_logs(process_id)
        return jsonify({
            "success": True,
            "data": [asdict(log) for log in logs]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@api_bp.route('/rpa/processes/<process_id>/history', methods=['GET'])
def get_rpa_execution_history(process_id):
    """获取RPA流程执行历史"""
    try:
        history = rpa_manager.get_execution_history(process_id)
        return jsonify({
            "success": True,
            "data": [asdict(record) for record in history]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@api_bp.route('/rpa/history/<history_id>', methods=['GET'])
def get_rpa_execution_record(history_id):
    """获取特定RPA执行记录"""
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

# 授权管理
@api_bp.route('/license/status', methods=['GET'])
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

@api_bp.route('/license/info', methods=['GET'])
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

@api_bp.route('/license/machine-code', methods=['GET'])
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

@api_bp.route('/license/activate', methods=['POST'])
def activate_license():
    """激活授权"""
    try:
        data = request.get_json()
        success = license_manager.activate_license(
            data['license_key'],
            data['machine_code']
        )
        if success:
            return jsonify({
                "success": True,
                "message": "授权激活成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "授权激活失败"
            }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@api_bp.route('/license/deactivate', methods=['POST'])
def deactivate_license():
    """停用授权"""
    try:
        success = license_manager.deactivate_license()
        if success:
            return jsonify({
                "success": True,
                "message": "授权停用成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "授权停用失败"
            }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@api_bp.route('/license/renew', methods=['POST'])
def renew_license():
    """续期授权"""
    try:
        data = request.get_json()
        success = license_manager.renew_license(data['days'])
        if success:
            return jsonify({
                "success": True,
                "message": "授权续期成功"
            })
        else:
            return jsonify({
                "success": False,
                "error": "授权续期失败"
            }), 400
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

@api_bp.route('/license/history', methods=['GET'])
def get_license_history():
    """获取授权历史"""
    try:
        history = license_manager.get_license_history()
        return jsonify({
            "success": True,
            "data": [asdict(record) for record in history]
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 500

@api_bp.route('/license/generate', methods=['POST'])
def generate_license():
    """生成授权码"""
    try:
        data = request.get_json()
        license_key = license_manager.generate_license_key(
            data['license_type'],
            data['days'],
            data.get('machine_code')
        )
        return jsonify({
            "success": True,
            "data": {
                "license_key": license_key
            }
        })
    except Exception as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400 