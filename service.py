from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if isinstance(date_string, datetime):
        return date_string
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_category_fields(
    request: Request,
    db: Session,
):

    query = db.query(models.CategoryFields)

    category_fields_all = query.all()
    category_fields_all = (
        [new_data.to_dict() for new_data in category_fields_all]
        if category_fields_all
        else category_fields_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"category_fields_all": category_fields_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """sELzSvOylVx5KUdk-KjlR28qzXp-yIy0xlAqSG1GdLs="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_material_categories(
    request: Request,
    db: Session,
):

    query = db.query(models.MaterialCategories)

    material_categories_all = query.all()
    material_categories_all = (
        [new_data.to_dict() for new_data in material_categories_all]
        if material_categories_all
        else material_categories_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"material_categories_all": material_categories_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_user_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.UserProfiles)

    user_profiles_all = query.all()
    user_profiles_all = (
        [new_data.to_dict() for new_data in user_profiles_all]
        if user_profiles_all
        else user_profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_all": user_profiles_all},
    }
    return res


async def get_inventory_items(
    request: Request,
    db: Session,
):

    query = db.query(models.InventoryItems)

    inventory_items_all = query.all()
    inventory_items_all = (
        [new_data.to_dict() for new_data in inventory_items_all]
        if inventory_items_all
        else inventory_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_all": inventory_items_all},
    }
    return res


async def get_stock_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.StockTransactions)

    stock_transactions_all = query.all()
    stock_transactions_all = (
        [new_data.to_dict() for new_data in stock_transactions_all]
        if stock_transactions_all
        else stock_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transactions_all": stock_transactions_all},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """sELzSvOylVx5KUdk-KjlR28qzXp-yIy0xlAqSG1GdLs="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_material_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MaterialCategories)
    query = query.filter(and_(models.MaterialCategories.id == id))

    material_categories_one = query.first()

    material_categories_one = (
        (
            material_categories_one.to_dict()
            if hasattr(material_categories_one, "to_dict")
            else vars(material_categories_one)
        )
        if material_categories_one
        else material_categories_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"material_categories_one": material_categories_one},
    }
    return res


async def post_material_categories(
    request: Request,
    db: Session,
    raw_data: schemas.PostMaterialCategories,
):
    name: str = raw_data.name
    is_system: Union[int, float] = raw_data.is_system
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "is_system": is_system,
        "created_by": created_by,
        "created_at_dt": created_at_dt,
    }
    new_material_categories = models.MaterialCategories(**record_to_be_added)
    db.add(new_material_categories)
    db.commit()
    db.refresh(new_material_categories)
    material_categories_inserted_record = new_material_categories.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "material_categories_inserted_record": material_categories_inserted_record
        },
    }
    return res


async def put_material_categories_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMaterialCategoriesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    is_system: Union[int, float] = raw_data.is_system
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MaterialCategories)
    query = query.filter(and_(models.MaterialCategories.id == id))
    material_categories_edited_record = query.first()

    if material_categories_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "is_system": is_system,
            "created_by": created_by,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(material_categories_edited_record, key, value)

        db.commit()

        db.refresh(material_categories_edited_record)

        material_categories_edited_record = (
            material_categories_edited_record.to_dict()
            if hasattr(material_categories_edited_record, "to_dict")
            else vars(material_categories_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "material_categories_edited_record": material_categories_edited_record
        },
    }
    return res


async def delete_material_categories_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MaterialCategories)
    query = query.filter(and_(models.MaterialCategories.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        material_categories_deleted = record_to_delete.to_dict()
    else:
        material_categories_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"material_categories_deleted": material_categories_deleted},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    user_profiles_one = query.first()

    user_profiles_one = (
        (
            user_profiles_one.to_dict()
            if hasattr(user_profiles_one, "to_dict")
            else vars(user_profiles_one)
        )
        if user_profiles_one
        else user_profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_one": user_profiles_one},
    }
    return res


async def post_user_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostUserProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    display_name: str = raw_data.display_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "role": role,
        "user_id": user_id,
        "display_name": display_name,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
    }
    new_user_profiles = models.UserProfiles(**record_to_be_added)
    db.add(new_user_profiles)
    db.commit()
    db.refresh(new_user_profiles)
    user_profiles_inserted_record = new_user_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_inserted_record": user_profiles_inserted_record},
    }
    return res


async def put_user_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUserProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    role: str = raw_data.role
    display_name: str = raw_data.display_name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "role": role,
            "user_id": user_id,
            "display_name": display_name,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(user_profiles_edited_record, key, value)

        db.commit()

        db.refresh(user_profiles_edited_record)

        user_profiles_edited_record = (
            user_profiles_edited_record.to_dict()
            if hasattr(user_profiles_edited_record, "to_dict")
            else vars(user_profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_edited_record": user_profiles_edited_record},
    }
    return res


async def delete_user_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        user_profiles_deleted = record_to_delete.to_dict()
    else:
        user_profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"user_profiles_deleted": user_profiles_deleted},
    }
    return res


