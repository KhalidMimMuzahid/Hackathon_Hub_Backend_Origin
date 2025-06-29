# GraphQL Error Structure - Matching Your REST API

This document explains how the GraphQL error handling has been implemented to match your existing REST API error structure from the `/exceptions/` folder.

## 🏗️ Your Existing Error Structure

### From `app/exceptions/models.py`:
```python
class HubException(Exception):
    def __init__(self, status_code: int, message: str, resolution: str = None):
        self.status_code = status_code
        self.message = message
        self.resolution = resolution

class CustomError(HubException):
    # Your main error class

class ExceptionContent():
    is_success: bool = False
    error: Any = None
    def __init__(self, message: str, resolution: str = "No resolution provided"):
        self.error = {
            "message": message,
            "resolution": resolution,
        }
    def to_dict(self):
        return {"is_success": self.is_success, "error": self.error}
```

### From `app/exceptions/handler.py`:
Your REST API returns errors in this format:
```json
{
  "is_success": false,
  "error": {
    "message": "Phone number must be exactly 14 digits and start with +880",
    "resolution": "Please provide a valid phone number"
  }
}
```

## 🔄 GraphQL Implementation - Matching Your Structure

### 1. Error Handler (`app/graphqlSchema/error_handler.py`)

**Key Features:**
- Uses your existing `ExceptionContent` class
- Handles same error types as your REST API
- Maintains `is_success: false` structure
- Preserves resolution messages

**Error Conversion:**
```python
def format_hub_exception(error: HubException) -> Dict[str, Any]:
    # Create ExceptionContent to match REST API error format
    exception_content = ExceptionContent(
        message=error.message,
        resolution=error.resolution or "No resolution provided"
    )
    
    return {
        "message": error.message,
        "extensions": {
            "code": error.status_code,
            "is_success": False,
            "error": exception_content.error,  # Same structure as REST API
            "resolution": error.resolution or "No resolution provided"
        }
    }
```

### 2. GraphQL Error Types (`app/graphqlSchema/error_types.py`)

**Matching Your Structure:**
```python
@strawberry.type
class GraphQLErrorResponse:
    is_success: bool = False
    error: GraphQLErrorDetail
    
    @classmethod
    def from_hub_exception(cls, exception: HubException):
        return cls(
            is_success=False,
            error=GraphQLErrorDetail(
                message=exception.message,
                resolution=exception.resolution or "No resolution provided"
            )
        )
```

### 3. Resolver Error Handling

**Same Validation Logic:**
```python
def validate_signup_input(input: SignUpInput):
    if len(input.phone) != 14 or not input.phone.startswith("+880"):
        raise CustomError(
            status_code=422, 
            message="Phone number must be exactly 14 digits and start with +880",
            resolution="Please provide a valid phone number in format +880XXXXXXXXXX"
        )
```

**GraphQL Error Format:**
```python
except CustomError as e:
    raise strawberry.exceptions.GraphQLError(
        message=e.message,
        extensions={
            "code": e.status_code,
            "is_success": False,
            "error": {
                "message": e.message,
                "resolution": e.resolution or "No resolution provided"
            }
        }
    )
```

## 📊 Error Response Comparison

### REST API Error Response:
```json
{
  "is_success": false,
  "error": {
    "message": "Phone number must be exactly 14 digits and start with +880",
    "resolution": "Please provide a valid phone number in format +880XXXXXXXXXX"
  }
}
```

### GraphQL Error Response (matching structure):
```json
{
  "data": null,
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
  ]
}
```

## ✅ Benefits of This Approach

1. **Consistency**: Same error structure across REST and GraphQL
2. **Reusability**: Uses your existing `CustomError` and `ExceptionContent` classes
3. **Maintainability**: Single source of truth for error handling
4. **Familiarity**: Frontend developers see consistent error format
5. **Resolution Messages**: Maintains your helpful resolution field
6. **Status Codes**: Preserves HTTP status codes in GraphQL extensions

## 🔧 Error Types Handled

1. **CustomError/HubException**: Your business logic errors
2. **SQLAlchemyError**: Database errors (same extraction logic as REST)
3. **Validation Errors**: Input validation failures
4. **Authentication Errors**: JWT token issues
5. **Generic Errors**: Unexpected exceptions

All errors maintain the same `is_success: false` and `error: {message, resolution}` structure that your REST API uses.

## 🎯 Result

Your GraphQL API now has error handling that perfectly matches your existing REST API structure, ensuring consistency across your entire application!
