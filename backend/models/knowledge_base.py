"""Knowledge base entries for admin management."""
from sqlalchemy import Column, String, Text, DateTime, Integer, JSON
from datetime import datetime
from backend.database import Base


class SymptomSynonym(Base):
    __tablename__ = "symptom_synonyms"

    id = Column(Integer, primary_key=True, autoincrement=True)
    canonical_symptom = Column(String(200), nullable=False, index=True)
    synonym = Column(String(200), nullable=False, index=True)
    locale = Column(String(5), default="en")
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ConditionSpecialist(Base):
    __tablename__ = "condition_specialist"

    id = Column(Integer, primary_key=True, autoincrement=True)
    condition = Column(String(200), nullable=False, index=True)
    specialist = Column(String(100), nullable=False)
    locale = Column(String(5), default="en")
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SelfCareTemplate(Base):
    __tablename__ = "self_care_templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    condition_or_triage = Column(String(100), nullable=False, index=True)
    template_text = Column(Text, nullable=False)
    locale = Column(String(5), default="en")
    version = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class KnowledgeBaseVersion(Base):
    __tablename__ = "kb_versions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    version = Column(Integer, nullable=False, unique=True)
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
