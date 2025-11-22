# Frontend Integration Guide - React.js with Django Backend

## Overview

This document provides a comprehensive guide for implementing a React.js frontend that integrates with the Django call recording backend API. The backend provides a multi-tenant system for managing call recordings with business-level isolation.

## Backend Architecture Summary

### Core Components
- **Multi-tenant Architecture**: Business-based data isolation
- **Authentication**: Token-based authentication
- **File Storage**: AWS S3 integration for call recordings
- **Background Processing**: Celery for audio processing
- **RESTful API**: Complete CRUD operations with filtering and search

### Data Models
- **Business**: Multi-tenant container with subscription plans
- **User**: Role-based users (Admin, Manager, Agent) with business association
- **Call**: Call records with metadata and status tracking
- **CallTag**: Tagging system for call categorization
- **CallRecording**: Audio file storage and metadata

## API Base Configuration

### Base URL
```
http://localhost:8000
```

### Authentication
- **Type**: Token Authentication
- **Header**: `Authorization: Token <your-token>`
- **Token Endpoint**: `POST /api/auth/token/`

### CORS Configuration
The backend is configured to allow requests from:
- `http://localhost:3000`
- `http://127.0.0.1:3000`

## API Endpoints Reference

### 1. Authentication

#### Get Authentication Token
```http
POST /api/auth/token/
Content-Type: application/json

{
  "username": "your_username",
  "password": "your_password"
}
```

**Response:**
```json
{
  "token": "your-auth-token-here"
}
```

### 2. User Management

#### Get Current User Profile
```http
GET /api/accounts/users/me/
Authorization: Token <your-token>
```

**Response:**
```json
{
  "id": "uuid",
  "username": "john_doe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "phone": "+1234567890",
  "role": "admin",
  "is_recording_enabled": true,
  "business_name": "My Company",
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-01-01T10:00:00Z"
}
```

#### List Users (Business Members)
```http
GET /api/accounts/users/
Authorization: Token <your-token>
```

#### Create User
```http
POST /api/accounts/users/
Authorization: Token <your-token>
Content-Type: application/json

{
  "username": "new_user",
  "email": "newuser@example.com",
  "password": "password123",
  "first_name": "Jane",
  "last_name": "Smith",
  "phone": "+1234567890",
  "role": "agent",
  "is_recording_enabled": true
}
```

### 3. Business Management

#### Get Business Details
```http
GET /api/accounts/businesses/
Authorization: Token <your-token>
```

**Response:**
```json
{
  "id": "uuid",
  "name": "My Company",
  "subscription_plan": "enterprise",
  "storage_limit": 10737418240,
  "storage_used": 5368709120,
  "is_active": true,
  "users_count": 5,
  "created_at": "2024-01-01T10:00:00Z"
}
```

### 4. Call Management

#### List Calls
```http
GET /api/calls/
Authorization: Token <your-token>
```

**Query Parameters:**
- `page`: Page number for pagination
- `search`: Search across phone_number, notes, user names
- `direction`: Filter by direction (inbound/outbound)
- `status`: Filter by status (recording/processing/completed/failed)
- `start_date`: Filter calls from this date (ISO format)
- `end_date`: Filter calls until this date (ISO format)
- `min_duration`: Minimum call duration in seconds
- `max_duration`: Maximum call duration in seconds
- `user`: Filter by user ID
- `tags`: Filter by tag name (contains)
- `ordering`: Sort by field (e.g., `-created_at`, `start_time`)

**Response:**
```json
{
  "count": 150,
  "next": "http://localhost:8000/api/calls/?page=2",
  "previous": null,
  "results": [
    {
      "id": "uuid",
      "phone_number": "+1234567890",
      "direction": "inbound",
      "duration": 300,
      "start_time": "2024-01-01T10:00:00Z",
      "status": "completed",
      "user_name": "John Doe",
      "tags": ["support", "urgent"],
      "file_size": 5242880
    }
  ]
}
```

