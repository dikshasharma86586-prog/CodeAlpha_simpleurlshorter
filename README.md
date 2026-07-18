# URL Shortener

A complete URL shortener built with Flask, SQLAlchemy, SQLite, HTML, CSS, and JavaScript.

## Overview

This project allows users to shorten long URLs, store them in a SQLite database, and redirect visitors using a unique short code.

## Features

- Create short URLs from long URLs
- Validate input URLs
- Store URLs in SQLite using SQLAlchemy
- Redirect visitors with short codes
- View all stored URLs through an API
- Delete stored URLs via an API
- Track click counts and last access time
- Responsive web UI with copy-to-clipboard support
- Generate QR codes for shortened URLs

## Technologies Used

- Python Flask
- Flask-SQLAlchemy
- SQLite
- HTML/CSS/JavaScript
- validators

## Folder Structure

```text
url-shortener/
├── app.py
├── models.py
├── config.py
├── requirements.txt
├── database.db
├── templates/
│   └── index.html
├── static/
│   ├── style.css
│   └── script.js
└── README.md
```

## Installation

1. Clone the project folder.
2. Create and activate a virtual environment.
3. Install dependencies.

### Virtual Environment Setup

```bash
python -m venv venv
source venv/bin/activate   # Linux/macOS
venv\Scripts\activate      # Windows
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

## Run the Project

```bash
python app.py
```

Open your browser and visit:

```text
http://localhost:5000
```

## API Endpoints

### POST /shorten

Request body:

```json
{
  "url": "https://example.com/very/long/url"
}
```

Response:

```json
{
  "short_url": "http://localhost:5000/aB3dE1"
}
```

### GET /<short_code>

Redirects to the original URL.

### GET /urls

Returns all shortened URLs stored in the database.

### DELETE /delete/<short_code>

Deletes the shortened URL entry.

### GET /qr/<short_code>

Returns a QR code image for the shortened URL.

## Screenshots

Add screenshots here after running the application locally.

## Future Improvements

- Add QR code generation for each shortened URL
- Add user authentication
- Add analytics dashboard
- Add custom short aliases
