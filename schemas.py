from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class PaymentTransactions(BaseModel):
    booking_id: int
    amount: float
    payment_status: Optional[str]=None
    gateway_txn_id: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadPaymentTransactions(BaseModel):
    booking_id: int
    amount: float
    payment_status: Optional[str]=None
    gateway_txn_id: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ServiceBookings(BaseModel):
    customer_user_id: int
    garage_id: Optional[Union[int, float]]=None
    rider_user_id: Optional[Union[int, float]]=None
    driver_user_id: Optional[Union[int, float]]=None
    service_category: Optional[str]=None
    booking_status: Optional[str]=None
    scheduled_start_dt: Optional[Any]=None
    total_amount: Optional[float]=None
    payment_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadServiceBookings(BaseModel):
    customer_user_id: int
    garage_id: Optional[Union[int, float]]=None
    rider_user_id: Optional[Union[int, float]]=None
    driver_user_id: Optional[Union[int, float]]=None
    service_category: Optional[str]=None
    booking_status: Optional[str]=None
    scheduled_start_dt: Optional[Any]=None
    total_amount: Optional[float]=None
    payment_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class ServiceGarages(BaseModel):
    owner_user_id: int
    garage_name: str
    location_lat: Optional[float]=None
    location_long: Optional[float]=None
    address_text: Optional[str]=None
    services_json: Optional[str]=None
    pricing_json: Optional[str]=None
    trust_score: Optional[Union[int, float]]=None
    qr_code_url: Optional[str]=None
    rating_avg: Optional[float]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadServiceGarages(BaseModel):
    owner_user_id: int
    garage_name: str
    location_lat: Optional[float]=None
    location_long: Optional[float]=None
    address_text: Optional[str]=None
    services_json: Optional[str]=None
    pricing_json: Optional[str]=None
    trust_score: Optional[Union[int, float]]=None
    qr_code_url: Optional[str]=None
    rating_avg: Optional[float]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SupportComplaints(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    reporter_user_id: int
    complaint_text: str
    severity_level: Optional[str]=None
    resolution_status: Optional[str]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    resolved_at_dt: Optional[Any]=None


class ReadSupportComplaints(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    reporter_user_id: int
    complaint_text: str
    severity_level: Optional[str]=None
    resolution_status: Optional[str]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    resolved_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SystemAuditLogs(BaseModel):
    actor_user_id: Optional[Union[int, float]]=None
    action_type: str
    entity_type: str
    entity_id: Optional[Union[int, float]]=None
    changes_json: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSystemAuditLogs(BaseModel):
    actor_user_id: Optional[Union[int, float]]=None
    action_type: str
    entity_type: str
    entity_id: Optional[Union[int, float]]=None
    changes_json: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UserProfiles(BaseModel):
    user_id: int
    full_name: str
    phone_number: Optional[str]=None
    role_type: str
    trust_score: Optional[Union[int, float]]=None
    face_id_hash: Optional[str]=None
    kyc_status: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUserProfiles(BaseModel):
    user_id: int
    full_name: str
    phone_number: Optional[str]=None
    role_type: str
    trust_score: Optional[Union[int, float]]=None
    face_id_hash: Optional[str]=None
    kyc_status: Optional[str]=None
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


class VehicleInspections(BaseModel):
    booking_id: int
    driver_user_id: int
    inspection_type: str
    photos_json: Optional[str]=None
    condition_flags_json: Optional[str]=None
    is_damage_reported: Optional[Union[int, float]]=None
    is_insurance_triggered: Optional[Union[int, float]]=None
    notes_text: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadVehicleInspections(BaseModel):
    booking_id: int
    driver_user_id: int
    inspection_type: str
    photos_json: Optional[str]=None
    condition_flags_json: Optional[str]=None
    is_damage_reported: Optional[Union[int, float]]=None
    is_insurance_triggered: Optional[Union[int, float]]=None
    notes_text: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostUserProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    phone_number: Optional[str]=None
    role_type: str = Field(..., max_length=20)
    trust_score: Optional[Union[int, float]]=None
    face_id_hash: Optional[str]=None
    kyc_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUserProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    full_name: str = Field(..., max_length=100)
    phone_number: Optional[str]=None
    role_type: str = Field(..., max_length=20)
    trust_score: Optional[Union[int, float]]=None
    face_id_hash: Optional[str]=None
    kyc_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostVehicleInspections(BaseModel):
    booking_id: Union[int, float] = Field(...)
    driver_user_id: Union[int, float] = Field(...)
    inspection_type: str = Field(..., max_length=20)
    photos_json: Optional[str]=None
    condition_flags_json: Optional[str]=None
    is_damage_reported: Optional[Union[int, float]]=None
    is_insurance_triggered: Optional[Union[int, float]]=None
    notes_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutVehicleInspectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    driver_user_id: Union[int, float] = Field(...)
    inspection_type: str = Field(..., max_length=20)
    photos_json: Optional[str]=None
    condition_flags_json: Optional[str]=None
    is_damage_reported: Optional[Union[int, float]]=None
    is_insurance_triggered: Optional[Union[int, float]]=None
    notes_text: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSystemAuditLogs(BaseModel):
    actor_user_id: Optional[Union[int, float]]=None
    action_type: str = Field(..., max_length=50)
    entity_type: str = Field(..., max_length=50)
    entity_id: Optional[Union[int, float]]=None
    changes_json: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSystemAuditLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    actor_user_id: Optional[Union[int, float]]=None
    action_type: str = Field(..., max_length=50)
    entity_type: str = Field(..., max_length=50)
    entity_id: Optional[Union[int, float]]=None
    changes_json: Optional[str]=None
    ip_address: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSupportComplaints(BaseModel):
    booking_id: Optional[Union[int, float]]=None
    reporter_user_id: Union[int, float] = Field(...)
    complaint_text: str = Field(..., max_length=100)
    severity_level: Optional[str]=None
    resolution_status: Optional[str]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    resolved_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSupportComplaintsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Optional[Union[int, float]]=None
    reporter_user_id: Union[int, float] = Field(...)
    complaint_text: str = Field(..., max_length=100)
    severity_level: Optional[str]=None
    resolution_status: Optional[str]=None
    admin_notes: Optional[str]=None
    created_at_dt: Optional[str]=None
    resolved_at_dt: Optional[str]=None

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



class PostPaymentTransactions(BaseModel):
    booking_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    payment_status: Optional[str]=None
    gateway_txn_id: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPaymentTransactionsId(BaseModel):
    id: str = Field(..., max_length=100)
    booking_id: Union[int, float] = Field(...)
    amount: Any = Field(...)
    payment_status: Optional[str]=None
    gateway_txn_id: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostServiceBookings(BaseModel):
    customer_user_id: Union[int, float] = Field(...)
    garage_id: Optional[Union[int, float]]=None
    rider_user_id: Optional[Union[int, float]]=None
    driver_user_id: Optional[Union[int, float]]=None
    service_category: Optional[str]=None
    booking_status: Optional[str]=None
    scheduled_start_dt: Optional[str]=None
    total_amount: Optional[Any]=None
    payment_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServiceBookingsId(BaseModel):
    id: str = Field(..., max_length=100)
    customer_user_id: Union[int, float] = Field(...)
    garage_id: Optional[Union[int, float]]=None
    rider_user_id: Optional[Union[int, float]]=None
    driver_user_id: Optional[Union[int, float]]=None
    service_category: Optional[str]=None
    booking_status: Optional[str]=None
    scheduled_start_dt: Optional[str]=None
    total_amount: Optional[Any]=None
    payment_status: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostServiceGarages(BaseModel):
    owner_user_id: Union[int, float] = Field(...)
    garage_name: str = Field(..., max_length=255)
    location_lat: Optional[Any]=None
    location_long: Optional[Any]=None
    address_text: Optional[str]=None
    services_json: Optional[str]=None
    pricing_json: Optional[str]=None
    trust_score: Optional[Union[int, float]]=None
    qr_code_url: Optional[str]=None
    rating_avg: Optional[Any]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutServiceGaragesId(BaseModel):
    id: str = Field(..., max_length=100)
    owner_user_id: Union[int, float] = Field(...)
    garage_name: str = Field(..., max_length=255)
    location_lat: Optional[Any]=None
    location_long: Optional[Any]=None
    address_text: Optional[str]=None
    services_json: Optional[str]=None
    pricing_json: Optional[str]=None
    trust_score: Optional[Union[int, float]]=None
    qr_code_url: Optional[str]=None
    rating_avg: Optional[Any]=None
    is_verified: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetVehicleInspectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_vehicle_inspections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUserProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_user_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteVehicleInspectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_vehicle_inspections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSystemAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_system_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSystemAuditLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_system_audit_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSupportComplaintsIdQueryParams(BaseModel):
    """Query parameter validation for get_support_complaints_id"""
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


class GetPaymentTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for get_payment_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePaymentTransactionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_payment_transactions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServiceBookingsIdQueryParams(BaseModel):
    """Query parameter validation for get_service_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSupportComplaintsIdQueryParams(BaseModel):
    """Query parameter validation for delete_support_complaints_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServiceBookingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_bookings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetServiceGaragesIdQueryParams(BaseModel):
    """Query parameter validation for get_service_garages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteServiceGaragesIdQueryParams(BaseModel):
    """Query parameter validation for delete_service_garages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
