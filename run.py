#!/usr/bin/env python3
"""
Script principal para ejecutar la aplicación
"""

from app import app

if __name__ == '__main__':
    app.run(debug=False, host='0.0.0.0', port=5000)