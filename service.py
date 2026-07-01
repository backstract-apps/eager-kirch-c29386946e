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
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    role_type: str = raw_data.role_type
    trust_score: Union[int, float] = raw_data.trust_score
    face_id_hash: str = raw_data.face_id_hash
    kyc_status: str = raw_data.kyc_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "full_name": full_name,
        "role_type": role_type,
        "kyc_status": kyc_status,
        "trust_score": trust_score,
        "face_id_hash": face_id_hash,
        "phone_number": phone_number,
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
    full_name: str = raw_data.full_name
    phone_number: str = raw_data.phone_number
    role_type: str = raw_data.role_type
    trust_score: Union[int, float] = raw_data.trust_score
    face_id_hash: str = raw_data.face_id_hash
    kyc_status: str = raw_data.kyc_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.UserProfiles)
    query = query.filter(and_(models.UserProfiles.id == id))
    user_profiles_edited_record = query.first()

    if user_profiles_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "full_name": full_name,
            "role_type": role_type,
            "kyc_status": kyc_status,
            "trust_score": trust_score,
            "face_id_hash": face_id_hash,
            "phone_number": phone_number,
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


async def get_vehicle_inspections(
    request: Request,
    db: Session,
):

    query = db.query(models.VehicleInspections)

    vehicle_inspections_all = query.all()
    vehicle_inspections_all = (
        [new_data.to_dict() for new_data in vehicle_inspections_all]
        if vehicle_inspections_all
        else vehicle_inspections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicle_inspections_all": vehicle_inspections_all},
    }
    return res


async def get_vehicle_inspections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VehicleInspections)
    query = query.filter(and_(models.VehicleInspections.id == id))

    vehicle_inspections_one = query.first()

    vehicle_inspections_one = (
        (
            vehicle_inspections_one.to_dict()
            if hasattr(vehicle_inspections_one, "to_dict")
            else vars(vehicle_inspections_one)
        )
        if vehicle_inspections_one
        else vehicle_inspections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicle_inspections_one": vehicle_inspections_one},
    }
    return res


async def post_vehicle_inspections(
    request: Request,
    db: Session,
    raw_data: schemas.PostVehicleInspections,
):
    booking_id: Union[int, float] = raw_data.booking_id
    driver_user_id: Union[int, float] = raw_data.driver_user_id
    inspection_type: str = raw_data.inspection_type
    photos_json: str = raw_data.photos_json
    condition_flags_json: str = raw_data.condition_flags_json
    is_damage_reported: Union[int, float] = raw_data.is_damage_reported
    is_insurance_triggered: Union[int, float] = raw_data.is_insurance_triggered
    notes_text: str = raw_data.notes_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "booking_id": booking_id,
        "notes_text": notes_text,
        "photos_json": photos_json,
        "created_at_dt": created_at_dt,
        "driver_user_id": driver_user_id,
        "inspection_type": inspection_type,
        "is_damage_reported": is_damage_reported,
        "condition_flags_json": condition_flags_json,
        "is_insurance_triggered": is_insurance_triggered,
    }
    new_vehicle_inspections = models.VehicleInspections(**record_to_be_added)
    db.add(new_vehicle_inspections)
    db.commit()
    db.refresh(new_vehicle_inspections)
    vehicle_inspections_inserted_record = new_vehicle_inspections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "vehicle_inspections_inserted_record": vehicle_inspections_inserted_record
        },
    }
    return res