#### Get Call Details
```http
GET /api/calls/{call_id}/
Authorization: Token <your-token>
```

**Response:**
```json
{
  "id": "uuid",
  "phone_number": "+1234567890",
  "direction": "inbound",
  "duration": 300,
  "file_path": "recordings/call_123.wav",
  "file_size": 5242880,
  "start_time": "2024-01-01T10:00:00Z",
  "end_time": "2024-01-01T10:05:00Z",
  "status": "completed",
  "notes": "Customer support call about billing",
  "created_at": "2024-01-01T10:00:00Z",
  "updated_at": "2024-01-01T10:05:00Z",
  "tags": [
    {"id": "uuid", "name": "support"},
    {"id": "uuid", "name": "urgent"}
  ],
  "recording": {
    "id": "uuid",
    "file": "https://s3.amazonaws.com/bucket/recordings/call_123.wav",
    "file_format": "wav",
    "sample_rate": 8000,
    "channels": 1,
    "bitrate": 128
  },
  "user_name": "John Doe"
}
```

#### Create Call
```http
POST /api/calls/
Authorization: Token <your-token>
Content-Type: application/json

{
  "phone_number": "+1234567890",
  "direction": "inbound",
  "start_time": "2024-01-01T10:00:00Z",
  "duration": 300,
  "notes": "Customer support call",
  "tag_names": ["support", "urgent"]
}
```

#### Update Call
```http
PUT /api/calls/{call_id}/
Authorization: Token <your-token>
Content-Type: application/json

{
  "notes": "Updated notes",
  "tag_names": ["support", "resolved"]
}
```

#### Delete Call
```http
DELETE /api/calls/{call_id}/
Authorization: Token <your-token>
```

### 5. Call Recording Operations

#### Download Call Recording
```http
GET /api/calls/{call_id}/download/
Authorization: Token <your-token>
```

**Response:**
```json
{
  "download_url": "https://s3.amazonaws.com/bucket/recordings/call_123.wav?signature=..."
}
```

#### Stream Call Recording
```http
GET /api/calls/{call_id}/stream/
Authorization: Token <your-token>
```

**Response:**
```json
{
  "stream_url": "https://s3.amazonaws.com/bucket/recordings/call_123.wav?signature=..."
}
```

### 6. Analytics & Statistics

#### Get Call Statistics
```http
GET /api/calls/statistics/
Authorization: Token <your-token>
```

**Query Parameters:**
- `days`: Number of days to analyze (default: 30)

**Response:**
```json
{
  "total_calls": 150,
  "inbound_calls": 100,
  "outbound_calls": 50,
  "total_duration": 45000,
  "average_duration": 300,
  "storage_used": 5368709120,
  "calls_by_day": [
    {
      "date": "2024-01-01",
      "count": 5
    }
  ],
  "calls_by_user": [
    {
      "user__username": "john_doe",
      "user__first_name": "John",
      "user__last_name": "Doe",
      "count": 25
    }
  ]
}
```

## React.js Implementation Guide

### 1. Project Setup

#### Create React App
```bash
npx create-react-app call-recording-frontend
cd call-recording-frontend
npm install axios react-router-dom @mui/material @emotion/react @emotion/styled
```

#### Environment Configuration
Create `.env` file:
```env
REACT_APP_API_BASE_URL=http://localhost:8000
REACT_APP_S3_BUCKET=your-s3-bucket-name
```

### 2. API Service Layer

#### Create API Service (`src/services/api.js`)
```javascript
import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL;

// Create axios instance
const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor to add auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('authToken');
    if (token) {
      config.headers.Authorization = `Token ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('authToken');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;
```

#### Authentication Service (`src/services/auth.js`)
```javascript
import api from './api';

