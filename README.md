# Dental Clinic Website

A website for a dental clinic, built with Flask. It is in early development: the homepage and the first service pages are in place, and online appointment booking is next.

## Current Features

- Homepage with a hero section and service cards
- Service pages for **Extraction**, **Orthodontics** and **Whitening**, each with the treating doctor's photo
- Shared base template (`base.html`) styled with Bootstrap 5

## Tech Stack

- Python 3 and [Flask](https://flask.palletsprojects.com/)
- [PostgreSQL](https://www.postgresql.org/), accessed with [pg8000](https://github.com/tlocke/pg8000)
- [python-dotenv](https://github.com/theskumar/python-dotenv) to read the database URL from `.env`
- Jinja2 templates (installed with Flask)
- [Bootstrap 5.3](https://getbootstrap.com/), loaded from a CDN
- Custom CSS in `static/css/styles.css`

## Getting Started

1. Clone the repository:

   ```bash
   git clone https://github.com/qirathussain/DentalClinic.git
   cd DentalClinic
   ```

2. Create and activate a virtual environment (recommended):

   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Set up the database connection. Copy `.env.example` to a new file named `.env` and put your PostgreSQL connection string in it:

   ```bash
   cp .env.example .env            # Windows: copy .env.example .env
   ```

   ```
   DB_URL=postgresql://user:password@host:5432/dbname?sslmode=require
   ```

   `.env` is ignored by Git, so your password is never committed. Add `?sslmode=require` if your
   provider needs SSL, and URL-encode special characters in the password (for example `@` becomes `%40`).
   The app creates its tables on first start.

5. Run the app:

   ```bash
   python main.py
   ```

6. Open http://127.0.0.1:5000 in your browser.

The app runs with `debug=True`, which is meant for development only. Turn it off before deploying.

## Routes

| Route | Page |
|-------|------|
| `/` | Homepage |
| `/extraction` | Extraction service |
| `/orthodontics` | Orthodontics service |
| `/whitening` | Whitening service |

## Project Structure

```
DentalClinic/
├── main.py                # Flask app, routes and database code
├── requirements.txt       # Python dependencies
├── .env.example           # Template for your private .env (holds DB_URL)
├── static/
│   ├── css/styles.css     # Custom styles
│   ├── js/booking.js      # Loads free time slots in the booking forms
│   └── assets/images/     # Hero, service and doctor images
└── templates/
    ├── base.html          # Shared layout
    ├── index.html         # Homepage
    ├── extraction.html
    ├── orthodontics.html
    └── whitening.html
```

## Roadmap

The goal is a complete dental clinic website where patients can learn about services and book appointments online.

- [x] Homepage and service pages
- [ ] Doctor and service information on each service page
- [ ] "Book Appointment" button on service pages
- [ ] Check Google Calendar for available time slots
- [ ] Show available times in the appointment form
- [x] Save submitted appointments to a database (PostgreSQL, one table per service)
- [ ] Send patients a reminder 30 minutes before their appointment
- [ ] Thank-you page after booking

Further ideas as the site grows: more services, an About / Contact page, patient reviews, and an admin view for managing appointments.

## Contributing

This is a personal project in progress. Suggestions and issues are welcome.