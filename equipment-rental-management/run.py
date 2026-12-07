from app import create_app
import os 

app = create_app()

if __name__ == "__main__":
    host_env = os.environ.get("FLASK_RUN_HOST", "127.0.0.1")
    app.run(debug=True, host=host_env)
    #app.run(debug=True)