export const authService = {
  login: async (username, password) => {
    const response = await api.post('/api/auth/token/', {
      username,
      password,
    });
    const { token } = response.data;
    localStorage.setItem('authToken', token);
    return token;
  },

  logout: () => {
    localStorage.removeItem('authToken');
  },

  getCurrentUser: async () => {
    const response = await api.get('/api/accounts/users/me/');
    return response.data;
  },

  isAuthenticated: () => {
    return !!localStorage.getItem('authToken');
  },
};
```

#### Calls Service (`src/services/calls.js`)
```javascript
import api from './api';

export const callsService = {
  getCalls: async (params = {}) => {
    const response = await api.get('/api/calls/', { params });
    return response.data;
  },

  getCall: async (id) => {
    const response = await api.get(`/api/calls/${id}/`);
    return response.data;
  },

  createCall: async (callData) => {
    const response = await api.post('/api/calls/', callData);
    return response.data;
  },

  updateCall: async (id, callData) => {
    const response = await api.put(`/api/calls/${id}/`, callData);
    return response.data;
  },

  deleteCall: async (id) => {
    await api.delete(`/api/calls/${id}/`);
  },

  getCallStatistics: async (days = 30) => {
    const response = await api.get('/api/calls/statistics/', {
      params: { days },
    });
    return response.data;
  },

  downloadRecording: async (id) => {
    const response = await api.get(`/api/calls/${id}/download/`);
    return response.data.download_url;
  },

  streamRecording: async (id) => {
    const response = await api.get(`/api/calls/${id}/stream/`);
    return response.data.stream_url;
  },
};
```

### 3. React Components

#### Authentication Context (`src/contexts/AuthContext.js`)
```javascript
import React, { createContext, useContext, useState, useEffect } from 'react';
import { authService } from '../services/auth';

const AuthContext = createContext();

