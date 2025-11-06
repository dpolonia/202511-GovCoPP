# API Documentation

## Overview

This document describes the RESTful API endpoints for GovCoPP.

## Base URL

```
Development: http://localhost:8080/api
Staging: https://staging-api.govcopp.example.gov/api
Production: https://api.govcopp.example.gov/api
```

## Authentication

All authenticated endpoints require a JWT token in the Authorization header:

```
Authorization: Bearer <token>
```

### Obtaining a Token

```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.gov",
  "password": "password"
}
```

**Response:**
```json
{
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expiresIn": 86400,
  "user": {
    "id": 1,
    "email": "user@example.gov",
    "name": "John Doe",
    "role": "user"
  }
}
```

### Refreshing a Token

```http
POST /api/auth/refresh
Content-Type: application/json

{
  "refreshToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
}
```

## Common Response Formats

### Success Response

```json
{
  "status": "success",
  "data": {
    // Response data
  }
}
```

### Error Response

```json
{
  "status": "error",
  "message": "Error description",
  "code": "ERROR_CODE",
  "details": {
    // Additional error details (optional)
  }
}
```

### Paginated Response

```json
{
  "status": "success",
  "data": [
    // Array of items
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 100,
    "totalPages": 5,
    "hasNext": true,
    "hasPrev": false
  }
}
```

## Status Codes

| Code | Description |
|------|-------------|
| 200  | OK - Request succeeded |
| 201  | Created - Resource created successfully |
| 204  | No Content - Request succeeded with no response body |
| 400  | Bad Request - Invalid request parameters |
| 401  | Unauthorized - Authentication required |
| 403  | Forbidden - Insufficient permissions |
| 404  | Not Found - Resource not found |
| 409  | Conflict - Resource conflict (e.g., duplicate) |
| 422  | Unprocessable Entity - Validation error |
| 429  | Too Many Requests - Rate limit exceeded |
| 500  | Internal Server Error - Server error |
| 503  | Service Unavailable - Service temporarily unavailable |

## API Endpoints

### Authentication

#### Register User

```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "newuser@example.gov",
  "password": "SecurePassword123!",
  "name": "Jane Doe",
  "organization": "Department of Example"
}
```

**Response:** 201 Created
```json
{
  "status": "success",
  "data": {
    "id": 2,
    "email": "newuser@example.gov",
    "name": "Jane Doe",
    "role": "user"
  }
}
```

#### Login

