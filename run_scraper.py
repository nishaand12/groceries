from app import create_app
from store_scraper import main

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        main() 