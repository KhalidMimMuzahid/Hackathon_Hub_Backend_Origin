# GraphQL Examples for User Authentication

This document provides examples of how to use the GraphQL resolvers for user signup and signin.

## GraphQL Endpoint

- **URL**: http://localhost:8000/graphql
- **Playground**: http://localhost:8000/graphql (interactive GraphQL IDE)

## Mutations

### 1. User Signup

```graphql
mutation SignUp($input: SignUpInput!) {
  signUp(input: $input) {
    id
    userName
    name
    photoUrl
    role
    points
    rankLevel
    accessToken
    message
  }
}
```

**Variables:**
```json
{
  "input": {
    "phone": "+8801234567890",
    "name": "John Doe",
    "password": "securepassword123"
  }
}
```

**Expected Response:**
```json
{
  "data": {
    "signUp": {
      "id": 1,
      "userName": "johndoe1234",
      "name": "John Doe",
      "photoUrl": null,
      "role": "user",
      "points": 0,
      "rankLevel": 1,
      "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "message": "User has registered successfully"
    }
  }
}
```

### 2. User Signin

```graphql
mutation SignIn($input: SignInInput!) {
  signIn(input: $input) {
    id
    name
    role
    photoUrl
    accessToken
    message
  }
}
```

**Variables (using phone):**
```json
{
  "input": {
    "phoneOrUserName": "+8801234567890",
    "password": "securepassword123"
  }
}
```

**Variables (using username):**
```json
{
  "input": {
    "phoneOrUserName": "johndoe1234",
    "password": "securepassword123"
  }
}
```

**Expected Response:**
```json
{
  "data": {
    "signIn": {
      "id": 1,
      "name": "John Doe",
      "role": "user",
      "photoUrl": null,
      "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "message": "Login successful"
    }
  }
}
```

## Queries (Require Authentication)

### 1. Get User Profile by ID

```graphql
query GetUserProfile($id: Int!) {
  userProfile(id: $id) {
    id
    userName
    name
    photoUrl
    role
    points
    rankLevel
  }
}
```

**Variables:**
```json
{
  "id": 1
}
```

**Headers:**
```json
{
  "Authorization": "Bearer YOUR_ACCESS_TOKEN_HERE"
}
```

### 2. Get Current User Profile

```graphql
query Me {
  me {
    id
    userName
    name
    photoUrl
    role
    points
    rankLevel
  }
}
```

**Headers:**
```json
{
  "Authorization": "Bearer YOUR_ACCESS_TOKEN_HERE"
}
```

## Error Handling

### Validation Errors

If validation fails, you'll receive an error response:

```json
{
  "errors": [
    {
      "message": "Phone number must be exactly 14 digits and start with +880",
      "extensions": {
        "code": 422,
        "resolution": null
      }
    }
  ],
  "data": null
}
```

### Authentication Errors

For protected queries without proper authentication:

```json
{
  "errors": [
    {
      "message": "Authentication required"
    }
  ],
  "data": null
}
```

## Validation Rules

### Signup Validation
- **Phone**: Must be exactly 14 digits and start with "+880"
- **Name**: Must be between 2 and 100 characters
- **Password**: Must be at least 6 characters long

### Signin Validation
- **phoneOrUserName**: Must be at least 4 characters
- **Password**: Must be at least 6 characters

## Testing with curl

### Signup Example
```bash
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -d '{
    "query": "mutation SignUp($input: SignUpInput!) { signUp(input: $input) { id userName name role accessToken message } }",
    "variables": {
      "input": {
        "phone": "+8801234567890",
        "name": "John Doe",
        "password": "securepassword123"
      }
    }
  }'
```

### Signin Example
```bash
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -d '{
    "query": "mutation SignIn($input: SignInInput!) { signIn(input: $input) { id name role accessToken message } }",
    "variables": {
      "input": {
        "phoneOrUserName": "+8801234567890",
        "password": "securepassword123"
      }
    }
  }'
```

### Authenticated Query Example
```bash
curl -X POST http://localhost:8000/graphql \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN_HERE" \
  -d '{
    "query": "query Me { me { id userName name role points rankLevel } }"
  }'
```