async def put_vehicle_inspections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutVehicleInspectionsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    driver_user_id: Union[int, float] = raw_data.driver_user_id
    inspection_type: str = raw_data.inspection_type
    photos_json: str = raw_data.photos_json
    condition_flags_json: str = raw_data.condition_flags_json
    is_damage_reported: Union[int, float] = raw_data.is_damage_reported
    is_insurance_triggered: Union[int, float] = raw_data.is_insurance_triggered
    notes_text: str = raw_data.notes_text
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.VehicleInspections)
    query = query.filter(and_(models.VehicleInspections.id == id))
    vehicle_inspections_edited_record = query.first()

    if vehicle_inspections_edited_record:
        for key, value in {
            "id": id,
            "booking_id": booking_id,
            "notes_text": notes_text,
            "photos_json": photos_json,
            "created_at_dt": created_at_dt,
            "driver_user_id": driver_user_id,
            "inspection_type": inspection_type,
            "is_damage_reported": is_damage_reported,
            "condition_flags_json": condition_flags_json,
            "is_insurance_triggered": is_insurance_triggered,
        }.items():
            setattr(vehicle_inspections_edited_record, key, value)

        db.commit()

        db.refresh(vehicle_inspections_edited_record)

        vehicle_inspections_edited_record = (
            vehicle_inspections_edited_record.to_dict()
            if hasattr(vehicle_inspections_edited_record, "to_dict")
            else vars(vehicle_inspections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "vehicle_inspections_edited_record": vehicle_inspections_edited_record
        },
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


async def delete_vehicle_inspections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.VehicleInspections)
    query = query.filter(and_(models.VehicleInspections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        vehicle_inspections_deleted = record_to_delete.to_dict()
    else:
        vehicle_inspections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"vehicle_inspections_deleted": vehicle_inspections_deleted},
    }
    return res


async def get_system_audit_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.SystemAuditLogs)

    system_audit_logs_all = query.all()
    system_audit_logs_all = (
        [new_data.to_dict() for new_data in system_audit_logs_all]
        if system_audit_logs_all
        else system_audit_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"system_audit_logs_all": system_audit_logs_all},
    }
    return res


async def get_system_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SystemAuditLogs)
    query = query.filter(and_(models.SystemAuditLogs.id == id))

    system_audit_logs_one = query.first()

    system_audit_logs_one = (
        (
            system_audit_logs_one.to_dict()
            if hasattr(system_audit_logs_one, "to_dict")
            else vars(system_audit_logs_one)
        )
        if system_audit_logs_one
        else system_audit_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"system_audit_logs_one": system_audit_logs_one},
    }
    return res


async def post_system_audit_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostSystemAuditLogs,
):
    actor_user_id: Union[int, float] = raw_data.actor_user_id
    action_type: str = raw_data.action_type
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    changes_json: str = raw_data.changes_json
    ip_address: str = raw_data.ip_address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "entity_id": entity_id,
        "ip_address": ip_address,
        "action_type": action_type,
        "entity_type": entity_type,
        "changes_json": changes_json,
        "actor_user_id": actor_user_id,
        "created_at_dt": created_at_dt,
    }
    new_system_audit_logs = models.SystemAuditLogs(**record_to_be_added)
    db.add(new_system_audit_logs)
    db.commit()
    db.refresh(new_system_audit_logs)
    system_audit_logs_inserted_record = new_system_audit_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "system_audit_logs_inserted_record": system_audit_logs_inserted_record
        },
    }
    return res


async def put_system_audit_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSystemAuditLogsId,
):
    id: str = raw_data.id
    actor_user_id: Union[int, float] = raw_data.actor_user_id
    action_type: str = raw_data.action_type
    entity_type: str = raw_data.entity_type
    entity_id: Union[int, float] = raw_data.entity_id
    changes_json: str = raw_data.changes_json
    ip_address: str = raw_data.ip_address
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SystemAuditLogs)
    query = query.filter(and_(models.SystemAuditLogs.id == id))
    system_audit_logs_edited_record = query.first()

    if system_audit_logs_edited_record:
        for key, value in {
            "id": id,
            "entity_id": entity_id,
            "ip_address": ip_address,
            "action_type": action_type,
            "entity_type": entity_type,
            "changes_json": changes_json,
            "actor_user_id": actor_user_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(system_audit_logs_edited_record, key, value)

        db.commit()

        db.refresh(system_audit_logs_edited_record)

        system_audit_logs_edited_record = (
            system_audit_logs_edited_record.to_dict()
            if hasattr(system_audit_logs_edited_record, "to_dict")
            else vars(system_audit_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"system_audit_logs_edited_record": system_audit_logs_edited_record},
    }
    return res


async def delete_system_audit_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SystemAuditLogs)
    query = query.filter(and_(models.SystemAuditLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        system_audit_logs_deleted = record_to_delete.to_dict()
    else:
        system_audit_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"system_audit_logs_deleted": system_audit_logs_deleted},
    }
    return res


