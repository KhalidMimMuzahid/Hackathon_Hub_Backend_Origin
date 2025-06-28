
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.modules.users.models import User
from app.exceptions.models import CustomError
from app.utils.manage_auth import generate_passwd_hash, verify_password, create_access_token
# from app.utils.send_mail import send_email, EmailSchema
from app.utils.model_to_dict import model_to_dict
from app.modules.users.utils import generate_unique_username
# from app.modules.users.utils import make_html_body



async def create_user(db: AsyncSession, phone :str, name :str, password :str):
    passwordHash= generate_passwd_hash(password)
    userName = await generate_unique_username(db, name)
    new_user = User(phone =phone,name =name,passwordHash =passwordHash, userName= userName)
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    if not new_user:
        raise CustomError(status_code=401, message="Something Went Wrong")
    
    access_token = create_access_token(
        user_data= {
            "id": new_user.id,
            "phone": new_user.phone,
            "role": new_user.role.value
        }
    )
    new_user = model_to_dict(new_user)
    new_user["access_token"] = access_token
    return new_user



async def login_user(db: AsyncSession, phoneOrUserName: str, password: str):
    query = select(User).where(
        (User.phone == phoneOrUserName) | (User.userName == phoneOrUserName)
    )
    result = await db.execute(query)
    user = result.scalar_one_or_none()

    if not user:
        raise CustomError(status_code=401, message="User not found")

    if not verify_password(password, user.passwordHash):
        raise CustomError(status_code=401, message="Incorrect password")

    access_token = create_access_token({
        "id": user.id,
        "phone": user.phone,
        "role": user.role.value
    })

    user_data = model_to_dict(user)
    user_data["access_token"] = access_token
    return user_data
