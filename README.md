# Dental Clinic Website

A website for a dental clinic, built with Flask. It is in early development: the homepage and the first service pages are in place, and online appointment booking is next.

## Current Features

- Homepage with a hero section and service cards
- Service pages for **Extraction**, **Orthodontics** and **Whitening**, each with the treating doctor's photo
- Shared base template (`base.html`) styled with Bootstrap 5

## Tech Stack

- Python 3 and [Flask](https://flask.palletsprojects.com/)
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

4. Run the app:

   ```bash
   python main.py
   ```

5. Open http://127.0.0.1:5000 in your browser.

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
├── main.py                # Flask app and routes
├── requirements.txt       # Python dependencies
├── static/
│   ├── css/styles.css     # Custom styles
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
- [ ] Save submitted appointments to a database
- [ ] Send patients a reminder 30 minutes before their appointment
- [ ] Thank-you page after booking

Further ideas as the site grows: more services, an About / Contact page, patient reviews, and an admin view for managing appointments.

## Contributing

This is a personal project in progress. Suggestions and issues are welcome.