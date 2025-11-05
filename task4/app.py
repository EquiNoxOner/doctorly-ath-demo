from flask import Flask, jsonify
import os

app = Flask(__name__)

@app.route('/')
def home():
    return jsonify({
        'message': 'Welcome to Doctorly DevOps Demo',
        'status': 'healthy',
        'version': '1.0.0'
    })

@app.route('/health')
def health():
    return jsonify({
        'status': 'ok',
        'service': 'doctorly-api'
    }), 200

@app.route('/api/info')
def info():
    return jsonify({
        'app': 'Doctorly Demo',
        'environment': os.getenv('ENVIRONMENT', 'development'),
        'python_version': '3.11'
    })

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