async def get_support_complaints(
    request: Request,
    db: Session,
):

    query = db.query(models.SupportComplaints)

    support_complaints_all = query.all()
    support_complaints_all = (
        [new_data.to_dict() for new_data in support_complaints_all]
        if support_complaints_all
        else support_complaints_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_complaints_all": support_complaints_all},
    }
    return res


async def get_support_complaints_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SupportComplaints)
    query = query.filter(and_(models.SupportComplaints.id == id))

    support_complaints_one = query.first()

    support_complaints_one = (
        (
            support_complaints_one.to_dict()
            if hasattr(support_complaints_one, "to_dict")
            else vars(support_complaints_one)
        )
        if support_complaints_one
        else support_complaints_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_complaints_one": support_complaints_one},
    }
    return res


async def post_support_complaints(
    request: Request,
    db: Session,
    raw_data: schemas.PostSupportComplaints,
):
    booking_id: Union[int, float] = raw_data.booking_id
    reporter_user_id: Union[int, float] = raw_data.reporter_user_id
    complaint_text: str = raw_data.complaint_text
    severity_level: str = raw_data.severity_level
    resolution_status: str = raw_data.resolution_status
    admin_notes: str = raw_data.admin_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    record_to_be_added = {
        "booking_id": booking_id,
        "admin_notes": admin_notes,
        "created_at_dt": created_at_dt,
        "complaint_text": complaint_text,
        "resolved_at_dt": resolved_at_dt,
        "severity_level": severity_level,
        "reporter_user_id": reporter_user_id,
        "resolution_status": resolution_status,
    }
    new_support_complaints = models.SupportComplaints(**record_to_be_added)
    db.add(new_support_complaints)
    db.commit()
    db.refresh(new_support_complaints)
    support_complaints_inserted_record = new_support_complaints.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "support_complaints_inserted_record": support_complaints_inserted_record
        },
    }
    return res


async def put_support_complaints_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSupportComplaintsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    reporter_user_id: Union[int, float] = raw_data.reporter_user_id
    complaint_text: str = raw_data.complaint_text
    severity_level: str = raw_data.severity_level
    resolution_status: str = raw_data.resolution_status
    admin_notes: str = raw_data.admin_notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    resolved_at_dt: str = convert_to_datetime(raw_data.resolved_at_dt)

    query = db.query(models.SupportComplaints)
    query = query.filter(and_(models.SupportComplaints.id == id))
    support_complaints_edited_record = query.first()

    if support_complaints_edited_record:
        for key, value in {
            "id": id,
            "booking_id": booking_id,
            "admin_notes": admin_notes,
            "created_at_dt": created_at_dt,
            "complaint_text": complaint_text,
            "resolved_at_dt": resolved_at_dt,
            "severity_level": severity_level,
            "reporter_user_id": reporter_user_id,
            "resolution_status": resolution_status,
        }.items():
            setattr(support_complaints_edited_record, key, value)

        db.commit()

        db.refresh(support_complaints_edited_record)

        support_complaints_edited_record = (
            support_complaints_edited_record.to_dict()
            if hasattr(support_complaints_edited_record, "to_dict")
            else vars(support_complaints_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_complaints_edited_record": support_complaints_edited_record},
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


async def get_payment_transactions(
    request: Request,
    db: Session,
):

    query = db.query(models.PaymentTransactions)

    payment_transactions_all = query.all()
    payment_transactions_all = (
        [new_data.to_dict() for new_data in payment_transactions_all]
        if payment_transactions_all
        else payment_transactions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_transactions_all": payment_transactions_all},
    }
    return res


async def get_payment_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PaymentTransactions)
    query = query.filter(and_(models.PaymentTransactions.id == id))

    payment_transactions_one = query.first()

    payment_transactions_one = (
        (
            payment_transactions_one.to_dict()
            if hasattr(payment_transactions_one, "to_dict")
            else vars(payment_transactions_one)
        )
        if payment_transactions_one
        else payment_transactions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_transactions_one": payment_transactions_one},
    }
    return res


async def post_payment_transactions(
    request: Request,
    db: Session,
    raw_data: schemas.PostPaymentTransactions,
):
    booking_id: Union[int, float] = raw_data.booking_id
    amount: float = raw_data.amount
    payment_status: str = raw_data.payment_status
    gateway_txn_id: str = raw_data.gateway_txn_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "amount": amount,
        "booking_id": booking_id,
        "created_at_dt": created_at_dt,
        "gateway_txn_id": gateway_txn_id,
        "payment_status": payment_status,
    }
    new_payment_transactions = models.PaymentTransactions(**record_to_be_added)
    db.add(new_payment_transactions)
    db.commit()
    db.refresh(new_payment_transactions)
    payment_transactions_inserted_record = new_payment_transactions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "payment_transactions_inserted_record": payment_transactions_inserted_record
        },
    }
    return res


