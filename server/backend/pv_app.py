"""Local entry point for the photovoltaic review system."""
import logging
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from flask import Flask, send_from_directory, jsonify, request
from flask_cors import CORS
from routes.geo_workflow import workflow_bp
from routes.yixiu import register_yixiu_user, login_yixiu_user, update_yixiu_profile


def create_app():
    app = Flask(__name__)
    app.config['MAX_CONTENT_LENGTH'] = 8 * 1024 * 1024
    CORS(app)
    app.register_blueprint(workflow_bp, url_prefix='/api/pv')
    app.add_url_rule('/api/yixiu/auth/register', view_func=register_yixiu_user, methods=['POST'])
    app.add_url_rule('/api/yixiu/auth/login', view_func=login_yixiu_user, methods=['POST'])
    app.add_url_rule('/api/yixiu/auth/profile', view_func=update_yixiu_profile, methods=['PUT'])
    @app.get('/api/system/health')
    def health():
        return {'status':'healthy','application':'pv-review','version':'4.0','storage':'persistent-local'}
    dist=Path(__file__).resolve().parents[2] / 'frontend' / 'dist'
    @app.get('/')
    def web_index():
        if not (dist/'index.html').exists():
            return '网页尚未构建，请运行启动光域.cmd 或在 frontend 执行 npm run build',503
        response=send_from_directory(dist,'index.html')
        response.headers['Cache-Control']='no-cache'
        return response
    @app.get('/<path:filename>')
    def web_asset(filename):
        if filename.startswith('api/'):
            return jsonify(code=404,message='接口不存在'),404
        return send_from_directory(dist,filename)
    @app.errorhandler(413)
    def too_large(exc):
        return jsonify(code=413,message='请求超过 8 MB，请简化或分批上传'),413
    @app.errorhandler(400)
    def bad_request(exc):
        return jsonify(code=400,message='请求格式不正确，请提交有效的 JSON 数据'),400
    return app


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    from waitress import serve
    serve(create_app(), host='127.0.0.1', port=5000, threads=4,
          max_request_body_size=8 * 1024 * 1024, channel_timeout=120)
