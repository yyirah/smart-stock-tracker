# Smart Stock Tracker

A simple inventory and sales management web application built with Python and Flask. It helps small businesses manage their products, monitor stock levels, record sales, and track business performance through a dashboard.

## Features

- Dashboard displaying inventory and business summaries
- Add, edit, and delete products
- Track product cost prices, selling prices, and quantities
- Record sales and automatically update stock
- View sales history
- Monitor low-stock products
- Search products by name
- Filter inventory by stock status
- Export inventory records to CSV for Excel
- Sales and profit charts
- Business insights including best-selling products, revenue, and profit

## Technologies Used

- Python
- Flask
- SQLite
- HTML
- CSS
- JavaScript
- Chart.js

## Project Structure

```text
Smart_Stock_Tracker/
│
├── app.py
├── requirements.txt
├── stock.db
│
├── templates/
│   ├── index.html
│   └── edit_product.html
│
└── static/
    ├── css/
    │   └── style.css
    │
    └── images/
        ├── dashboard.jpg
        └── inventory.jpg
```

## Installation and Setup

### 1. Clone or download the project

Download the project files and open the project folder in VS Code.

### 2. Install the required packages

Open the VS Code terminal and run:

```bash
python -m pip install -r requirements.txt
```

### 3. Start the application

In the terminal, run:

```bash
python app.py
```

### 4. Open the website

Visit the following address in your browser:

http://127.0.0.1:5000

## Project Purpose

This project was created to practice Python, Flask, database management, and web development while building a practical inventory management solution for small businesses.

## Future Improvements

- User authentication and account management
- Improved reporting and analytics
- Cloud deployment
- More advanced inventory management features

## Author

Created as a Python and Flask portfolio project.