export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (authService.isAuthenticated()) {
      authService.getCurrentUser()
        .then(setUser)
        .catch(() => authService.logout())
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, []);

  const login = async (username, password) => {
    await authService.login(username, password);
    const userData = await authService.getCurrentUser();
    setUser(userData);
  };

  const logout = () => {
    authService.logout();
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => useContext(AuthContext);
```

#### Login Component (`src/components/Login.js`)
```javascript
import React, { useState } from 'react';
import { useAuth } from '../contexts/AuthContext';
import { useNavigate } from 'react-router-dom';
import {
  Box,
  TextField,
  Button,
  Typography,
  Container,
  Alert,
} from '@mui/material';

const Login = () => {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const { login } = useAuth();
  const navigate = useNavigate();

  const handleSubmit = async (e) => {
    e.preventDefault();
    try {
      await login(username, password);
      navigate('/dashboard');
    } catch (err) {
      setError('Invalid credentials');
    }
  };

  return (
    <Container maxWidth="sm">
      <Box sx={{ mt: 8, display: 'flex', flexDirection: 'column', alignItems: 'center' }}>
        <Typography component="h1" variant="h5">
          Sign in
        </Typography>
        <Box component="form" onSubmit={handleSubmit} sx={{ mt: 1 }}>
          {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}
          <TextField
            margin="normal"
            required
            fullWidth
            label="Username"
            value={username}
            onChange={(e) => setUsername(e.target.value)}
          />
          <TextField
            margin="normal"
            required
            fullWidth
            label="Password"
            type="password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
          />
          <Button
            type="submit"
            fullWidth
            variant="contained"
            sx={{ mt: 3, mb: 2 }}
          >
            Sign In
          </Button>
        </Box>
      </Box>
    </Container>
  );
};

export default Login;
```

#### Calls List Component (`src/components/CallsList.js`)
```javascript
import React, { useState, useEffect } from 'react';
import {
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Chip,
  IconButton,
  TextField,
  Box,
  FormControl,
  InputLabel,
  Select,
  MenuItem,
  Pagination,
} from '@mui/material';
import { PlayArrow, Download } from '@mui/icons-material';
import { callsService } from '../services/calls';

const CallsList = () => {
  const [calls, setCalls] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    search: '',
    direction: '',
    status: '',
    page: 1,
  });
  const [pagination, setPagination] = useState({});

  useEffect(() => {
    loadCalls();
  }, [filters]);

  const loadCalls = async () => {
    try {
      setLoading(true);
      const data = await callsService.getCalls(filters);
      setCalls(data.results);
      setPagination({
        count: data.count,
        next: data.next,
        previous: data.previous,
      });
    } catch (error) {
      console.error('Error loading calls:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDownload = async (callId) => {
    try {
      const downloadUrl = await callsService.downloadRecording(callId);
      window.open(downloadUrl, '_blank');
    } catch (error) {
      console.error('Error downloading recording:', error);
    }
  };

  const handlePlay = async (callId) => {
    try {
      const streamUrl = await callsService.streamRecording(callId);
      // Implement audio player with streamUrl
      console.log('Stream URL:', streamUrl);
    } catch (error) {
      console.error('Error streaming recording:', error);
    }
  };

  return (
    <Box>
      <Box sx={{ mb: 3, display: 'flex', gap: 2 }}>
        <TextField
          label="Search"
          value={filters.search}
          onChange={(e) => setFilters({ ...filters, search: e.target.value, page: 1 })}
        />
        <FormControl sx={{ minWidth: 120 }}>
          <InputLabel>Direction</InputLabel>
          <Select
            value={filters.direction}
            label="Direction"
            onChange={(e) => setFilters({ ...filters, direction: e.target.value, page: 1 })}
          >
            <MenuItem value="">All</MenuItem>
            <MenuItem value="inbound">Inbound</MenuItem>
            <MenuItem value="outbound">Outbound</MenuItem>
          </Select>
        </FormControl>
        <FormControl sx={{ minWidth: 120 }}>
          <InputLabel>Status</InputLabel>
          <Select
            value={filters.status}
            label="Status"
            onChange={(e) => setFilters({ ...filters, status: e.target.value, page: 1 })}
          >
            <MenuItem value="">All</MenuItem>
            <MenuItem value="recording">Recording</MenuItem>
            <MenuItem value="processing">Processing</MenuItem>
            <MenuItem value="completed">Completed</MenuItem>
            <MenuItem value="failed">Failed</MenuItem>
          </Select>
        </FormControl>
      </Box>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Phone Number</TableCell>
              <TableCell>Direction</TableCell>
              <TableCell>Duration</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>User</TableCell>
              <TableCell>Tags</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {calls.map((call) => (
              <TableRow key={call.id}>
                <TableCell>{call.phone_number}</TableCell>
                <TableCell>
                  <Chip
                    label={call.direction}
                    color={call.direction === 'inbound' ? 'primary' : 'secondary'}
                    size="small"
                  />
                </TableCell>
                <TableCell>{Math.floor(call.duration / 60)}:{(call.duration % 60).toString().padStart(2, '0')}</TableCell>
                <TableCell>
                  <Chip
                    label={call.status}
                    color={call.status === 'completed' ? 'success' : 'warning'}
                    size="small"
                  />
                </TableCell>
                <TableCell>{call.user_name}</TableCell>
                <TableCell>
                  {call.tags.map((tag) => (
                    <Chip key={tag} label={tag} size="small" sx={{ mr: 0.5 }} />
                  ))}
                </TableCell>
                <TableCell>
                  <IconButton onClick={() => handlePlay(call.id)}>
                    <PlayArrow />
                  </IconButton>
                  <IconButton onClick={() => handleDownload(call.id)}>
                    <Download />
                  </IconButton>
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>

      {pagination.count > 0 && (
        <Box sx={{ mt: 2, display: 'flex', justifyContent: 'center' }}>
          <Pagination
            count={Math.ceil(pagination.count / 50)}
            page={filters.page}
            onChange={(e, page) => setFilters({ ...filters, page })}
          />
        </Box>
      )}
    </Box>
  );
};

export default CallsList;
```

### 4. App Structure

#### Main App Component (`src/App.js`)
```javascript
import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider, useAuth } from './contexts/AuthContext';
import { ThemeProvider, createTheme } from '@mui/material/styles';
import CssBaseline from '@mui/material/CssBaseline';
import Login from './components/Login';
import Dashboard from './components/Dashboard';
import CallsList from './components/CallsList';
import CallDetail from './components/CallDetail';
import Statistics from './components/Statistics';

const theme = createTheme({
  palette: {
    mode: 'light',
  },
});

const PrivateRoute = ({ children }) => {
  const { user, loading } = useAuth();
  
  if (loading) {
    return <div>Loading...</div>;
  }
  
  return user ? children : <Navigate to="/login" />;
};

const App = () => {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <AuthProvider>
        <Router>
          <Routes>
            <Route path="/login" element={<Login />} />
            <Route
              path="/dashboard"
              element={
                <PrivateRoute>
                  <Dashboard />
                </PrivateRoute>
              }
            />
            <Route
              path="/calls"
              element={
                <PrivateRoute>
                  <CallsList />
                </PrivateRoute>
              }
            />
            <Route
              path="/calls/:id"
              element={
                <PrivateRoute>
                  <CallDetail />
                </PrivateRoute>
              }
            />
            <Route
              path="/statistics"
              element={
                <PrivateRoute>
                  <Statistics />
                </PrivateRoute>
              }
            />
            <Route path="/" element={<Navigate to="/dashboard" />} />
          </Routes>
        </Router>
      </AuthProvider>
    </ThemeProvider>
  );
};

export default App;
```

## Error Handling

### Common HTTP Status Codes
- `200`: Success
- `201`: Created
- `400`: Bad Request (validation errors)
- `401`: Unauthorized (invalid/missing token)
- `403`: Forbidden (insufficient permissions)
- `404`: Not Found
- `500`: Internal Server Error

### Error Response Format
```json
{
  "error": "Error message",
  "detail": "Detailed error information"
}
```

## Security Considerations

1. **Token Storage**: Store authentication tokens securely (localStorage for development, httpOnly cookies for production)
2. **CORS**: Ensure proper CORS configuration for production domains
3. **Input Validation**: Validate all user inputs on both frontend and backend
4. **File Upload**: Implement proper file type and size validation for audio uploads
5. **Rate Limiting**: Implement rate limiting for API endpoints

## Performance Optimization

1. **Pagination**: Use pagination for large datasets
2. **Caching**: Implement caching for frequently accessed data
3. **Lazy Loading**: Load components and data on demand
4. **Image Optimization**: Optimize audio file delivery and streaming
5. **Bundle Optimization**: Use code splitting and tree shaking

## Testing Strategy

1. **Unit Tests**: Test individual components and services
2. **Integration Tests**: Test API integration
3. **E2E Tests**: Test complete user workflows
4. **API Tests**: Test backend endpoints independently

## Deployment Considerations

1. **Environment Variables**: Configure different environments (dev, staging, prod)
2. **Build Optimization**: Optimize React build for production
3. **CDN**: Use CDN for static assets
4. **Monitoring**: Implement error tracking and performance monitoring
5. **SSL**: Use HTTPS in production

## Additional Features to Implement

1. **Real-time Updates**: WebSocket integration for live call status updates
2. **Audio Player**: Custom audio player component for call recordings
3. **File Upload**: Drag-and-drop file upload for call recordings
4. **Export**: Export call data to CSV/Excel
5. **Notifications**: Real-time notifications for call events
6. **Advanced Analytics**: Charts and graphs for call analytics
7. **User Management**: Admin interface for user management
8. **Settings**: User and business settings management

This integration guide provides a solid foundation for building a React.js frontend that fully integrates with the Django call recording backend. The modular approach allows for easy extension and maintenance of the application. 