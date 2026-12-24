from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import relationship
from ..core.database import Base


def utcnow():
    return datetime.now(timezone.utc)


class TimestampMixin:
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class User(Base, TimestampMixin):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    full_name = Column(String(255), nullable=False)
    hashed_password = Column(String(255), nullable=False)
    role = Column(String(50), default="farmer", nullable=False, index=True)  # farmer, expert, researcher, admin
    is_active = Column(Boolean, default=True, nullable=False)
    preferred_language = Column(String(10), default="en", nullable=False)
    reset_token = Column(String(255), nullable=True)

    profile = relationship("UserProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    detection_sessions = relationship("DetectionSession", back_populates="user", cascade="all, delete-orphan")
    chat_sessions = relationship("ChatSession", back_populates="user", cascade="all, delete-orphan")


class UserProfile(Base, TimestampMixin):
    __tablename__ = "user_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    phone = Column(String(30), nullable=True)
    district = Column(String(120), nullable=True)
    state = Column(String(120), nullable=True)
    farm_size_acres = Column(Float, nullable=True)
    primary_crops = Column(JSON, default=list)
    organization = Column(String(255), nullable=True)

    user = relationship("User", back_populates="profile")


class Crop(Base, TimestampMixin):
    __tablename__ = "crops"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), unique=True, nullable=False, index=True)
    scientific_name = Column(String(160), nullable=True)
    season = Column(String(80), nullable=True)
    description = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)


class PestClass(Base, TimestampMixin):
    __tablename__ = "pest_classes"

    id = Column(Integer, primary_key=True, index=True)
    class_index = Column(Integer, unique=True, nullable=True)  # 0..9 for supported YOLO classes, null for library-only
    common_name = Column(String(150), unique=True, nullable=False, index=True)
    scientific_name = Column(String(180), nullable=False)
    is_supported_model_class = Column(Boolean, default=False, nullable=False, index=True)
    is_beneficial = Column(Boolean, default=False, nullable=False)
    confidence_threshold = Column(Float, default=0.55, nullable=False)
    distance_threshold = Column(Float, default=0.45, nullable=False)

    info = relationship("PestInformation", back_populates="pest_class", uselist=False, cascade="all, delete-orphan")
    recommendations = relationship("ManagementRecommendation", back_populates="pest_class", cascade="all, delete-orphan")


class PestInformation(Base, TimestampMixin):
    __tablename__ = "pest_information"

    id = Column(Integer, primary_key=True, index=True)
    pest_class_id = Column(Integer, ForeignKey("pest_classes.id", ondelete="CASCADE"), unique=True, nullable=False)
    image_url = Column(String(500), nullable=True)
    affected_crops = Column(JSON, default=list)
    identification_characteristics = Column(Text, nullable=False)
    life_cycle = Column(Text, nullable=False)
    typical_damage = Column(Text, nullable=False)
    symptoms = Column(Text, nullable=False)
    monitoring_techniques = Column(Text, nullable=False)
    economic_threshold = Column(Text, nullable=True)

    pest_class = relationship("PestClass", back_populates="info")


class ManagementRecommendation(Base, TimestampMixin):
    __tablename__ = "management_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    pest_class_id = Column(Integer, ForeignKey("pest_classes.id", ondelete="CASCADE"), nullable=False)
    preventive_measures = Column(JSON, default=list)
    cultural_control = Column(JSON, default=list)
    mechanical_control = Column(JSON, default=list)
    biological_control = Column(JSON, default=list)
    chemical_control_notes = Column(Text, nullable=True)
    source_reference = Column(String(500), nullable=False)

    pest_class = relationship("PestClass", back_populates="recommendations")


