from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, EmailStr, Field


class UserRegister(BaseModel):
    email: EmailStr
    full_name: str = Field(..., min_length=2, max_length=150)
    password: str = Field(..., min_length=8, max_length=128)
    role: str = Field(default="farmer", pattern="^(farmer|expert|researcher|admin)$")
    preferred_language: str = Field(default="en", pattern="^(en|te|hi)$")


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: Dict[str, Any]


class RefreshRequest(BaseModel):
    refresh_token: str


class ForgotPasswordRequest(BaseModel):
    email: EmailStr


class ResetPasswordRequest(BaseModel):
    token: str
    new_password: str = Field(..., min_length=8, max_length=128)


class UserProfileUpdate(BaseModel):
    full_name: Optional[str] = None
    preferred_language: Optional[str] = Field(default=None, pattern="^(en|te|hi)$")
    phone: Optional[str] = None
    district: Optional[str] = None
    state: Optional[str] = None
    farm_size_acres: Optional[float] = None
    primary_crops: Optional[List[str]] = None
    organization: Optional[str] = None


class DetectionObjectOut(BaseModel):
    id: int
    label: str
    scientific_name: Optional[str]
    decision_state: str
    confidence: float
    unknown_score: float
    feature_distance: Optional[float]
    bbox: List[float]


class DetectionSessionOut(BaseModel):
    id: int
    decision_state: str
    crop_type: Optional[str]
    growth_stage: Optional[str]
    district: Optional[str]
    observed_symptoms: Optional[str]
    affected_area_pct: Optional[float]
    inference_latency_ms: float
    model_version: str
    is_demo_mode: bool
    insect_count: int
    explanation: str
    original_image_url: str
    annotated_image_url: Optional[str]
    created_at: datetime
    objects: List[DetectionObjectOut] = []
    success: bool = True
    detection_status: str = "completed"
    classification: str = "unknown"
    image_quality: Optional[Dict[str, Any]] = None
    severity: Optional[Dict[str, Any]] = None
    expert_referral: bool = False


class RecommendationRequest(BaseModel):
    pest_common_name: str
    crop_name: Optional[str] = None
    decision_state: str = "known_pest"


class ExpertRequestCreate(BaseModel):
    session_id: int
    farmer_notes: Optional[str] = None
    crop_type: Optional[str] = None
    district: Optional[str] = None


class ExpertReviewUpdate(BaseModel):
    status: str = Field(..., pattern="^(pending|in_review|resolved)$")
    verified_identification: str = Field(..., min_length=2, max_length=200)
    is_beneficial: bool = False
    management_advice: str = Field(..., min_length=5)
    approved_for_retraining: bool = False


class DeviceRegisterRequest(BaseModel):
    device_uid: str = Field(..., min_length=3, max_length=120)
    device_name: str = Field(..., min_length=2, max_length=150)
    hardware_type: str = Field(..., min_length=2, max_length=100)
    model_version: str = "yolov8n-unknown-aware-v1"


class DeviceHeartbeatRequest(BaseModel):
    device_uid: str
    cpu_pct: float = Field(..., ge=0, le=100)
    ram_pct: float = Field(..., ge=0, le=100)
    temperature_c: Optional[float] = None
    inference_latency_ms: float = Field(..., ge=0)
    fps: Optional[float] = None
    total_processed_images: int = Field(default=0, ge=0)


class DeviceSyncItem(BaseModel):
    crop_type: Optional[str] = None
    decision_state: str
    inference_latency_ms: float
    model_version: str
    insect_count: int = 1
    explanation: str
    objects: List[Dict[str, Any]] = []


class DeviceSyncRequest(BaseModel):
    device_uid: str
    detections: List[DeviceSyncItem]


class AgentChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=2000)
    session_id: Optional[int] = None
    language: str = Field(default="en", pattern="^(en|te|hi)$")
    detection_session_id: Optional[int] = None
    confirm_expert_request: bool = False
