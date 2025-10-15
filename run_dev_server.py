from python.api import app


if __name__ == '__main__':
    # Run the Flask development server for quick local testing.
    app.run(host='127.0.0.1', port=5000, debug=False)
