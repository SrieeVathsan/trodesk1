from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Boolean, Integer
from sqlalchemy.orm import relationship
from sqlalchemy.dialects.mysql import VARCHAR
from sqlalchemy.sql import func
from app.db.session import Base


class AppUser(Base):
    """App-level users (signup/login) — separate from social media Users"""
    __tablename__ = "app_users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    email = Column(String(255), unique=True, nullable=False, index=True)
    phone = Column(String(20), nullable=True)
    hashed_password = Column(String(255), nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())


class Platform(Base):
    __tablename__ = "platforms"

    id = Column(String(36), primary_key=True)  # UUID or custom code (e.g. "x", "insta")
    name = Column(String(50), unique=True, nullable=False)

    posts = relationship("MentionPost", back_populates="platform")


class User(Base):
    __tablename__ = "users"

    id = Column(String(100), primary_key=True)  # platform-specific user ID
    username = Column(String(100))
    display_name = Column(String(100))
    platform_id = Column(String(36), ForeignKey("platforms.id"))

    posts = relationship("MentionPost", back_populates="user")
    platform = relationship("Platform")


class MentionPost(Base):
    __tablename__ = "mention_posts"

    id = Column(String(100), primary_key=True)  # platform-specific post ID
    platform_id = Column(String(36), ForeignKey("platforms.id"))
    user_id = Column(String(100), ForeignKey("users.id"))

    text = Column(Text)
    created_at = Column(DateTime)
    media_url = Column(Text, nullable=True)
    is_reply = Column(Boolean, default=False)
    replied_to_post_id = Column(String(100), nullable=True)
    reply_message = Column(Text, nullable=True)
    sentiment=Column(String(100),nullable=True)
    Ticket_resolved=Column(Boolean,default=False)

    platform = relationship("Platform", back_populates="posts")
    user = relationship("User", back_populates="posts")

class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(String(100), primary_key=True) 
    user_id = Column(String(100), ForeignKey("users.id"))
    mention_post_id = Column(String(100), ForeignKey("mention_posts.id"))
    platform_id = Column(String(36), ForeignKey("platforms.id"))
    priority= Column(String(20), default="medium")  # e.g. "low", "medium", "high"
    created_at = Column(DateTime)
    resolved_at = Column(DateTime, nullable=True)
    status = Column(VARCHAR(20), default="open")  # e.g. "open", "closed", "in_progress"

    user = relationship("User")
    mention_post = relationship("MentionPost")
