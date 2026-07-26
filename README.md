# Vyapaar360

Vyapaar360 is a backend business management system developed using Python, Django, and Django REST Framework. The application provides APIs for managing customers, products, inventory, invoices, and user authentication.

---

## Features

- User Authentication
- JWT Authentication
- Customer Management
- Product Management
- Category Management
- Invoice Generation
- Inventory Management
- CRUD REST APIs
- MySQL Database
- Exception Handling
- API Validation

---

## Tech Stack

- Python
- Django
- Django REST Framework
- MySQL
- JWT Authentication
- Git
- Postman

---

## Modules

- Authentication
- Customers
- Products
- Categories
- Inventory
- Billing
- Reports

---

## Installation

```bash
git clone https://github.com/SaurabhKale014/vyapaar360.git

cd vyapaar360

python -m venv venv

pip install -r requirements.txt

python manage.py migrate

python manage.py runserver
```

---

## API Endpoints

### Authentication

POST /login/

POST /register/

POST /refresh/

### Customers

GET /customers/

POST /customers/

PUT /customers/{id}/

DELETE /customers/{id}/

### Products

GET /products/

POST /products/

### Inventory

GET /inventory/

POST /inventory/

### Billing

POST /invoice/

GET /invoice/

---

## Project Structure

```
accounts/
customers/
products/
inventory/
billing/
config/
```

---

## Future Improvements

- Docker Support
- Swagger Documentation
- Unit Testing
- Pagination
- Search & Filtering
- CI/CD Pipeline

---

## Author

Saurabh Kale

Backend Developer

Python | Django | Django REST Framework