class PesticideProduct(Base, TimestampMixin):
    __tablename__ = "pesticide_products"

    id = Column(Integer, primary_key=True, index=True)
    product_name = Column(String(200), nullable=False, index=True)
    manufacturer = Column(String(200), nullable=False)
    active_ingredient = Column(String(200), nullable=False)
    formulation = Column(String(100), nullable=False)
    image_url = Column(String(500), nullable=True)
    label_directions = Column(Text, nullable=False)
    application_precautions = Column(Text, nullable=False)
    ppe_required = Column(Text, nullable=False)
    pre_harvest_interval_days = Column(Integer, nullable=True)
    re_entry_interval_hours = Column(Integer, nullable=True)
    official_label_url = Column(String(500), nullable=False)
    source_verification_date = Column(String(50), nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    is_restricted = Column(Boolean, default=False, nullable=False)

    registrations = relationship("ProductRegistration", back_populates="product", cascade="all, delete-orphan")


class ProductRegistration(Base, TimestampMixin):
    __tablename__ = "product_registrations"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("pesticide_products.id", ondelete="CASCADE"), nullable=False)
    crop_name = Column(String(120), nullable=False, index=True)
    pest_common_name = Column(String(150), nullable=False, index=True)
    registration_authority = Column(String(120), default="CIB&RC", nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    product = relationship("PesticideProduct", back_populates="registrations")


class DetectionSession(Base, TimestampMixin):
    __tablename__ = "detection_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    edge_device_id = Column(Integer, ForeignKey("edge_devices.id", ondelete="SET NULL"), nullable=True)
    original_image_path = Column(String(500), nullable=False)
    annotated_image_path = Column(String(500), nullable=True)
    crop_type = Column(String(120), nullable=True, index=True)
    growth_stage = Column(String(120), nullable=True)
    district = Column(String(120), nullable=True)
    observed_symptoms = Column(Text, nullable=True)
    affected_area_pct = Column(Float, nullable=True)
    decision_state = Column(String(50), nullable=False, index=True)  # known_pest, unknown_insect, uncertain_detection, no_insect_detected
    inference_latency_ms = Column(Float, nullable=False)
    model_version = Column(String(100), nullable=False)
    is_demo_mode = Column(Boolean, default=False, nullable=False)
    insect_count = Column(Integer, default=0, nullable=False)
    explanation = Column(Text, nullable=False)

    user = relationship("User", back_populates="detection_sessions")
    objects = relationship("DetectionObject", back_populates="session", cascade="all, delete-orphan")


class DetectionObject(Base, TimestampMixin):
    __tablename__ = "detection_objects"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("detection_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    pest_class_id = Column(Integer, ForeignKey("pest_classes.id", ondelete="SET NULL"), nullable=True)
    label = Column(String(150), nullable=False)
    scientific_name = Column(String(180), nullable=True)
    decision_state = Column(String(50), nullable=False)
    confidence = Column(Float, nullable=False)
    unknown_score = Column(Float, nullable=False)
    feature_distance = Column(Float, nullable=True)
    bbox_x1 = Column(Float, nullable=False)
    bbox_y1 = Column(Float, nullable=False)
    bbox_x2 = Column(Float, nullable=False)
    bbox_y2 = Column(Float, nullable=False)

    session = relationship("DetectionSession", back_populates="objects")


class UnknownDetection(Base, TimestampMixin):
    __tablename__ = "unknown_detections"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("detection_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    detection_object_id = Column(Integer, ForeignKey("detection_objects.id", ondelete="CASCADE"), nullable=True)
    unknown_score = Column(Float, nullable=False)
    feature_distance = Column(Float, nullable=True)
    rejection_reason = Column(Text, nullable=False)
    image_quality_note = Column(Text, nullable=True)


class ExpertRequest(Base, TimestampMixin):
    __tablename__ = "expert_requests"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("detection_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(50), default="pending", nullable=False, index=True)  # pending, in_review, resolved
    farmer_notes = Column(Text, nullable=True)
    crop_type = Column(String(120), nullable=True)
    district = Column(String(120), nullable=True)

    reviews = relationship("ExpertReview", back_populates="request", cascade="all, delete-orphan")


class ExpertReview(Base, TimestampMixin):
    __tablename__ = "expert_reviews"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(Integer, ForeignKey("expert_requests.id", ondelete="CASCADE"), nullable=False, index=True)
    expert_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    verified_identification = Column(String(200), nullable=False)
    is_beneficial = Column(Boolean, default=False, nullable=False)
    management_advice = Column(Text, nullable=False)
    approved_for_retraining = Column(Boolean, default=False, nullable=False)

    request = relationship("ExpertRequest", back_populates="reviews")


class EdgeDevice(Base, TimestampMixin):
    __tablename__ = "edge_devices"

    id = Column(Integer, primary_key=True, index=True)
    device_uid = Column(String(120), unique=True, nullable=False, index=True)
    device_name = Column(String(150), nullable=False)
    hardware_type = Column(String(100), nullable=False)  # raspberry_pi_4, jetson_nano, etc.
    owner_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(30), default="offline", nullable=False)
    model_version = Column(String(100), nullable=False)
    last_heartbeat = Column(DateTime(timezone=True), nullable=True)
    total_processed_images = Column(Integer, default=0, nullable=False)
    sync_status = Column(String(50), default="synced", nullable=False)
    api_token_hash = Column(String(255), nullable=False)

    metrics = relationship("DeviceMetric", back_populates="device", cascade="all, delete-orphan")


class DeviceMetric(Base, TimestampMixin):
    __tablename__ = "device_metrics"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("edge_devices.id", ondelete="CASCADE"), nullable=False, index=True)
    cpu_pct = Column(Float, nullable=False)
    ram_pct = Column(Float, nullable=False)
    temperature_c = Column(Float, nullable=True)
    inference_latency_ms = Column(Float, nullable=False)
    fps = Column(Float, nullable=True)

    device = relationship("EdgeDevice", back_populates="metrics")


class ModelVersion(Base, TimestampMixin):
    __tablename__ = "model_versions"

    id = Column(Integer, primary_key=True, index=True)
    version_tag = Column(String(100), unique=True, nullable=False)
    architecture = Column(String(100), default="YOLOv8n", nullable=False)
    format = Column(String(50), default="PyTorch", nullable=False)
    model_size_mb = Column(Float, nullable=True)
    is_active = Column(Boolean, default=False, nullable=False)
    notes = Column(Text, nullable=True)


class EvaluationResult(Base, TimestampMixin):
    __tablename__ = "evaluation_results"

    id = Column(Integer, primary_key=True, index=True)
    model_version_id = Column(Integer, ForeignKey("model_versions.id", ondelete="CASCADE"), nullable=False)
    method_name = Column(String(120), nullable=False)
    map_50 = Column(Float, nullable=True)
    map_50_95 = Column(Float, nullable=True)
    known_accuracy = Column(Float, nullable=True)
    auroc = Column(Float, nullable=True)
    aupr = Column(Float, nullable=True)
    fpr_at_95_tpr = Column(Float, nullable=True)
    unknown_recall = Column(Float, nullable=True)
    avg_latency_ms = Column(Float, nullable=True)
    metrics_payload = Column(JSON, default=dict)


class ChatSession(Base, TimestampMixin):
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), default="AgroBot Consultation", nullable=False)
    language = Column(String(10), default="en", nullable=False)

    user = relationship("User", back_populates="chat_sessions")
    messages = relationship("ChatMessage", back_populates="session", cascade="all, delete-orphan")


class ChatMessage(Base, TimestampMixin):
    __tablename__ = "chat_messages"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(Integer, ForeignKey("chat_sessions.id", ondelete="CASCADE"), nullable=False, index=True)
    sender = Column(String(20), nullable=False)  # user, assistant
    content = Column(Text, nullable=False)
    tool_calls = Column(JSON, default=list)
    references = Column(JSON, default=list)
    is_offline_mode = Column(Boolean, default=False, nullable=False)

    session = relationship("ChatSession", back_populates="messages")


class KnowledgeSource(Base, TimestampMixin):
    __tablename__ = "knowledge_sources"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(255), nullable=False)
    authority = Column(String(150), nullable=False)  # ICAR, CIB&RC, TNAU, PJTSAU, etc.
    url = Column(String(500), nullable=True)
    language = Column(String(10), default="en", nullable=False)
    content = Column(Text, nullable=False)


class AuditLog(Base, TimestampMixin):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    action = Column(String(120), nullable=False, index=True)
    resource_type = Column(String(80), nullable=False)
    resource_id = Column(String(80), nullable=True)
    details = Column(JSON, default=dict)


Index("ix_detection_sessions_user_created", DetectionSession.user_id, DetectionSession.created_at)
