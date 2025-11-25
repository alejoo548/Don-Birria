# 🌮 Don Birria Restaurant - Management System

Complete web system for managing a Mexican restaurant, developed with Flask and MySQL.

## 📋 Features

### For Users
- 🔐 Registration and login (traditional and Google OAuth)
- 🍽️ Interactive menu with search and category filters
- 🛒 Shopping cart
- 💳 Secure payments with PayPal
- 📧 Order confirmation via email
- 📜 Purchase history
- 💬 Contact and support system
- 🔑 Password recovery

### For Administrators
- 📊 Dashboard with real-time statistics
- 🍕 Complete dish management (CRUD)
- 👥 User administration
- 🎠 Image carousel management
- 📈 PDF reports
- 💬 Customer support system
- 📧 Email notifications

## 🚀 Installation

### Prerequisites

- Python 3.8 or higher
- MySQL 5.7 or higher
- pip (Python package manager)

### Step 1: Clone the repository

```bash
git clone https://github.com/your-username/don-birria-restaurant.git
cd don-birria-restaurant
```

### Step 2: Create virtual environment

```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On Linux/Mac
source venv/bin/activate
```

### Step 3: Install dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure the database

1. Create the database in MySQL:

```sql
CREATE DATABASE donbirriadb CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

2. Import the database schema:

```bash
mysql -u root -p donbirriadb < database_schema.sql
```

### Step 5: Configure environment variables

1. Copy the example file:

```bash
copy .env.example .env
```

2. Edit the `.env` file with your credentials:

```env
SECRET_KEY=your_secret_key_here
MYSQL_PASSWORD=your_mysql_password
RECAPTCHA_SITE_KEY=your_recaptcha_site_key
RECAPTCHA_SECRET_KEY=your_recaptcha_secret_key
MAIL_USERNAME=your_email@gmail.com
MAIL_PASSWORD=your_app_password
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
PAYPAL_CLIENT_ID=your_paypal_client_id
PAYPAL_CLIENT_SECRET=your_paypal_client_secret
```

### Step 6: Run the application

```bash
python main.py
```

The application will be available at: `http://localhost:5000`

## 🔑 External Services Configuration

### Google OAuth

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable the Google+ API
4. Create OAuth 2.0 credentials
5. Add `http://localhost:5000/callback` as an authorized redirect URI
6. Copy the Client ID and Client Secret to the `.env` file

### reCAPTCHA

1. Go to [Google reCAPTCHA](https://www.google.com/recaptcha/admin)
2. Register a new site (reCAPTCHA v2)
3. Copy the keys to the `.env` file

### PayPal

1. Go to [PayPal Developer](https://developer.paypal.com/)
2. Create an application in the sandbox
3. Copy the Client ID and Secret to the `.env` file
4. For production, change `PAYPAL_API_BASE_URL` to `https://api-m.paypal.com`

### Gmail SMTP

1. Enable 2-step verification on your Gmail account
2. Generate an app password at [App Passwords](https://myaccount.google.com/apppasswords)
3. Use that password in `MAIL_PASSWORD` in the `.env` file

## 📁 Project Structure

```
don-birria-restaurant/
│
├── main.py                 # Main Flask application
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (not in Git)
├── .env.example           # Environment variables template
├── .gitignore             # Files ignored by Git
│
├── static/                # Static files
│   ├── css/              # Stylesheets
│   ├── js/               # JavaScript
│   ├── images/           # Site images
│   ├── fonts/            # Fonts
│   └── uploads/          # Uploaded images (not in Git)
│
└── templates/            # HTML templates
    ├── index.html
    ├── login.html
    ├── register.html
    ├── menu.html
    ├── cart.html
    ├── dashboard.html
    └── ...
```

## 🔒 Security

- ✅ Passwords hashed with SHA-256
- ✅ CSRF protection
- ✅ User input validation
- ✅ reCAPTCHA on forms
- ✅ Image validation
- ✅ Environment variables for sensitive data
- ✅ Secure sessions

## 👥 Default Users

After importing the database, you can create an admin user:

```sql
INSERT INTO usuarios (nombre, apellido, nombre_usuario, correo, password, rol, tipo_registro)
VALUES ('Admin', 'User', 'admin', 'admin@donbirria.com', 
SHA2('Admin123', 256), 'admin', 'normal');
```

**Credentials:**
- Username: `admin`
- Password: `Admin123`

## 🛠️ Technologies Used

- **Backend:** Flask (Python)
- **Database:** MySQL
- **Frontend:** HTML5, CSS3, JavaScript, Bootstrap
- **Authentication:** Google OAuth 2.0
- **Payments:** PayPal API
- **Email:** Flask-Mail (Gmail SMTP)
- **PDF Generation:** ReportLab
- **Image Processing:** Pillow

## 📝 License

This project is open source and available under the MIT License.

## 👨‍💻 Author

Developed by [Your Name]

## 🤝 Contributing

Contributions are welcome. Please:

1. Fork the project
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📧 Contact

For questions or support: your_email@example.com

## 🐛 Bug Reports

If you find a bug, please open an issue on GitHub with:
- Problem description
- Steps to reproduce
- Expected behavior
- Screenshots (if applicable)