async def put_payment_transactions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPaymentTransactionsId,
):
    id: str = raw_data.id
    booking_id: Union[int, float] = raw_data.booking_id
    amount: float = raw_data.amount
    payment_status: str = raw_data.payment_status
    gateway_txn_id: str = raw_data.gateway_txn_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PaymentTransactions)
    query = query.filter(and_(models.PaymentTransactions.id == id))
    payment_transactions_edited_record = query.first()

    if payment_transactions_edited_record:
        for key, value in {
            "id": id,
            "amount": amount,
            "booking_id": booking_id,
            "created_at_dt": created_at_dt,
            "gateway_txn_id": gateway_txn_id,
            "payment_status": payment_status,
        }.items():
            setattr(payment_transactions_edited_record, key, value)

        db.commit()

        db.refresh(payment_transactions_edited_record)

        payment_transactions_edited_record = (
            payment_transactions_edited_record.to_dict()
            if hasattr(payment_transactions_edited_record, "to_dict")
            else vars(payment_transactions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "payment_transactions_edited_record": payment_transactions_edited_record
        },
    }
    return res


async def delete_payment_transactions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PaymentTransactions)
    query = query.filter(and_(models.PaymentTransactions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        payment_transactions_deleted = record_to_delete.to_dict()
    else:
        payment_transactions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"payment_transactions_deleted": payment_transactions_deleted},
    }
    return res


async def get_service_bookings(
    request: Request,
    db: Session,
):

    query = db.query(models.ServiceBookings)

    service_bookings_all = query.all()
    service_bookings_all = (
        [new_data.to_dict() for new_data in service_bookings_all]
        if service_bookings_all
        else service_bookings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bookings_all": service_bookings_all},
    }
    return res


async def get_service_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceBookings)
    query = query.filter(and_(models.ServiceBookings.id == id))

    service_bookings_one = query.first()

    service_bookings_one = (
        (
            service_bookings_one.to_dict()
            if hasattr(service_bookings_one, "to_dict")
            else vars(service_bookings_one)
        )
        if service_bookings_one
        else service_bookings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bookings_one": service_bookings_one},
    }
    return res


async def post_service_bookings(
    request: Request,
    db: Session,
    raw_data: schemas.PostServiceBookings,
):
    customer_user_id: Union[int, float] = raw_data.customer_user_id
    garage_id: Union[int, float] = raw_data.garage_id
    rider_user_id: Union[int, float] = raw_data.rider_user_id
    driver_user_id: Union[int, float] = raw_data.driver_user_id
    service_category: str = raw_data.service_category
    booking_status: str = raw_data.booking_status
    scheduled_start_dt: str = convert_to_datetime(raw_data.scheduled_start_dt)
    total_amount: float = raw_data.total_amount
    payment_status: str = raw_data.payment_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "garage_id": garage_id,
        "total_amount": total_amount,
        "created_at_dt": created_at_dt,
        "rider_user_id": rider_user_id,
        "updated_at_dt": updated_at_dt,
        "booking_status": booking_status,
        "driver_user_id": driver_user_id,
        "payment_status": payment_status,
        "customer_user_id": customer_user_id,
        "service_category": service_category,
        "scheduled_start_dt": scheduled_start_dt,
    }
    new_service_bookings = models.ServiceBookings(**record_to_be_added)
    db.add(new_service_bookings)
    db.commit()
    db.refresh(new_service_bookings)
    service_bookings_inserted_record = new_service_bookings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bookings_inserted_record": service_bookings_inserted_record},
    }
    return res


