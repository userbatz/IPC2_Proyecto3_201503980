
from flask import Flask
from flask_cors import CORS

def create_app():
    app = Flask(__name__)
    CORS(app)
    from .routes.api import api_bp
    app.register_blueprint(api_bp, url_prefix="/api")
    @app.get("/")
    def health():
        return {"status":"ok","service":"backend-flask"}
    return app

app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
