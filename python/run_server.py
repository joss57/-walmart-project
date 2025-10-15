"""
Run the Flask app using Waitress for simple production hosting.
Usage:
    python run_server.py
"""
from waitress import serve
from python import api

if __name__ == '__main__':
    print('Starting API via Waitress on http://0.0.0.0:8000')
    serve(api.app, host='0.0.0.0', port=8000)
