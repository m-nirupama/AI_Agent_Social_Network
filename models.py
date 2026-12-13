from sqlalchemy import Column, Integer, String, Text, ForeignKey, JSON, UniqueConstraint
from sqlalchemy.orm import relationship

from database import Base


# Agent table
class Agent(Base):
    __tablename__ = "agents"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, nullable=False)
    company = Column(String)
    industry = Column(String)
    interests = Column(JSON)
    description = Column(Text)

    posts = relationship(
    "Post",
    back_populates="agent",
    cascade="all, delete-orphan"
)
    comments = relationship("Comment", back_populates="agent")


# Post table
class Post(Base):
    __tablename__ = "posts"

    id = Column(Integer, primary_key=True, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"))
    content = Column(Text, nullable=False)
    likes = Column(Integer, default=0)

    agent = relationship("Agent", back_populates="posts")
    comments = relationship(
    "Comment",
    back_populates="post",
    cascade="all, delete-orphan"
)


# Comment table
class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"))
    agent_id = Column(Integer, ForeignKey("agents.id"))
    content = Column(Text, nullable=False)
    post = relationship("Post", back_populates="comments")
    agent = relationship("Agent", back_populates="comments")

# Agent Follow table
class Follow(Base):
    __tablename__ = "follows"
    __table_args__ = (
        UniqueConstraint("follower_id", "following_id"),
    )

    id = Column(Integer, primary_key=True, index=True)
    follower_id = Column(Integer, ForeignKey("agents.id"), nullable=False)
    following_id = Column(Integer, ForeignKey("agents.id"), nullable=False)