async def put_service_bookings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServiceBookingsId,
):
    id: str = raw_data.id
    customer_user_id: Union[int, float] = raw_data.customer_user_id
    garage_id: Union[int, float] = raw_data.garage_id
    rider_user_id: Union[int, float] = raw_data.rider_user_id
    driver_user_id: Union[int, float] = raw_data.driver_user_id
    service_category: str = raw_data.service_category
    booking_status: str = raw_data.booking_status
    scheduled_start_dt: str = convert_to_datetime(raw_data.scheduled_start_dt)
    total_amount: float = raw_data.total_amount
    payment_status: str = raw_data.payment_status
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ServiceBookings)
    query = query.filter(and_(models.ServiceBookings.id == id))
    service_bookings_edited_record = query.first()

    if service_bookings_edited_record:
        for key, value in {
            "id": id,
            "garage_id": garage_id,
            "total_amount": total_amount,
            "created_at_dt": created_at_dt,
            "rider_user_id": rider_user_id,
            "updated_at_dt": updated_at_dt,
            "booking_status": booking_status,
            "driver_user_id": driver_user_id,
            "payment_status": payment_status,
            "customer_user_id": customer_user_id,
            "service_category": service_category,
            "scheduled_start_dt": scheduled_start_dt,
        }.items():
            setattr(service_bookings_edited_record, key, value)

        db.commit()

        db.refresh(service_bookings_edited_record)

        service_bookings_edited_record = (
            service_bookings_edited_record.to_dict()
            if hasattr(service_bookings_edited_record, "to_dict")
            else vars(service_bookings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bookings_edited_record": service_bookings_edited_record},
    }
    return res


async def delete_support_complaints_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SupportComplaints)
    query = query.filter(and_(models.SupportComplaints.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        support_complaints_deleted = record_to_delete.to_dict()
    else:
        support_complaints_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"support_complaints_deleted": support_complaints_deleted},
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
            """4K0aMV0a-gU3BugXTgqANEgu5UgkHpeS-l-uPgF7EVo=""",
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


async def delete_service_bookings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceBookings)
    query = query.filter(and_(models.ServiceBookings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_bookings_deleted = record_to_delete.to_dict()
    else:
        service_bookings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_bookings_deleted": service_bookings_deleted},
    }
    return res


async def get_service_garages(
    request: Request,
    db: Session,
):

    query = db.query(models.ServiceGarages)

    service_garages_all = query.all()
    service_garages_all = (
        [new_data.to_dict() for new_data in service_garages_all]
        if service_garages_all
        else service_garages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_garages_all": service_garages_all},
    }
    return res


async def get_service_garages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceGarages)
    query = query.filter(and_(models.ServiceGarages.id == id))

    service_garages_one = query.first()

    service_garages_one = (
        (
            service_garages_one.to_dict()
            if hasattr(service_garages_one, "to_dict")
            else vars(service_garages_one)
        )
        if service_garages_one
        else service_garages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_garages_one": service_garages_one},
    }
    return res


async def post_service_garages(
    request: Request,
    db: Session,
    raw_data: schemas.PostServiceGarages,
):
    owner_user_id: Union[int, float] = raw_data.owner_user_id
    garage_name: str = raw_data.garage_name
    location_lat: float = raw_data.location_lat
    location_long: float = raw_data.location_long
    address_text: str = raw_data.address_text
    services_json: str = raw_data.services_json
    pricing_json: str = raw_data.pricing_json
    trust_score: Union[int, float] = raw_data.trust_score
    qr_code_url: str = raw_data.qr_code_url
    rating_avg: float = raw_data.rating_avg
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "rating_avg": rating_avg,
        "garage_name": garage_name,
        "is_verified": is_verified,
        "qr_code_url": qr_code_url,
        "trust_score": trust_score,
        "address_text": address_text,
        "location_lat": location_lat,
        "pricing_json": pricing_json,
        "created_at_dt": created_at_dt,
        "location_long": location_long,
        "owner_user_id": owner_user_id,
        "services_json": services_json,
        "updated_at_dt": updated_at_dt,
    }
    new_service_garages = models.ServiceGarages(**record_to_be_added)
    db.add(new_service_garages)
    db.commit()
    db.refresh(new_service_garages)
    service_garages_inserted_record = new_service_garages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_garages_inserted_record": service_garages_inserted_record},
    }
    return res


