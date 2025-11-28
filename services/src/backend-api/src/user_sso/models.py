"""Contains model for JWT Serialization."""

from pydantic import BaseModel


class User(BaseModel):
    """A base User model to return data to the client and reuse in the application."""

    email: str
    first_name: str | None = None
    last_name: str | None = None
    display_name: str | None = None
    picture: str | None = None
