import strawberry
from strawberry.fastapi import GraphQLRouter
from fastapi import Depends
from app.graphqlSchema.context import get_context
from app.graphqlSchema.modules.users.resolvers import UserQuery, UserMutation
# Error handling is done directly in resolvers
# from graphql.modules.projects.resolvers import ProjectQuery, ProjectMutation

# Compose root Query and Mutation
@strawberry.type
class Query(UserQuery):
    pass

@strawberry.type
class Mutation(UserMutation):
    pass

schema = strawberry.Schema(query=Query, mutation=Mutation)


graphql_app = GraphQLRouter(
    schema,
    context_getter=get_context,
)
