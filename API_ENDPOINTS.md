# DealWitIt API - Endpoints Documentation

## ✅ Server Status

- **Status**: Running
- **Port**: 8005
- **Base URL**: http://localhost:8005
- **API Documentation**: http://localhost:8005/docs
- **OpenAPI Spec**: http://localhost:8005/openapi.json

---

## 📋 Available Endpoints

### Authentication Endpoints (`/api/v1/auth/`)

#### User Registration & Login
- **POST** `/api/v1/auth/register` - Register a new user account
- **POST** `/api/v1/auth/login` - User login (returns access & refresh tokens)
- **POST** `/api/v1/auth/refresh` - Refresh access token

#### OAuth & Guest Access
- **GET** `/api/v1/auth/google/authorize` - Initiate Google OAuth flow
- **GET** `/api/v1/auth/google/callback` - Handle Google OAuth callback
- **POST** `/api/v1/auth/guest` - Create temporary guest account

### Reports Endpoints (`/api/v1/reports/`)

#### Report Management
- **POST** `/api/v1/reports/draft` - Create a new draft report
- **GET** `/api/v1/reports` - List all reports
- **GET** `/api/v1/reports/{report_id}` - Get specific report details
- **DELETE** `/api/v1/reports/{report_id}` - Delete a report

#### Report Generation & Analysis
- **POST** `/api/v1/reports/{report_id}/upload_context_file` - Upload additional context files
- **POST** `/api/v1/reports/{report_id}/generate` - Generate full cultural analysis (streaming)
- **GET** `/api/v1/reports/{report_id}/download-pdf` - Download PDF report

#### Interactive AI
- **POST** `/api/v1/reports/{report_id}/chat` - Chat with AI analyst about the report

### Health & Utilities

- **GET** `/api/v1/health/` - Health check endpoint
- **GET** `/api/v1/utils/favicon` - Get brand favicon

---

## 🧪 Testing the APIs

### Test Health Check
```bash
curl http://localhost:8005/api/v1/health/
```

### Create a Draft Report
```bash
curl -X POST http://localhost:8005/api/v1/reports/draft
```

### Register a User
```bash
curl -X POST http://localhost:8005/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com", "password": "testpass123"}'
```

### Create Guest Account
```bash
curl -X POST http://localhost:8005/api/v1/auth/guest
```

### List All Reports
```bash
curl http://localhost:8005/api/v1/reports
```

---

## 📖 Interactive Documentation

Visit **http://localhost:8005/docs** in your browser to access the Swagger UI where you can:
- See all available endpoints
- Test endpoints interactively
- View request/response schemas
- Try out API calls directly from the browser

---

## 🎯 Key Features

### Cultural Due Diligence Analysis
The platform analyzes brand acquisitions using:
- **Qloo Taste AI™** - Cultural taste analysis
- **Google Gemini** - AI-powered strategic insights
- **Tavily Search** - Real-time web research

### Report Generation Flow
1. Create draft report → `/api/v1/reports/draft`
2. (Optional) Upload context files → `/api/v1/reports/{id}/upload_context_file`
3. Generate analysis → `/api/v1/reports/{id}/generate` (streaming)
4. View results → `/api/v1/reports/{id}`
5. Download PDF → `/api/v1/reports/{id}/download-pdf`
6. Chat with AI → `/api/v1/reports/{id}/chat`

### Authentication Methods
- Email/Password registration and login
- Google OAuth integration
- Guest mode (no registration required)

---

## 🔐 Authentication

Most endpoints require authentication. After login, you'll receive tokens:

```json
{
  "access_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "refresh_token": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "token_type": "bearer"
}
```

Include the access token in subsequent requests:
```bash
curl -H "Authorization: Bearer YOUR_ACCESS_TOKEN" http://localhost:8005/api/v1/reports
```

---

## ✅ Setup Complete!

Your DealWitIt backend is now fully operational on **port 8005**.

Next steps:
1. Visit http://localhost:8005/docs to explore the API
2. Test creating a draft report
3. Set up the frontend (if available) to connect to this backend
4. Add your actual API keys to `backend/.env` for full functionality

**Note**: Some features (like report generation) require valid API keys for Qloo, Gemini, and Tavily services.

