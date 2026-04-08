# Grocery Price Comparison Tool

A Flask application that helps users compare grocery prices across different stores by fetching and analyzing flyer data.

## Features

- Store location search by postal code
- Flyer data retrieval and storage
- Price comparison across multiple stores
- Simple and intuitive web interface

## Setup

1. Clone the repository
2. Create a virtual environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Create a `.env` file with the following variables:
   ```
   SECRET_KEY=your_secret_key
   SUPABASE_URL=your_supabase_project_url
   SUPABASE_KEY=your_supabase_anon_key
   SUPABASE_DATABASE_URL=postgresql://postgres:[YOUR-PASSWORD]@db.[YOUR-PROJECT-REF].supabase.co:5432/postgres
   ```
5. Initialize the database:
   ```bash
   # Create the migrations directory
   mkdir migrations
   
   # Initialize Alembic
   alembic init migrations
   
   # Create the initial migration
   alembic revision --autogenerate -m "Initial migration"
   
   # Apply the migration
   alembic upgrade head
   ```
6. Run the application:
   ```bash
   python app.py
   ```

## Database Schema

### Stores Table
- id (primary key)
- name
- merchant_store_code (unique)
- postal_code
- province
- city
- address

### Flyers Table
- id (primary key)
- flyer_run_id
- valid_from
- valid_to
- available_from
- available_to
- locale
- pdf_url
- postal_code
- merchant_name
- merchant_logo_url
- deep_link
- flyer_type_id
- store_id (foreign key)

### Flyer Items Table
- id (primary key)
- name
- description
- price
- original_price
- unit
- image_url
- category
- brand
- store_id (foreign key)
- flyer_id (foreign key)

## API Endpoints

- GET /stores - List all stores
- GET /stores/search?postal_code=XXX - Search stores by postal code
- GET /stores/<store_id> - Get store details
- GET /flyers - List all flyers
- GET /flyers/<store_id> - Get store-specific flyers
- GET /flyers/<flyer_id>/items - Get flyer items
- GET /compare?item=XXX&postal_code=XXX - Compare prices for an item
- POST /compare/batch - Compare prices for multiple items

## Database Migrations

To create a new migration:
```bash
alembic revision --autogenerate -m "Description of changes"
```

To apply migrations:
```bash
alembic upgrade head
```

To rollback migrations:
```bash
alembic downgrade -1
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request 