"""Q-FRAG Backend Flask Application Entry Point."""

from flask import Flask
from flask_cors import CORS
from flask_compress import Compress

# Import API blueprints
from api.state_endpoints import state_bp
from api.logging_middleware import setup_request_logging

app = Flask(__name__)
CORS(app)

# Enable gzip compression for all responses
# This reduces JSON payload sizes by 60-70% with minimal CPU overhead
Compress(app)

# Set up request/response logging
setup_request_logging(app)

# Register blueprints
app.register_blueprint(state_bp)


@app.route("/")
def index():
    """Health check endpoint."""
    return {"status": "ok", "message": "Q-FRAG Backend API"}


@app.route("/api/health")
def health():
    """API health check."""
    return {"status": "healthy", "version": "1.0.0"}


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
