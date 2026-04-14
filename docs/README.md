# Subscription Management System

A complete desktop application for managing subscriptions via API with MAC address authentication.

## Architecture

The system consists of two main components:

1. **Backend API Server** (Flask) - Manages subscription data and provides REST API endpoints
2. **Desktop Application** (Tkinter) - User interface for end-users to manage their subscriptions

## Features

- Create new subscriptions with custom duration
- Extend existing subscriptions
- Verify subscription status by MAC address
- View subscription details (start date, end date, days remaining)
- Automatic MAC address detection
- Real-time status updates

## Installation

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
python app.py
```

The API server will start on `http://localhost:5000`

### Desktop Application Setup

```bash
cd desktop
pip install -r requirements.txt
python app.py
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/subscription` | Create a new subscription |
| GET | `/api/subscription/<mac_address>` | Get subscription details |
| PUT | `/api/subscription/<mac_address>` | Update/extend subscription |
| DELETE | `/api/subscription/<mac_address>` | Delete a subscription |
| GET | `/api/subscription/<mac_address>/verify` | Verify if subscription is active |
| GET | `/api/subscriptions` | List all subscriptions |

## Usage

### Creating a Subscription

```bash
curl -X POST http://localhost:5000/api/subscription \
  -H "Content-Type: application/json" \
  -d '{"mac_address": "00:1B:44:11:3A:B7", "duration_days": 30}'
```

### Verifying a Subscription

```bash
curl http://localhost:5000/api/subscription/00:1B:44:11:3A:B7/verify
```

### Extending a Subscription

```bash
curl -X PUT http://localhost:5000/api/subscription/00:1B:44:11:3A:B7 \
  -H "Content-Type: application/json" \
  -d '{"duration_days": 15}'
```

## Database

The application uses SQLite database (`subscriptions.db`) which is automatically created in the backend directory.

## Security Notes

- MAC addresses are validated using regex pattern
- All dates are stored in UTC
- Subscriptions automatically expire based on end date
- Consider adding authentication for production use

## Requirements

- Python 3.8+
- Flask 3.0.0
- Flask-SQLAlchemy 3.1.1
- Requests 2.31.0
- Tkinter (usually included with Python)