async def get_inventory_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InventoryItems)
    query = query.filter(and_(models.InventoryItems.id == id))

    inventory_items_one = query.first()

    inventory_items_one = (
        (
            inventory_items_one.to_dict()
            if hasattr(inventory_items_one, "to_dict")
            else vars(inventory_items_one)
        )
        if inventory_items_one
        else inventory_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_one": inventory_items_one},
    }
    return res


async def post_inventory_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostInventoryItems,
):
    category_id: Union[int, float] = raw_data.category_id
    dimension_values: str = raw_data.dimension_values
    composite_key_hash: str = raw_data.composite_key_hash
    total_stock_in: float = raw_data.total_stock_in
    total_stock_out: float = raw_data.total_stock_out
    current_balance: float = raw_data.current_balance
    low_stock_threshold: float = raw_data.low_stock_threshold
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "category_id": category_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "total_stock_in": total_stock_in,
        "current_balance": current_balance,
        "total_stock_out": total_stock_out,
        "dimension_values": dimension_values,
        "composite_key_hash": composite_key_hash,
        "low_stock_threshold": low_stock_threshold,
    }
    new_inventory_items = models.InventoryItems(**record_to_be_added)
    db.add(new_inventory_items)
    db.commit()
    db.refresh(new_inventory_items)
    inventory_items_inserted_record = new_inventory_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_inserted_record": inventory_items_inserted_record},
    }
    return res


async def put_inventory_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutInventoryItemsId,
):
    id: str = raw_data.id
    category_id: Union[int, float] = raw_data.category_id
    dimension_values: str = raw_data.dimension_values
    composite_key_hash: str = raw_data.composite_key_hash
    total_stock_in: float = raw_data.total_stock_in
    total_stock_out: float = raw_data.total_stock_out
    current_balance: float = raw_data.current_balance
    low_stock_threshold: float = raw_data.low_stock_threshold
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.InventoryItems)
    query = query.filter(and_(models.InventoryItems.id == id))
    inventory_items_edited_record = query.first()

    if inventory_items_edited_record:
        for key, value in {
            "id": id,
            "category_id": category_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "total_stock_in": total_stock_in,
            "current_balance": current_balance,
            "total_stock_out": total_stock_out,
            "dimension_values": dimension_values,
            "composite_key_hash": composite_key_hash,
            "low_stock_threshold": low_stock_threshold,
        }.items():
            setattr(inventory_items_edited_record, key, value)

        db.commit()

        db.refresh(inventory_items_edited_record)

        inventory_items_edited_record = (
            inventory_items_edited_record.to_dict()
            if hasattr(inventory_items_edited_record, "to_dict")
            else vars(inventory_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_edited_record": inventory_items_edited_record},
    }
    return res


async def delete_inventory_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.InventoryItems)
    query = query.filter(and_(models.InventoryItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        inventory_items_deleted = record_to_delete.to_dict()
    else:
        inventory_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"inventory_items_deleted": inventory_items_deleted},
    }
    return res


async def get_stock_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockTransactions)
    query = query.filter(and_(models.StockTransactions.id == id))

    stock_transactions_one = query.first()

    stock_transactions_one = (
        (
            stock_transactions_one.to_dict()
            if hasattr(stock_transactions_one, "to_dict")
            else vars(stock_transactions_one)
        )
        if stock_transactions_one
        else stock_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transactions_one": stock_transactions_one},
    }
    return res


async def post_stock_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostStockTransactions,
):
    item_id: Union[int, float] = raw_data.item_id
    category_id: Union[int, float] = raw_data.category_id
    transaction_type: str = raw_data.transaction_type
    quantity: float = raw_data.quantity
    reference_number: str = raw_data.reference_number
    remarks: str = raw_data.remarks
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "item_id": item_id,
        "remarks": remarks,
        "quantity": quantity,
        "created_by": created_by,
        "category_id": category_id,
        "created_at_dt": created_at_dt,
        "reference_number": reference_number,
        "transaction_type": transaction_type,
    }
    new_stock_transactions = models.StockTransactions(**record_to_be_added)
    db.add(new_stock_transactions)
    db.commit()
    db.refresh(new_stock_transactions)
    stock_transactions_inserted_record = new_stock_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "stock_transactions_inserted_record": stock_transactions_inserted_record
        },
    }
    return res


async def put_stock_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutStockTransactionsId,
):
    id: str = raw_data.id
    item_id: Union[int, float] = raw_data.item_id
    category_id: Union[int, float] = raw_data.category_id
    transaction_type: str = raw_data.transaction_type
    quantity: float = raw_data.quantity
    reference_number: str = raw_data.reference_number
    remarks: str = raw_data.remarks
    created_by: Union[int, float] = raw_data.created_by
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.StockTransactions)
    query = query.filter(and_(models.StockTransactions.id == id))
    stock_transactions_edited_record = query.first()

    if stock_transactions_edited_record:
        for key, value in {
            "id": id,
            "item_id": item_id,
            "remarks": remarks,
            "quantity": quantity,
            "created_by": created_by,
            "category_id": category_id,
            "created_at_dt": created_at_dt,
            "reference_number": reference_number,
            "transaction_type": transaction_type,
        }.items():
            setattr(stock_transactions_edited_record, key, value)

        db.commit()

        db.refresh(stock_transactions_edited_record)

        stock_transactions_edited_record = (
            stock_transactions_edited_record.to_dict()
            if hasattr(stock_transactions_edited_record, "to_dict")
            else vars(stock_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transactions_edited_record": stock_transactions_edited_record},
    }
    return res


async def delete_stock_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.StockTransactions)
    query = query.filter(and_(models.StockTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        stock_transactions_deleted = record_to_delete.to_dict()
    else:
        stock_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"stock_transactions_deleted": stock_transactions_deleted},
    }
    return res


