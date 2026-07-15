from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class CategoryFields(BaseModel):
    category_id: int
    field_key: str
    field_label: str
    field_type: str
    is_quantity_field: Optional[Union[int, float]]=None
    is_required: Optional[Union[int, float]]=None
    dropdown_options: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None


class ReadCategoryFields(BaseModel):
    category_id: int
    field_key: str
    field_label: str
    field_type: str
    is_quantity_field: Optional[Union[int, float]]=None
    is_required: Optional[Union[int, float]]=None
    dropdown_options: Optional[str]=None
    sort_order: Optional[Union[int, float]]=None
    class Config:
        from_attributes = True


class InventoryItems(BaseModel):
    category_id: int
    dimension_values: Optional[str]=None
    composite_key_hash: Optional[str]=None
    total_stock_in: Optional[float]=None
    total_stock_out: Optional[float]=None
    current_balance: Optional[float]=None
    low_stock_threshold: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadInventoryItems(BaseModel):
    category_id: int
    dimension_values: Optional[str]=None
    composite_key_hash: Optional[str]=None
    total_stock_in: Optional[float]=None
    total_stock_out: Optional[float]=None
    current_balance: Optional[float]=None
    low_stock_threshold: Optional[float]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MaterialCategories(BaseModel):
    name: str
    is_system: Optional[Union[int, float]]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadMaterialCategories(BaseModel):
    name: str
    is_system: Optional[Union[int, float]]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class StockTransactions(BaseModel):
    item_id: int
    category_id: int
    transaction_type: str
    quantity: float
    reference_number: Optional[str]=None
    remarks: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadStockTransactions(BaseModel):
    item_id: int
    category_id: int
    transaction_type: str
    quantity: float
    reference_number: Optional[str]=None
    remarks: Optional[str]=None
    created_by: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    role: Optional[str]=None
    display_name: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    role: Optional[str]=None
    display_name: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostMaterialCategories(BaseModel):
    name: str = Field(..., max_length=100)
    is_system: Optional[int]=None
    created_by: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMaterialCategoriesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=100)
    is_system: Optional[int]=None
    created_by: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUserProfiles(BaseModel):
    user_id: int = Field(...)
    role: Optional[str]=None
    display_name: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: int = Field(...)
    role: Optional[str]=None
    display_name: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostInventoryItems(BaseModel):
    category_id: int = Field(...)
    dimension_values: Optional[str]=None
    composite_key_hash: Optional[str]=None
    total_stock_in: Optional[Any]=None
    total_stock_out: Optional[Any]=None
    current_balance: Optional[Any]=None
    low_stock_threshold: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutInventoryItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    category_id: int = Field(...)
    dimension_values: Optional[str]=None
    composite_key_hash: Optional[str]=None
    total_stock_in: Optional[Any]=None
    total_stock_out: Optional[Any]=None
    current_balance: Optional[Any]=None
    low_stock_threshold: Optional[Any]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostStockTransactions(BaseModel):
    item_id: int = Field(...)
    category_id: int = Field(...)
    transaction_type: str = Field(..., max_length=20)
    quantity: Any = Field(...)
    reference_number: Optional[str]=None
    remarks: Optional[str]=None
    created_by: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutStockTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    item_id: int = Field(...)
    category_id: int = Field(...)
    transaction_type: str = Field(..., max_length=20)
    quantity: Any = Field(...)
    reference_number: Optional[str]=None
    remarks: Optional[str]=None
    created_by: Optional[int]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostCategoryFields(BaseModel):
    category_id: int = Field(...)
    field_key: str = Field(..., max_length=100)
    field_label: str = Field(..., max_length=255)
    field_type: str = Field(..., max_length=20)
    is_quantity_field: Optional[int]=None
    is_required: Optional[int]=None
    dropdown_options: Optional[str]=None
    sort_order: Optional[int]=None

    class Config:
        from_attributes = True



class PutCategoryFieldsId(BaseModel):
    id: str = Field(..., max_length=100)
    category_id: int = Field(...)
    field_key: str = Field(..., max_length=100)
    field_label: str = Field(..., max_length=255)
    field_type: str = Field(..., max_length=20)
    is_quantity_field: Optional[int]=None
    is_required: Optional[int]=None
    dropdown_options: Optional[str]=None
    sort_order: Optional[int]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetMaterialCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for get_material_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMaterialCategoriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_material_categories_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetInventoryItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_inventory_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteInventoryItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_inventory_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetStockTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_stock_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteStockTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_stock_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetCategoryFieldsIdQueryParams(BaseModel):
    """Query parameter validation for get_category_fields_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteCategoryFieldsIdQueryParams(BaseModel):
    """Query parameter validation for delete_category_fields_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
