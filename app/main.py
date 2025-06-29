from fastapi import FastAPI , Depends, Request
from fastapi.middleware.cors import CORSMiddleware
from app.routes.router import router
from app.database import init_db, get_db
from typing import List
from app.exceptions.handler import register_all_errors
from app.dependencies.authenticate_user import authenticate_user
from app.graphqlSchema.schema import graphql_app
from app.graphqlSchema.custom_endpoint import custom_graphql_endpoint
from sqlalchemy.ext.asyncio import AsyncSession
import json
import asyncio
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000", "http://192.168.0.115:3000"],  # Replace with your frontend URL
    allow_credentials=True,
    allow_methods=["*"],  # Allow all methods (GET, POST, etc.)
    allow_headers=["*"],  # Allow all headers
)

# # If you want to automatically initialize your DB on startup,
@app.on_event("startup")
async def on_startup():
    # This will run when the application starts and use the existing event loop.
    await init_db()




# we are redirecting all routes to routes to handle easily
app.include_router(
    router, 
    prefix="/api/v1", 
    dependencies=[Depends(authenticate_user)]
)

app.include_router(
    graphql_app,
    prefix="/graphql",
    dependencies=[Depends(authenticate_user)],
)

# Custom GraphQL endpoint that returns REST API format
@app.post("/api/v1/graphql", dependencies=[Depends(authenticate_user)])
async def graphql_rest_format(request: Request, db: AsyncSession = Depends(get_db)):
    """GraphQL endpoint that returns responses in REST API format"""
    return await custom_graphql_endpoint(request, db)

# app.include_router(graphql_app, prefix="/graphql")

register_all_errors(app)




