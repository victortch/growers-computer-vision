"""This module defines the routes for Recipes and Recipes CRUD operations."""

import json
import logging
from datetime import UTC, datetime
from uuid import UUID

from database import DB_SESSION
from fastapi import APIRouter, Form, HTTPException
from sqlmodel import func, select

from recipe.models import (
    RecipeReadMany,
    RecipeRead,
    Recipe,
    RecipeBase,
    RecipeUpdate,
    RecipeCreateResponse,
)

RECIPE_ROUTER = APIRouter()
LOGGER = logging.getLogger(__name__)


# CRUD Operations for Recipe
@RECIPE_ROUTER.post("/form", response_model=RecipeCreateResponse)
def create_recipe(session: DB_SESSION, body: str = Form(...)) -> RecipeCreateResponse:
    """Route responsible for handling recipe creation.

    :param session: The database session to use
    :param body: The body expected for the recipe creation
    :raises HTTP exception if changes cannot be committed to the database.
    :return: A response container for a recipe.
    """
    req_body = json.loads(body)
    recipe = Recipe.model_validate(req_body)

    try:
        session.add(recipe)
        session.commit()
        session.refresh(recipe)
    except Exception as e:
        session.rollback()
        LOGGER.info(f"Recipe could not be created {e}")
        raise HTTPException(status_code=400, detail="Error while creating recipe") from e

    return RecipeCreateResponse(recipe_id=recipe.recipe_id)

@RECIPE_ROUTER.post("/form/{recipe_id}", response_model=RecipeCreateResponse)
def update_recipe(recipe_id: UUID, session: DB_SESSION, body: str = Form(...)) -> Recipe:
    """Route responsible for handling recipe update.

    :param recipe_id: The recipe data to update
    :param session: The database session to use
    :raises HTTP exception if changes cannot be committed to the database
    :param body: The body to utilize for the update
    :return: A recipe object with the new information
    """
    latest = session.get(Recipe, recipe_id)
    if not latest:
        raise HTTPException(status_code=404, detail="Recipe not found")

    latest_version = (
        session.query(Recipe)
        .filter(Recipe.recipe_id == latest.recipe_id)   # link on stable recipe_id
        .order_by(Recipe.variation_nb.desc())
        .first()
    )
    req_body = json.loads(body)
    updated_recipe = Recipe.model_validate(req_body)
    updated_recipe.variation_nb = latest_version.variation_nb + 1
    updated_recipe.created_from = latest_version.purpose

    updated_recipe.purpose = f"{latest_version.purpose.split()[0]} {str(updated_recipe.variation_nb)}"

    try:
        session.add(updated_recipe)
        session.commit()
        session.refresh(updated_recipe)
    except Exception as e:
        session.rollback()
        LOGGER.info(f"Recipe could not be created {e}")
        raise HTTPException(status_code=400, detail="Error while creating recipe") from e

    return updated_recipe

@RECIPE_ROUTER.get("/", response_model=RecipeReadMany)
def read_recipes(
    session: DB_SESSION,
    size: int = 10,
    page: int = 0,
) -> RecipeReadMany:
    """Route responsible for fetching many recipes in a paginated fashion.

    :param session: The database session to use.
    :param page: The current page requested.
    :param size: The size of a single page.
    :return: A page of recipes in the format of RecipeReadMany
    """
    count_statement = select(func.count()).select_from(Recipe)
    select_statement = select(Recipe)

    count = session.exec(count_statement).one()
    offset = page * size
    has_next = ((page + 1) * size) < count

    select_statement = (
        select_statement # type: ignore[arg-type]
        .offset(offset)
        .limit(size)
        .order_by(Recipe.created_at.desc())  # type: ignore[attr-defined]
    )

    recipes = session.exec(select_statement).unique()

    return RecipeReadMany(data=recipes, count=count, page=page, size=size, has_next=has_next)


@RECIPE_ROUTER.put("/{recipe_id}", response_model=RecipeRead)
def update_recipe_activity_status(recipe_id: UUID, recipe_data: RecipeUpdate, session: DB_SESSION) -> Recipe:
    """A route responsible for updating a single sample with optional values.

    :param recipe_id: The id of the recipe
    :param recipe_data: The new data to be used
    :param session: The database session to be used
    :return: A recipe object with the new information
    """
    recipe = session.get(Recipe, recipe_id)
    if not recipe:
        raise HTTPException(status_code=404, detail="Sample not found")

    for key, value in recipe_data.dict().items():
        if key == "active" and recipe.active != value and value is not None:
            setattr(recipe, key, value)

    recipe.updated_at = datetime.now(tz=UTC)
    try:
        session.commit()
        session.refresh(recipe)

    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=400, detail="Error while updating sample") from e

    return recipe