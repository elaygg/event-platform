# Event Platform 📅

A full-stack monolithic web application built with Python and Flask that allows users to create, search, and register for various events like workshops, meetups, and sports meetings. 

## Features
* **User Authentication:** Secure registration and login using hashed passwords (Werkzeug).
* **Event Management:** Users can browse featured and upcoming events, search by name or location, and register/cancel their participation.
* **Personal Dashboard:** A dedicated space for users to track the events they have registered for.
* **Admin Panel:** An administrative interface to create, edit, and delete events, manage event categories, and view a list of registered users per event.
* **Responsive Design:** A mobile-friendly user interface built with custom CSS.

## Technologies Used
* **Backend:** Python, Flask
* **Database:** SQLite with Peewee ORM
* **Frontend:** HTML5, CSS3, JavaScript (Jinja2 Templates)

## Quick Start (Docker)

1. **Clone the repository:**
    ```bash
    git clone https://github.com/elaygg/event-platform.git
    cd event-platform
    ```

2. **Run with Docker Compose:**
    ```bash
    docker compose up --build
    ```

3. **Access the Application:**
    
    Open your browser and navigate to `http://localhost:5001`

**Default Admin Credentials:**

Username: admin

Password: admin123

## Application Appearance

![Registration](static/images/registration.png)
![Main Page](static/images/main_page.png)
![Admin Dashboard](static/images/admin_dashboard.png)
![Admin Dashboard 2](static/images/admin_dashboard2.png)
![Edit Event](static/images/edit_event.png)
![User Dashboard](static/images/user_dashboard.png)