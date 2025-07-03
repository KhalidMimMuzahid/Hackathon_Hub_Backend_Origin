
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.modules.users.models import User
from app.exceptions.models import CustomError
from app.utils.manage_auth import generate_passwd_hash, verify_password, create_access_token
# from app.utils.send_mail import send_email, EmailSchema
from app.utils.model_to_dict import model_to_dict
from app.modules.users.utils import generate_unique_username
from app.common.types import TAuth
# from app.modules.users.utils import make_html_body
from app.modules.files.services import upload_file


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



async def check_logged_in_status_service(db: AsyncSession, auth: TAuth):
    phone= auth["phone"]
    result = await db.execute(select(User).where(User.phone== phone))
    user_data = result.scalars().first()
    if user_data is None:
        raise CustomError(status_code=401, message="something went wrong")

    # Create new access token for the response
    access_token = create_access_token({
        "id": user_data.id,
        "phone": user_data.phone,
        "role": user_data.role.value
    })

    login_data = model_to_dict(user_data)
    login_data["access_token"] = access_token
    return login_data



async def change_username(db: AsyncSession, username: str, auth: TAuth):
    user_id = auth["id"]

    # Check if the username already exists
    existing_user = await db.execute(select(User).where(User.userName == username))
    if existing_user.scalar():
        raise CustomError(status_code=409, message="Username already taken")

    # Get current user
    result = await db.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()

    if not user:
        raise CustomError(status_code=404, message="User not found")

    # Update username
    user.userName = username
    await db.commit()
    await db.refresh(user)

    return user


# async def update_user_profile(
#     db: AsyncSession,
#     name:str,
#     contactInfo:str,
#     profilePrivacy: str,
#     bio:str,
#     photos: dict[str, UploadFile],  # Receive dictionary of files
#     auth: TAuth
# ):
#     user_id = auth["id"]
#     # Fetch the vehicle from the database
#     user_result = await db.execute(select(User).where(User.id == user_id))
#     user = user_result.scalar_one_or_none()

#     if not user:
#         raise CustomError(message="user not found", status_code=404, resolution="token is invalid")

#     # Update name
#     user.name = name
#     user.contactInfo = contactInfo
#     user.profilePrivacy = profilePrivacy
#     user.bio = bio

#     if photos.get("profilePhoto"):
#         # read_photo = await photos["photo"].read()
#         photo_file= photos.get("profilePhoto")
#         uploaded_file = await upload_file(db=db, file=photo_file)
#         url= uploaded_file["url"]
#         user.photoUrl= url  # will be link
#     # if photos.get("coverPhoto"):
#     #     photo_file= photos.get("coverPhoto")
#     #     uploaded_file = await upload_file(db=db, file=photo_file)
#     #     url= uploaded_file["url"]
#     #     user.coverPhotoUrl = url # will be link

#     await db.commit()
#     await db.refresh(user)

#     return user



async def update_user_profile(
    db: AsyncSession,
    name: str = None,
    contactInfo: str = None,
    profilePrivacy: str = None,
    bio: str = None,
    photos: dict[str, UploadFile] = {},
    auth: TAuth = None
):
    user_id = auth["id"]

    # Fetch the user from the database
    user_result = await db.execute(select(User).where(User.id == user_id))
    user = user_result.scalar_one_or_none()

    if not user:
        raise CustomError(message="user not found", status_code=404, resolution="token is invalid")

    # Update fields only if values are provided
    if name is not None:
        user.name = name
    if contactInfo is not None:
        user.contactInfo = contactInfo
    if profilePrivacy is not None:
        user.profilePrivacy = profilePrivacy
    if bio is not None:
        user.bio = bio

    # Upload photo if provided
    if photos.get("profilePhoto"):
        photo_file = photos.get("profilePhoto")
        uploaded_file = await upload_file(db=db, file=photo_file)
        user.photoUrl = uploaded_file["url"]

    await db.commit()
    await db.refresh(user)

    return user
