# GraphQL User Authentication Implementation

This document explains the GraphQL resolvers implementation for user signin and signup that reuses the same logic as the REST API.

## 📁 Files Created/Modified

### New Files:

- `app/graphqlSchema/error_handler.py` - Custom error handling that matches REST API structure
- `app/graphqlSchema/error_types.py` - GraphQL error types matching your existing error structure
- `graphql_examples.md` - Usage examples and documentation
- `GRAPHQL_IMPLEMENTATION.md` - This implementation guide

### Modified Files:

- `app/graphqlSchema/modules/users/types.py` - Enhanced with response types and validation
- `app/graphqlSchema/modules/users/resolvers.py` - Complete rewrite with validation and error handling
- `app/graphqlSchema/schema.py` - Added error handler import

## 🔧 Implementation Details

### 1. GraphQL Types (`types.py`)

**Enhanced Features:**

- Added `SignUpResponse` and `SignInResponse` types that match REST API responses
- Proper typing with `Optional` fields
- Response messages included in types

**Key Types:**

```python
@strawberry.type
class SignUpResponse:
    id: int
    userName: str
    name: str
    photoUrl: Optional[str] = None
    role: UserRoleEnum
    points: int
    rankLevel: int
    access_token: str
    message: str = "User has registered successfully"

@strawberry.type
class SignInResponse:
    id: int
    name: str
    role: UserRoleEnum
    photoUrl: Optional[str] = None
    access_token: str
    message: str = "Login successful"
```

### 2. GraphQL Resolvers (`resolvers.py`)

**Key Features:**

- **Same Validation Logic**: Uses identical validation rules as REST API
- **Same Service Functions**: Calls `create_user()` and `login_user()` services
- **Proper Error Handling**: Converts `CustomError` to GraphQL errors
- **Input Validation**: Phone, name, and password validation
- **Authentication Support**: Includes protected queries

**Validation Functions:**

```python
def validate_signup_input(input: SignUpInput):
    # Phone validation: exactly 14 digits, starts with +880
    # Name validation: 2-100 characters
    # Password validation: minimum 6 characters

def validate_signin_input(input: SignInInput):
    # phoneOrUserName validation: minimum 4 characters
    # Password validation: minimum 6 characters
```

**Mutations:**

- `signUp(input: SignUpInput!)` - User registration
- `signIn(input: SignInInput!)` - User authentication

**Queries (Protected):**

- `userProfile(id: Int!)` - Get user by ID
- `me()` - Get current authenticated user

### 3. Error Handling (`error_handler.py` & `error_types.py`)

**Features:**

- **Matches REST API Structure**: Uses same `ExceptionContent` and error format as your existing REST API
- **Handles All Error Types**: CustomError, HubException, SQLAlchemyError, validation errors
- **Proper GraphQL Format**: Converts exceptions to GraphQL errors with extensions
- **Same Resolution Messages**: Maintains resolution field from your existing error structure

**Error Format (matches your REST API):**

```json
{
  "errors": [
    {
      "message": "Phone number must be exactly 14 digits and start with +880",
      "extensions": {
        "code": 422,
        "is_success": false,
        "error": {
          "message": "Phone number must be exactly 14 digits and start with +880",
          "resolution": "Please provide a valid phone number in format +880XXXXXXXXXX"
        }
      }
    }
  ],
  "data": null
}
```

**Error Types Handled:**

- `CustomError` / `HubException` - Your custom business logic errors
- `SQLAlchemyError` - Database errors (same logic as REST API)
- Validation errors - Input validation failures
- Generic errors - Unexpected exceptions

## 🔄 Logic Reuse

### Service Layer Reuse

Both REST and GraphQL use the same service functions:

- `create_user(db, phone, name, password)` - User creation logic
- `login_user(db, phoneOrUserName, password)` - Authentication logic

### Validation Reuse

GraphQL resolvers implement the same validation rules as REST API:

- Phone number format validation
- Name length validation
- Password strength validation
- Input sanitization

### Authentication Reuse

- Same JWT token generation
- Same password hashing (bcrypt)
- Same user data structure
- Same access token format

## 🧪 Testing Results

### Successful Signup Test:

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

**Response:**

```json
{
  "data": {
    "signUp": {
      "id": 1,
      "userName": "johndoe8795",
      "name": "John Doe",
      "role": "user",
      "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "message": "User has registered successfully"
    }
  }
}
```

### Successful Signin Test:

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

**Response:**

```json
{
  "data": {
    "signIn": {
      "id": 1,
      "name": "John Doe",
      "role": "user",
      "accessToken": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
      "message": "Login successful"
    }
  }
}
```

### Validation Error Test:

Invalid phone number format returns proper error:

```json
{
  "data": null,
  "errors": [
    {
      "message": "Phone number must be exactly 14 digits and start with +880"
    }
  ]
}
```

## ✅ Benefits

1. **Code Reuse**: Same business logic for both REST and GraphQL
2. **Consistency**: Identical validation rules and error messages
3. **Maintainability**: Single source of truth for user authentication
4. **Type Safety**: Strong typing with Strawberry GraphQL
5. **Error Handling**: Proper GraphQL error formatting
6. **Authentication**: JWT token compatibility between REST and GraphQL
7. **Documentation**: Self-documenting GraphQL schema

## 🚀 Usage

1. **Access GraphQL Playground**: http://localhost:8000/graphql
2. **Use the mutations** for signup/signin
3. **Include JWT tokens** in Authorization header for protected queries
4. **Refer to examples** in `graphql_examples.md`

The GraphQL implementation is now fully functional and maintains complete compatibility with the existing REST API logic!
