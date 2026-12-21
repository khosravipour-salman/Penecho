# 🌱 Penko | Sustainable Stationery Store
**Penko** is a Django-based e-commerce web application focused on sustainable stationery products.

The project aims to combine everyday stationery, thoughtful design, and environmental responsibility by promoting products made from renewable, recyclable, and eco-friendly materials.

Built with Django, SQLite, HTML, CSS, and JavaScript, Penko is designed as a practical e-commerce platform with an emphasis on backend development, database design, and user experience.

---

## ✨ Project Objectives

- Promote sustainable and environmentally friendly stationery.
- Build a functional and user-friendly online store.
- Develop a structured and maintainable Django application.
- Practice real-world backend development and database management.
- Combine functionality with a consistent and thoughtful visual identity.

---

## 🛠️ Technology Stack

| Technology | Purpose |
| --- | --- |
| Python 3.12+ | Backend programming |
| Django 6.1.4 | Web framework |
| SQLite | Database |
| Pillow | Image processing |
| HTML5 | Frontend structure |
| CSS3 | Styling and layout |
| JavaScript | Frontend interactions |
| Git & GitHub | Version control |

---

## 📁 Project Structure

```text
Penecho/
├── assets/
├── stationery_project/
│   └── Django project settings and configuration
├── store/
│   ├── management/commands/
│   │   └── seed_dummy_data.py
│   ├── migrations/
│   ├── static/
│   └── models, views, URLs, and tests
├── templates/
│   └── store/
├── .gitignore
├── manage.py
├── README.md
└── requirements.txt
```

### Main Directories