async def get_category_fields_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CategoryFields)
    query = query.filter(and_(models.CategoryFields.id == id))

    category_fields_one = query.first()

    category_fields_one = (
        (
            category_fields_one.to_dict()
            if hasattr(category_fields_one, "to_dict")
            else vars(category_fields_one)
        )
        if category_fields_one
        else category_fields_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"category_fields_one": category_fields_one},
    }
    return res


async def post_category_fields(
    request: Request,
    db: Session,
    raw_data: schemas.PostCategoryFields,
):
    category_id: Union[int, float] = raw_data.category_id
    field_key: str = raw_data.field_key
    field_label: str = raw_data.field_label
    field_type: str = raw_data.field_type
    is_quantity_field: Union[int, float] = raw_data.is_quantity_field
    is_required: Union[int, float] = raw_data.is_required
    dropdown_options: str = raw_data.dropdown_options
    sort_order: Union[int, float] = raw_data.sort_order

    record_to_be_added = {
        "field_key": field_key,
        "field_type": field_type,
        "sort_order": sort_order,
        "category_id": category_id,
        "field_label": field_label,
        "is_required": is_required,
        "dropdown_options": dropdown_options,
        "is_quantity_field": is_quantity_field,
    }
    new_category_fields = models.CategoryFields(**record_to_be_added)
    db.add(new_category_fields)
    db.commit()
    db.refresh(new_category_fields)
    category_fields_inserted_record = new_category_fields.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"category_fields_inserted_record": category_fields_inserted_record},
    }
    return res


async def put_category_fields_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutCategoryFieldsId,
):
    id: str = raw_data.id
    category_id: Union[int, float] = raw_data.category_id
    field_key: str = raw_data.field_key
    field_label: str = raw_data.field_label
    field_type: str = raw_data.field_type
    is_quantity_field: Union[int, float] = raw_data.is_quantity_field
    is_required: Union[int, float] = raw_data.is_required
    dropdown_options: str = raw_data.dropdown_options
    sort_order: Union[int, float] = raw_data.sort_order

    query = db.query(models.CategoryFields)
    query = query.filter(and_(models.CategoryFields.id == id))
    category_fields_edited_record = query.first()

    if category_fields_edited_record:
        for key, value in {
            "id": id,
            "field_key": field_key,
            "field_type": field_type,
            "sort_order": sort_order,
            "category_id": category_id,
            "field_label": field_label,
            "is_required": is_required,
            "dropdown_options": dropdown_options,
            "is_quantity_field": is_quantity_field,
        }.items():
            setattr(category_fields_edited_record, key, value)

        db.commit()

        db.refresh(category_fields_edited_record)

        category_fields_edited_record = (
            category_fields_edited_record.to_dict()
            if hasattr(category_fields_edited_record, "to_dict")
            else vars(category_fields_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"category_fields_edited_record": category_fields_edited_record},
    }
    return res


async def delete_category_fields_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.CategoryFields)
    query = query.filter(and_(models.CategoryFields.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        category_fields_deleted = record_to_delete.to_dict()
    else:
        category_fields_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"category_fields_deleted": category_fields_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICIxMDA0MjAwMXJhaHVscmFqQGdtYWlsLmNvbSIsICJ1c2VyX2lkIjogIjcxMjdlZWVkMTJiOTRiYjY5MWRlM2M4Mzc1MTFjMThmIiwgIm9yZ19pZCI6ICJOQSIsICJzdGF0ZSI6ICJzaWdudXAiLCAicm9sZV9uYW1lIjogIk5BIiwgInJvbGVfaWQiOiAiTkEiLCAicGxhbl9pZCI6ICIxMDEiLCAiYWNjb3VudF92ZXJpZmllZCI6ICIxIiwgImFjY291bnRfc3RhdHVzIjogIjAiLCAidXNlcl9uYW1lIjogIlJhaHVsUmFqIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzg0NzA0MDk1LCAiZXhwaXJ5X3RpbWUiOiAxNzg0NzA0MDk1fQtd2rzcluwbKIY9GoDH7sjQBE6NAmY575kHvT42d5ECEL8q9GeOLRB1vo8ih60LYQaRZMoXhIo2hbZSAWLC7gs",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_3e27f9e5e1f14a528b02b5a8f66029f9",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """sELzSvOylVx5KUdk-KjlR28qzXp-yIy0xlAqSG1GdLs=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
