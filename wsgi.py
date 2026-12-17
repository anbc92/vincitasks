from app import create_app

app = create_app()

if __name__ == "__main__":
    # Développement local seulement : en production, gunicorn sert l'application
    app.run(host="127.0.0.1", port=8000)
