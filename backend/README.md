# Call Recording Backend

A Django REST API backend for managing call recordings with business multi-tenancy support.

## Features

- **Multi-tenant Architecture**: Support for multiple businesses with isolated data
- **Call Recording Management**: Upload, store, and manage call recordings
- **User Management**: Role-based access control (Admin, Manager, Agent)
- **AWS S3 Integration**: Secure file storage for call recordings
- **Background Processing**: Celery tasks for audio processing
- **RESTful API**: Complete API for frontend integration
- **Search & Filtering**: Advanced search and filtering capabilities
- **Statistics**: Call analytics and reporting

## Tech Stack

- **Django 4.2.7**: Web framework
- **Django REST Framework**: API framework
- **PostgreSQL**: Database
- **Redis**: Cache and message broker
- **Celery**: Background task processing
- **AWS S3**: File storage
- **Boto3**: AWS SDK for Python

## Project Structure

```
backend/
├── api/          # Main Django project
│   ├── __init__.py
│   ├── settings.py         # Django settings
│   ├── urls.py             # Main URL configuration
│   ├── wsgi.py             # WSGI configuration
│   ├── asgi.py             # ASGI configuration
│   └── celery.py           # Celery configuration
├── accounts/               # User and business management app
│   ├── __init__.py
│   ├── models.py           # User and Business models
│   ├── serializers.py      # API serializers
│   ├── views.py            # API views
│   ├── urls.py             # URL routing
│   └── apps.py             # App configuration
├── calls/                  # Call recording management app
│   ├── __init__.py
│   ├── models.py           # Call, CallTag, CallRecording models
│   ├── serializers.py      # API serializers
│   ├── views.py            # API views
│   ├── filters.py          # API filters
│   ├── permissions.py      # Custom permissions
│   ├── tasks.py            # Celery background tasks
│   ├── urls.py             # URL routing
│   └── apps.py             # App configuration
├── requirements.txt        # Python dependencies
├── manage.py              # Django management script
├── env.example            # Environment variables template
└── README.md              # This file
```

## Setup Instructions

### 1. Prerequisites

- Python 3.8+
- PostgreSQL
- Redis
- AWS S3 bucket (optional, for production)

### 2. Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your actual values
   ```

5. **Set up database**
   ```bash
   # Create PostgreSQL database
   createdb api_db
   
   # Run migrations
   python manage.py makemigrations
   python manage.py migrate
   ```

6. **Create superuser**
   ```bash
   python manage.py createsuperuser
   ```

### 3. Running the Application

1. **Start Redis** (for Celery)
   ```bash
   redis-server
   ```

2. **Start Celery worker** (in a new terminal)
   ```bash
   celery -A api worker -l info
   ```

3. **Start Django development server**
   ```bash
   python manage.py runserver
   ```

The API will be available at `http://localhost:8000/`

## API Endpoints

### Authentication
- `POST /api/auth/token/` - Get authentication token

### Calls
- `GET /api/calls/` - List calls
- `POST /api/calls/` - Create new call
- `GET /api/calls/{id}/` - Get call details
- `PUT /api/calls/{id}/` - Update call
- `DELETE /api/calls/{id}/` - Delete call
- `GET /api/calls/{id}/download/` - Download recording
- `GET /api/calls/{id}/stream/` - Stream recording
- `GET /api/calls/statistics/` - Get call statistics

### Users
- `GET /api/accounts/users/` - List users
- `POST /api/accounts/users/` - Create user
- `GET /api/accounts/users/me/` - Get current user profile
- `GET /api/accounts/users/{id}/` - Get user details
- `PUT /api/accounts/users/{id}/` - Update user

### Businesses
- `GET /api/accounts/businesses/` - Get business details

## Environment Variables

Create a `.env` file with the following variables:

```env
# Django settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database settings
DB_NAME=api_db
DB_USER=postgres
DB_PASSWORD=password
DB_HOST=localhost
DB_PORT=5432

# AWS S3 settings
AWS_ACCESS_KEY_ID=your-aws-access-key
AWS_SECRET_ACCESS_KEY=your-aws-secret-key
AWS_STORAGE_BUCKET_NAME=call-recordings
AWS_S3_REGION_NAME=us-east-1

# Redis settings
REDIS_URL=redis://localhost:6379/0
```

## Usage Examples

### Creating a Business and User

1. **Create a business through Django admin or shell**
   ```python
   from accounts.models import Business, User
   
   business = Business.objects.create(
       name="My Company",
       subscription_plan="professional"
   )
   
   user = User.objects.create_user(
       username="john_doe",
       email="john@example.com",
       password="password123",
       business=business,
       role="admin"
   )
   ```

2. **Get authentication token**
   ```bash
   curl -X POST http://localhost:8000/api/auth/token/ \
     -H "Content-Type: application/json" \
     -d '{"username": "john_doe", "password": "password123"}'
   ```

3. **Create a call recording**
   ```bash
   curl -X POST http://localhost:8000/api/calls/ \
     -H "Authorization: Token your-token-here" \
     -H "Content-Type: application/json" \
     -d '{
       "phone_number": "+1234567890",
       "direction": "inbound",
       "start_time": "2024-01-01T10:00:00Z",
       "duration": 300,
       "notes": "Customer support call"
     }'
   ```

## Development

### Running Tests
```bash
python manage.py test
```

### Code Formatting
```bash
# Install black for code formatting
pip install black
black .
```

### Database Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

## Deployment

### Production Settings

1. Set `DEBUG=False` in environment variables
2. Configure proper `ALLOWED_HOSTS`
3. Use a production database (PostgreSQL)
4. Set up proper AWS S3 credentials
5. Configure Redis for production
6. Set up Celery with a proper message broker

### Docker Deployment

Create a `Dockerfile` and `docker-compose.yml` for containerized deployment.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is licensed under the MIT License. 