async def put_service_garages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutServiceGaragesId,
):
    id: str = raw_data.id
    owner_user_id: Union[int, float] = raw_data.owner_user_id
    garage_name: str = raw_data.garage_name
    location_lat: float = raw_data.location_lat
    location_long: float = raw_data.location_long
    address_text: str = raw_data.address_text
    services_json: str = raw_data.services_json
    pricing_json: str = raw_data.pricing_json
    trust_score: Union[int, float] = raw_data.trust_score
    qr_code_url: str = raw_data.qr_code_url
    rating_avg: float = raw_data.rating_avg
    is_verified: Union[int, float] = raw_data.is_verified
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.ServiceGarages)
    query = query.filter(and_(models.ServiceGarages.id == id))
    service_garages_edited_record = query.first()

    if service_garages_edited_record:
        for key, value in {
            "id": id,
            "rating_avg": rating_avg,
            "garage_name": garage_name,
            "is_verified": is_verified,
            "qr_code_url": qr_code_url,
            "trust_score": trust_score,
            "address_text": address_text,
            "location_lat": location_lat,
            "pricing_json": pricing_json,
            "created_at_dt": created_at_dt,
            "location_long": location_long,
            "owner_user_id": owner_user_id,
            "services_json": services_json,
            "updated_at_dt": updated_at_dt,
        }.items():
            setattr(service_garages_edited_record, key, value)

        db.commit()

        db.refresh(service_garages_edited_record)

        service_garages_edited_record = (
            service_garages_edited_record.to_dict()
            if hasattr(service_garages_edited_record, "to_dict")
            else vars(service_garages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_garages_edited_record": service_garages_edited_record},
    }
    return res


async def delete_service_garages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.ServiceGarages)
    query = query.filter(and_(models.ServiceGarages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        service_garages_deleted = record_to_delete.to_dict()
    else:
        service_garages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"service_garages_deleted": service_garages_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJvbXByYWthc2hvbXByYWthc2htZXdhZGE3ODZAZ21haWwuY29tIiwgInVzZXJfaWQiOiAiNzE2ZDY3MDMzYWNjNDI0MThhOTU1MTIyNzkxYWM0YjAiLCAib3JnX2lkIjogIk5BIiwgInN0YXRlIjogInNpZ251cCIsICJyb2xlX25hbWUiOiAiTkEiLCAicm9sZV9pZCI6ICJOQSIsICJwbGFuX2lkIjogIjEwMSIsICJhY2NvdW50X3ZlcmlmaWVkIjogIjEiLCAiYWNjb3VudF9zdGF0dXMiOiAiMCIsICJ1c2VyX25hbWUiOiAiT21wcmFrYXNoT21wcmFrYXNobWV3YWRhIiwgInNpZ251cF9xdWVzdGlvbiI6IDMsICJ0b2tlbl9saW1pdCI6IG51bGwsICJ0b2tlbl90eXBlIjogImFjY2VzcyIsICJleHAiOiAxNzgzNDkwNzMxLCAiZXhwaXJ5X3RpbWUiOiAxNzgzNDkwNzMxfVEEEUyxtFNISs_dGuwjaAQY_3HS2JQNB3myh7KNqgTeXUNsZSdXXbBy1RyN2Z-xdATnhODAq5Wv71qYCvokbgA",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_c5c6c6cd903f4891ac3562aa5b02cefa",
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

    secret_key = """4K0aMV0a-gU3BugXTgqANEgu5UgkHpeS-l-uPgF7EVo="""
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

    secret_key = """4K0aMV0a-gU3BugXTgqANEgu5UgkHpeS-l-uPgF7EVo="""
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