See [Obtaining a Token](#obtaining-a-token)

#### Logout

```http
POST /api/auth/logout
Authorization: Bearer <token>
```

**Response:** 204 No Content

#### Get Current User

```http
GET /api/auth/me
Authorization: Bearer <token>
```

**Response:** 200 OK
```json
{
  "status": "success",
  "data": {
    "id": 1,
    "email": "user@example.gov",
    "name": "John Doe",
    "role": "user",
    "organization": "Department of Example",
    "createdAt": "2025-01-01T00:00:00Z"
  }
}
```

### Users

#### List Users

```http
GET /api/users?page=1&limit=20&sort=name&order=asc&search=john
Authorization: Bearer <token>
```

**Query Parameters:**
- `page` (optional): Page number (default: 1)
- `limit` (optional): Items per page (default: 20, max: 100)
- `sort` (optional): Sort field (default: createdAt)
- `order` (optional): Sort order: asc|desc (default: desc)
- `search` (optional): Search query
- `role` (optional): Filter by role
- `status` (optional): Filter by status

**Response:** 200 OK
```json
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "email": "user@example.gov",
      "name": "John Doe",
      "role": "user",
      "status": "active",
      "createdAt": "2025-01-01T00:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 45,
    "totalPages": 3,
    "hasNext": true,
    "hasPrev": false
  }
}
```

#### Get User

```http
GET /api/users/:id
Authorization: Bearer <token>
```

**Response:** 200 OK
```json
{
  "status": "success",
  "data": {
    "id": 1,
    "email": "user@example.gov",
    "name": "John Doe",
    "role": "user",
    "status": "active",
    "organization": "Department of Example",
    "createdAt": "2025-01-01T00:00:00Z",
    "updatedAt": "2025-01-15T00:00:00Z"
  }
}
```

#### Create User

```http
POST /api/users
Authorization: Bearer <token>
Content-Type: application/json

{
  "email": "newuser@example.gov",
  "password": "SecurePassword123!",
  "name": "Jane Doe",
  "role": "user",
  "organization": "Department of Example"
}
```

**Response:** 201 Created

#### Update User

```http
PATCH /api/users/:id
Authorization: Bearer <token>
Content-Type: application/json

{
  "name": "Jane Smith",
  "organization": "Updated Department"
}
```

**Response:** 200 OK

#### Delete User

```http
DELETE /api/users/:id
Authorization: Bearer <token>
```

**Response:** 204 No Content

### Example Resource: Documents

#### List Documents

```http
GET /api/documents?page=1&limit=20&type=pdf&status=published
Authorization: Bearer <token>
```

**Response:** 200 OK
```json
{
  "status": "success",
  "data": [
    {
      "id": 1,
      "title": "Annual Report 2025",
      "type": "pdf",
      "status": "published",
      "url": "https://storage.example.gov/documents/report-2025.pdf",
      "size": 2048576,
      "createdBy": {
        "id": 1,
        "name": "John Doe"
      },
      "createdAt": "2025-01-01T00:00:00Z"
    }
  ],
  "pagination": {
    "page": 1,
    "limit": 20,
    "total": 150,
    "totalPages": 8,
    "hasNext": true,
    "hasPrev": false
  }
}
```

#### Upload Document

```http
POST /api/documents
Authorization: Bearer <token>
Content-Type: multipart/form-data

file: [binary data]
title: Annual Report 2025
description: Financial report for fiscal year 2025
type: pdf
tags: finance,annual,2025
```

**Response:** 201 Created
```json
{
  "status": "success",
  "data": {
    "id": 1,
    "title": "Annual Report 2025",
    "type": "pdf",
    "status": "draft",
    "url": "https://storage.example.gov/documents/report-2025.pdf",
    "size": 2048576,
    "createdAt": "2025-01-01T00:00:00Z"
  }
}
```

## Rate Limiting

API requests are rate-limited to prevent abuse:

- **Authenticated users:** 1000 requests per 15 minutes
- **Unauthenticated users:** 100 requests per 15 minutes

Rate limit information is included in response headers:

```
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 999
X-RateLimit-Reset: 1609459200
```

When rate limit is exceeded:

```json
{
  "status": "error",
  "message": "Rate limit exceeded",
  "code": "RATE_LIMIT_EXCEEDED",
  "retryAfter": 60
}
```

## Webhooks

GovCoPP can send webhooks for specific events.

### Webhook Events

- `user.created` - New user registered
- `user.updated` - User information updated
- `user.deleted` - User deleted
- `document.created` - New document uploaded
- `document.published` - Document published

### Webhook Payload

```json
{
  "event": "user.created",
  "timestamp": "2025-01-01T00:00:00Z",
  "data": {
    "id": 1,
    "email": "user@example.gov",
    "name": "John Doe"
  }
}
```

### Webhook Signature

Webhooks include a signature in the `X-Webhook-Signature` header for verification:

```
X-Webhook-Signature: sha256=abc123...
```

Verify the signature:

```typescript
const crypto = require('crypto');

function verifyWebhook(payload, signature, secret) {
  const hash = crypto
    .createHmac('sha256', secret)
    .update(payload)
    .digest('hex');

  return `sha256=${hash}` === signature;
}
```

## Error Codes

| Code | Description |
|------|-------------|
| `VALIDATION_ERROR` | Request validation failed |
| `AUTHENTICATION_REQUIRED` | Authentication token missing |
| `INVALID_TOKEN` | Authentication token invalid or expired |
| `INSUFFICIENT_PERMISSIONS` | User lacks required permissions |
| `RESOURCE_NOT_FOUND` | Requested resource not found |
| `DUPLICATE_RESOURCE` | Resource already exists |
| `RATE_LIMIT_EXCEEDED` | Too many requests |
| `INTERNAL_ERROR` | Internal server error |
| `SERVICE_UNAVAILABLE` | Service temporarily unavailable |

## Pagination

List endpoints support pagination with the following query parameters:

- `page`: Page number (starts at 1)
- `limit`: Number of items per page (max 100)

Example:
```
GET /api/users?page=2&limit=50
```

## Filtering

List endpoints support filtering with query parameters:

```
GET /api/users?role=admin&status=active
```

## Sorting

List endpoints support sorting:

```
GET /api/users?sort=name&order=asc
```

- `sort`: Field to sort by
- `order`: Sort direction (asc or desc)

## Searching

List endpoints support full-text search:

```
GET /api/users?search=john+doe
```

## Field Selection

Request specific fields using the `fields` parameter:

```
GET /api/users/1?fields=id,name,email
```

## API Versioning

The API uses URL versioning:

```
/api/v1/users
/api/v2/users
```

Current version: v1 (default)

## CORS

CORS is enabled for the following origins:
- Development: `http://localhost:3000`
- Production: `https://app.govcopp.example.gov`

## Security Best Practices

1. **Always use HTTPS** in production
2. **Store tokens securely** (httpOnly cookies or secure storage)
3. **Validate input** on both client and server
4. **Handle errors gracefully** without exposing sensitive information
5. **Implement rate limiting** to prevent abuse
6. **Use strong passwords** and enforce password policies
7. **Enable MFA** for privileged accounts
8. **Monitor API usage** for suspicious activity

## SDK/Client Libraries

Official client libraries:

- **JavaScript/TypeScript:** `npm install @govcopp/client`
- **Python:** `pip install govcopp-client`
- **Java:** Coming soon

Example usage:

```typescript
import { GovCoPPClient } from '@govcopp/client';

const client = new GovCoPPClient({
  baseUrl: 'https://api.govcopp.example.gov',
  apiKey: 'your-api-key'
});

const users = await client.users.list({ page: 1, limit: 20 });
```

## Changelog

| Version | Date | Changes |
|---------|------|---------|
| 1.0.0 | 2025-11-06 | Initial API release |

## Support

For API support:
- Email: api-support@example.gov
- Documentation: https://docs.govcopp.example.gov
- Status: https://status.govcopp.example.gov

## Rate Limit Increase Requests

To request a rate limit increase, contact api-support@example.gov with:
- Your use case
- Expected request volume
- Business justification
