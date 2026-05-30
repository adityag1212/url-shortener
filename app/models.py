from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.database import Base

class User(Base):
    __tablename__ = "users"

    id       = Column(Integer, primary_key=True, index=True)
    email    = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    password = Column(String, nullable=False)
    urls     = relationship("URL", back_populates="owner")

class URL(Base):
    __tablename__ = "urls"

    id           = Column(Integer, primary_key=True, index=True)
    original_url = Column(String, nullable=False)
    short_code   = Column(String, unique=True, index=True, nullable=False)
    click_count  = Column(Integer, default=0)
    created_at   = Column(DateTime, server_default=func.now())
    owner_id     = Column(Integer, ForeignKey("users.id"))
    owner        = relationship("User", back_populates="urls")
