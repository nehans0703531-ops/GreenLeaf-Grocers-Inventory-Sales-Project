# 🌿 GreenLeaf Grocers – Inventory & Sales Management System

A web-based Inventory and Sales Management System designed to simplify grocery store operations. This application helps manage products, monitor stock levels, track sales, and maintain inventory records efficiently.

---

## 📌 Project Overview

GreenLeaf Grocers is a grocery inventory and sales management application developed to make grocery store management easier and more organized.

The system provides a centralized platform for managing grocery products, monitoring available stock, recording sales transactions, and maintaining inventory information.

It aims to reduce manual work, improve inventory accuracy, and support efficient business operations.

---
RoleUsernamePasswordPermissionsAdminadminadmin123Full access (Dashboard, Inventory CRUD, CSV Import/Export, Billing, Reports)Cashiercashiercashier123POS Billing & Receipt Printing/Download only
## ✨ Features

- **Inventory Management:** Add, update, view, and manage grocery products.
- **Product Management:** Maintain product details and pricing information.
- **Stock Monitoring:** Track available product quantities.
- **Sales Management:** Record and manage sales transactions.
- **Stock Updates:** Update inventory quantities based on sales.
- **Database Management:** Store and retrieve application data.
- **Dashboard:** Access important inventory and sales information.
- **User-Friendly Interface:** Simple and easy-to-use web interface.

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web application framework |
| HTML5 | Page structure |
| CSS3 | Styling and layout |
| JavaScript | Frontend interactions |
| SQLite | Database management |
| Bootstrap | Responsive UI (if implemented) |
| Git & GitHub | Version control and project hosting |

---

## 📂 Project Structure

```text
GreenLeaf_Grocers_Inventory_Sales_Project/
│
├── app.py
├── seed_data.py
├── requirements.txt
├── README.md
│
├── templates/
│   └── HTML template files
│
├── static/
│   ├── css/
│   ├── js/
│   └── images/
│
├── instance/
│   └── Database files (if applicable)
│
└── .venv/
    └── Virtual environment
```

*Note: The structure above is illustrative. Adjust folder and file names to match your actual project.*

---

## ⚙️ Installation and Setup

### Prerequisites

Make sure you have installed:

- Python 3.10 or above
- pip (Python package manager)
- Git
- Visual Studio Code (recommended)

### Setup (Windows PowerShell)

**Step 1: Clone the repository**

```powershell
git clone https://github.com/nehans0703531-ops/GreenLeaf-Grocers-Inventory-Sales-Project.git
```

**Step 2: Navigate to the project directory**

```powershell
cd GreenLeaf-Grocers-Inventory-Sales-Project
```

**Step 3: Create a virtual environment**

```powershell
py -m venv .venv
```

**Step 4: Activate the virtual environment**

```powershell
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the environment again.

**Step 5: Install dependencies**

```powershell
pip install -r requirements.txt
```

**Step 6: Initialize the database with sample data**

```powershell
python seed_data.py
```

**Step 7: Start the Flask application**

```powershell
python app.py
```

**Step 8: Open the application**

Open your browser and visit:

http://127.0.0.1:5000

---

## 🖥️ Application Usage

1. Start the Flask application.
2. Open the application in your web browser.
3. Navigate through the available dashboard and management pages.
4. Add or update grocery product information.
5. Monitor available inventory and stock quantities.
6. Record sales transactions.
7. Review the available sales and inventory information.

---

## 🗄️ Database

The application uses a database to store and manage grocery inventory and sales information.

The database may contain information such as:

- Product ID
- Product Name
- Product Category
- Product Price
- Available Quantity
- Sales Records
- Transaction Details

The `seed_data.py` script initializes the database with sample records, depending on the application's implementation.

---

## 🎯 Project Objectives

- Simplify grocery inventory management.
- Reduce manual inventory tracking.
- Maintain accurate product records.
- Improve sales transaction management.
- Monitor stock availability.
- Provide an organized system for grocery store operations.

---

## 🚀 Future Enhancements

- User authentication and role-based access.
- Low-stock alerts and notifications.
- Sales analytics and interactive charts.
- Monthly and yearly sales reports.
- Barcode scanning integration.
- Invoice generation and PDF downloads.
- Cloud database integration.
- Online deployment and hosting.

---

## 👩‍💻 Author

**GreenLeaf Grocers – Inventory & Sales Management System**

Developed as a Python Flask-based project.

---

## 📄 License

This project is developed for educational and demonstration purposes.

---

## ⭐ Support

If you find this project useful, consider giving the repository a ⭐ on GitHub!

**GitHub Repository:**

https://github.com/nehans0703531-ops/GreenLeaf-Grocers-Inventory-Sales-Project

