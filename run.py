"""Application entry point."""

from app import create_app, socketio
import os

if __name__ == "__main__":
    env = os.getenv("FLASK_ENV", "development")
    app = create_app(env)
    
    host = os.getenv("FLASK_HOST", "0.0.0.0")
    port = int(os.getenv("FLASK_PORT", 5000))
    debug = env == "development"
    
    # Run via SocketIO so WebSocket support is enabled
    # Disable the reloader to avoid socketfd conflicts on Windows
    socketio.run(app, host=host, port=port, debug=debug, use_reloader=False)