- **stationery_project/** — Main Django project configuration.
- **store/** — Store functionality, models, views, migrations, static files, tests, and sample data command.
- **templates/store/** — HTML templates for website pages.
- **assets/** — Static project assets and source resources.

---

# 🚀 Getting Started

Follow the instructions below to set up and run Penko on your local machine.

## 1. Prerequisites

Make sure the following tools are installed:

| Tool | Minimum Recommended Version |
| --- | --- |
| Python | 3.12+ |
| pip | Latest available version |
| Git | Latest stable version |

Check your installations:

```bash
git --version
python3 --version
python3 -m pip --version
```

On Windows, use `python` instead of `python3` if necessary.

## 2. Clone the Repository

```bash
git clone https://github.com/khosravipour-salman/Penecho.git
cd Penecho
```

Verify that you are in the project directory:

```bash
ls
```

You should see files such as `manage.py` and `requirements.txt`, along with directories such as `store` and `templates`.

## 3. Create a Virtual Environment

A virtual environment keeps project dependencies isolated from other Python projects.

### macOS / Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks script execution, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

### Windows (Command Prompt)

```bat
python -m venv .venv
.venv\Scripts\activate.bat
```

When the virtual environment is active, `.venv` appears at the beginning of the terminal prompt.

To deactivate the virtual environment:

```bash
deactivate
```

## 4. Install Dependencies

Upgrade pip:

```bash
python -m pip install --upgrade pip
```

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

The main dependencies include:

- **Django 6.1.4** — Backend framework.
- **Pillow** — Image processing and Django ImageField support.

## 5. Set Up the Database

Penko uses SQLite as its default database.

Apply the database migrations:

```bash
python manage.py migrate
```

This command creates `db.sqlite3` if it does not exist and applies all pending migrations.

The migrations create the database structures required by the application, including users, products, categories, shopping carts, and orders.

Whenever database models change, generate and apply new migrations:

```bash
python manage.py makemigrations
python manage.py migrate
```

## 6. Load Sample Data

Penko includes a custom Django management command for populating the database with sample content.

### Run the command

```bash
python manage.py seed_dummy_data
```

The command populates the development database with:

- 5 product categories.
- 90 sample products with transparent PNG images.
- 5 test user accounts.
- 5 empty shopping carts.
- 2 sample orders for each test user.

### Demo User Accounts

After running the sample data command, the following test accounts are available:

| Username | Password |
| --- | --- |
| sara | `Dummy1234!` |
| nima | `Dummy1234!` |
| maryam | `Dummy1234!` |
| reza | `Dummy1234!` |
| tina | `Dummy1234!` |

All demo accounts use the same password.

To log in, visit:

[http://127.0.0.1:8000/login/](http://127.0.0.1:8000/login/)

**Important:**

- These accounts are intended for local development and testing only.
- Never use demo credentials in a production environment.
- The seed command is designed to be safely repeatable. Running it again updates existing seed records instead of creating duplicate users or products.

## 7. Create an Admin Account (Optional)

To access the Django administration panel, create a superuser:

```bash
python manage.py createsuperuser
```

Follow the terminal prompts to enter a username, email address, and password.

The Django admin panel is available at:

[http://127.0.0.1:8000/admin/](http://127.0.0.1:8000/admin/)

The password is not displayed while typing in the terminal. This is normal behavior.

## 8. Run Tests and Check the Project

Run the store application tests:

```bash
python manage.py test store.tests
```

The current store test suite contains 23 tests.

Run Django's system checks:

```bash
python manage.py check
```

To inspect migration status:

```bash
python manage.py showmigrations
```

## 9. Start the Development Server

Run:

```bash
python manage.py runserver
```

The development server will be available at:

[http://127.0.0.1:8000/](http://127.0.0.1:8000/)

If port 8000 is already in use, choose another port:

```bash
python manage.py runserver 127.0.0.1:8001
```

Press `Ctrl + C` to stop the server.

## 10. Website Pages

Once the development server is running, the following pages are available:

| Page | URL |
| --- | --- |
| Homepage | `/` |
| Category-based products | `/products/` |
| All products with pagination | `/products/all/` |
| Login | `/login/` |
| Signup | `/signup/` |
| Shopping cart | `/cart/` |
| Previous orders | `/orders/` |
| Django Admin | `/admin/` |

All URLs use the local development address:

```text
http://127.0.0.1:8000
```

---

## 🔧 Troubleshooting

### ModuleNotFoundError: No module named 'django'

Make sure your virtual environment is active, then reinstall the dependencies:

```bash
python -m pip install -r requirements.txt
```

If the problem persists, recreate the virtual environment.

### macOS / Linux

```bash
rm -rf .venv
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### Pillow is not installed

Pillow is required because the Product model uses Django's `ImageField`.

Install the dependencies again:

```bash
python -m pip install -r requirements.txt
```

### Python command not found

On macOS and Linux, try using `python3` instead of `python`.

On Windows, make sure Python is installed and added to your system `PATH`.

### Port already in use

Run the development server on another port:

```bash
python manage.py runserver 127.0.0.1:8001
```

### Reset the Local Database

To start with a fresh local database, stop the development server and remove the existing SQLite database.

**macOS / Linux:**

```bash
rm db.sqlite3
python manage.py migrate
python manage.py seed_dummy_data
```

**Windows (PowerShell):**

```powershell
Remove-Item db.sqlite3
python manage.py migrate
python manage.py seed_dummy_data
```

**Warning:** This permanently deletes the local database and all data saved in it.

---

## 🔐 Security Notes

- The SQLite database file (`db.sqlite3`) should not be committed to the repository.
- The virtual environment directory (`.venv/`) should remain excluded from version control.
- Never commit private SSH keys, API keys, passwords, or other sensitive credentials.
- Demo accounts and sample data are for development purposes only.
- Payment gateway configuration is currently intended for testing. Real payment processing requires valid merchant credentials and secure environment-based configuration.
- The Django development server is intended for local development and testing, not production deployment.

---

## 🌍 Project Vision

Penko is built around a simple idea: everyday products can be part of a more sustainable lifestyle.

By combining environmentally conscious product choices with thoughtful digital design, Penko aims to make sustainable stationery more accessible and appealing.

---

## 👨‍💻 Developer

**Salman Khosravipour**

- GitHub: [@khosravipour-salman](https://github.com/khosravipour-salman)

---

*Made with Python, Django, and a passion for sustainable design.* 🌱
