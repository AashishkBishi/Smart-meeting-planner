# Smart Meeting Planner

A simple meeting scheduling application built with FastAPI that helps teams find available meeting times without manually comparing calendars. Just provide participants' busy schedules, and the system suggests the best available slots within working hours.

## Why I Built This

Coordinating meetings between multiple people can be surprisingly time-consuming. This project was created to automate that process by analyzing everyone's schedules and finding time slots that work for all participants.

## Features

* Find common free time across multiple users
* Automatically merge overlapping busy periods
* Suggest meeting slots based on a required duration
* Keep recommendations within working hours (9:00 AM – 6:00 PM)
* Book meeting slots directly through the application
* View individual user calendars
* Simple web interface for testing and scheduling
* REST API for integration with other applications

## Tech Stack

* Python
* FastAPI
* Uvicorn
* Pydantic
* Jinja2
* HTML, CSS, JavaScript

## Getting Started

### Clone the repository

```bash
git clone https://github.com/your-username/smart-meeting-planner.git
cd smart-meeting-planner
```

### Create a virtual environment

```bash
python -m venv .venv
```

Activate it:

**Linux / macOS**

```bash
source .venv/bin/activate
```

**Windows**

```bash
.venv\Scripts\activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

```bash
uvicorn main:app --reload
```

The application will be available at:

* Web Interface: http://127.0.0.1:8000/ui
* API Documentation: http://127.0.0.1:8000/docs

## How It Works

1. Submit busy schedules for one or more users.
2. Specify the meeting duration you need.
3. The system calculates all available shared time slots.
4. Select and book a slot.
5. Booked meetings are immediately reflected in participant schedules.

## API Endpoints

### Add Busy Slots

```http
POST /slots
```

Stores participant busy schedules.

### Get Available Meeting Slots

```http
GET /suggest?duration=30
```

Returns available meeting slots for the requested duration.

### View User Calendar

```http
GET /calendar/{user_id}
```

Returns the merged schedule for a specific user.

### Book a Meeting

```http
POST /book
```

Books a selected meeting slot.

## Project Structure

```text
smart-meeting-planner/
├── main.py
├── utils.py
├── requirements.txt
├── static/
│   └── style.css
└── templates/
    └── index.html
```

## Future Improvements

* Persistent database storage
* Authentication and user accounts
* Google Calendar integration
* Outlook Calendar integration
* Recurring meeting support
* Time zone handling

## Contributing

Contributions, suggestions, and bug reports are welcome. Feel free to open an issue or submit a pull request.

## License

This project is licensed under the MIT License.
