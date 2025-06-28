import strawberry
from sqlalchemy import select
from app.modules.users.models import User as UserModel
from app.graphqlSchema.modules.users.types import UserType, SignUpInput, SignInInput
from app.modules.users.services import create_user, login_user
from app.graphqlSchema.permissions import IsAuthenticated

@strawberry.type
class UserQuery:
    @strawberry.field(permission_classes=[IsAuthenticated])
    async def user_profile(self, info, id: int) -> UserType:
        db = info.context["db"]
        result = await db.execute(select(UserModel).where(UserModel.id == id))
        user = result.scalar_one_or_none()
        if not user:
            raise strawberry.exceptions.GraphQLError(f"User {id} not found")
        return UserType(
            id=user.id,
            userName=user.userName,
            phone=user.phone,
            name=user.name,
            photoUrl=user.photoUrl,
            role=user.role,
            points=user.points,
            rankLevel=user.rankLevel,
        )

@strawberry.type
class UserMutation:
    @strawberry.mutation
    async def sign_up(self, input: SignUpInput, info) -> UserType:
        db = info.context["db"]
        data = await create_user(db, phone=input.phone, name=input.name, password=input.password)
        return UserType(**data)

    @strawberry.mutation
    async def sign_in(self, input: SignInInput, info) -> UserType:
        db = info.context["db"]
        data = await login_user(db, phoneOrUserName=input.phoneOrUserName, password=input.password)
        return UserType(**data)