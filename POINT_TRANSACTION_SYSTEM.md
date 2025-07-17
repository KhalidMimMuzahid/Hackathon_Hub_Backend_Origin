# Point Transaction System Documentation

## Overview

The Point Transaction System is a comprehensive solution for tracking and managing user points in the platform. It provides a complete audit trail of all point-related activities, supports leaderboard functionality, and integrates seamlessly with the existing project and module completion workflow.

## Features

### ✅ Completed Features

1. **Point Transaction Model**
   - Complete audit trail of all point transactions
   - Support for multiple transaction types (module completion, project completion, bonuses, penalties, manual adjustments)
   - Foreign key relationships to users, projects, modules, and submissions
   - Automatic timestamp tracking

2. **Database Integration**
   - Database migration for pointTransactions table
   - Proper indexes for performance optimization
   - Foreign key constraints for data integrity

3. **Service Layer**
   - Point transaction creation and management
   - Automatic user point balance updates
   - Module completion point awards
   - Leaderboard generation (all-time and time-filtered)

4. **API Endpoints**
   - `/point-transactions/my-transactions` - Get current user's transaction history
   - `/point-transactions/user/{id}/transactions` - Get specific user's transactions
   - `/point-transactions/leaderboard` - Get leaderboard with time filtering
   - `/point-transactions/leaderboard/top` - Get top performers
   - `/point-transactions/stats/summary` - Get user point summary

5. **Frontend Integration**
   - Enhanced leaderboard page with time filtering
   - Point transaction history in user profile
   - Updated judge panel with proper status validation
   - RTK Query integration for API calls

6. **Judge Panel Integration**
   - Only pending submissions can be approved/rejected
   - Automatic point transaction creation on approval
   - Clear UI feedback for submission status
   - Prevention of duplicate approvals/rejections

## Architecture

### Database Schema

```sql
CREATE TABLE pointTransactions (
    id SERIAL PRIMARY KEY,
    points INTEGER NOT NULL,
    transactionType transactiontype NOT NULL,
    description TEXT,
    solverUserId INTEGER NOT NULL REFERENCES users(id),
    judgeUserId INTEGER REFERENCES users(id),
    moduleId INTEGER REFERENCES modules(id),
    projectId INTEGER REFERENCES projects(id),
    submissionForModuleId INTEGER REFERENCES submissionForModules(id),
    createdAt TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updatedAt TIMESTAMP WITH TIME ZONE
);
```

### Transaction Types

- `module_completion` - Points awarded for completing a module
- `project_completion` - Points awarded for completing an entire project
- `bonus_award` - Additional bonus points
- `penalty_deduction` - Point deductions for violations
- `manual_adjustment` - Manual point adjustments by administrators

### API Structure

```
/api/v1/point-transactions/
├── my-transactions          # GET - Current user's transactions
├── user/{id}/transactions   # GET - Specific user's transactions
├── leaderboard             # GET - Leaderboard with filtering
├── leaderboard/top         # GET - Top performers
└── stats/summary           # GET - User point summary
```

## Usage Examples

### Creating a Point Transaction

```python
from app.modules.pointTransactions.services import create_point_transaction
from app.modules.pointTransactions.schemas import PointTransactionCreateRequest

transaction_data = PointTransactionCreateRequest(
    points=100,
    transactionType=TransactionType.module_completion,
    description="Completed Module: Advanced Python",
    solverUserId=123,
    judgeUserId=456,
    moduleId=789
)

transaction = await create_point_transaction(db, transaction_data)
```

### Awarding Points for Module Completion

```python
from app.modules.pointTransactions.services import award_points_for_module_completion

result = await award_points_for_module_completion(
    db=db,
    submission_for_module_id=submission.id,
    points=75,
    judge_user_id=judge.id,
    description="Excellent work on the module!"
)
```

### Getting Leaderboard Data

```python
from app.modules.pointTransactions.services import get_leaderboard
from app.modules.pointTransactions.schemas import LeaderboardRequest

leaderboard_request = LeaderboardRequest(
    startDate=datetime(2024, 1, 1),
    endDate=datetime(2024, 12, 31),
    page=1,
    limit=10
)

leaderboard = await get_leaderboard(db, leaderboard_request)
```

### Frontend Usage

```typescript
// Get user's transaction history
const { data: transactions } = useGetMyPointTransactionsQuery({
  page: 1,
  limit: 10,
  transactionType: 'module_completion'
});

// Get leaderboard
const { data: leaderboard } = useGetLeaderboardQuery({
  startDate: '2024-01-01',
  endDate: '2024-12-31',
  page: 1,
  limit: 10
});
```

## Testing

### Running Integration Tests

```bash
# Run the integration test script
cd onchain_fastapi
python test_point_system_integration.py
```

### Running Unit Tests

```bash
# Run pytest for point transaction tests
cd onchain_fastapi
pytest tests/test_point_transactions.py -v
```

## Security Considerations

1. **Authorization**: All point transaction endpoints require proper authentication
2. **Validation**: Input validation prevents negative point balances (user points cannot go below 0)
3. **Audit Trail**: Complete transaction history for accountability
4. **Judge Permissions**: Only authorized judges can award points
5. **Status Validation**: Only pending submissions can be approved/rejected

## Performance Optimizations

1. **Database Indexes**: Optimized indexes on frequently queried fields
2. **Pagination**: All list endpoints support pagination
3. **Efficient Queries**: Optimized SQL queries for leaderboard generation
4. **Caching**: RTK Query provides automatic caching for frontend

## Future Enhancements

1. **Team Leaderboards**: Support for team-based point tracking
2. **Point Expiration**: Optional point expiration for time-limited competitions
3. **Achievement Integration**: Automatic achievement unlocking based on points
4. **Point Transfer**: Allow users to transfer points to each other
5. **Advanced Analytics**: Detailed point analytics and reporting

## Troubleshooting

### Common Issues

1. **Database Migration Issues**
   - Ensure all migrations are applied: `alembic upgrade head`
   - Check database connection settings

2. **Point Balance Inconsistencies**
   - Run the integration test to verify system integrity
   - Check transaction history for audit trail

3. **API Authentication Errors**
   - Verify JWT tokens are properly configured
   - Check user permissions for point-related operations

4. **Frontend Display Issues**
   - Ensure RTK Query store is properly configured
   - Check API endpoint connectivity

### Debugging

Enable debug logging to troubleshoot issues:

```python
import logging
logging.getLogger('app.modules.pointTransactions').setLevel(logging.DEBUG)
```

## Support

For issues or questions about the Point Transaction System:

1. Check the integration test results
2. Review the API documentation
3. Examine the database schema and relationships
4. Test individual components using the provided test suite

## Changelog

### Version 1.0.0 (Current)
- Initial implementation of point transaction system
- Database models and migrations
- Service layer implementation
- API endpoints
- Frontend integration
- Judge panel integration
- Comprehensive testing suite
