

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from typing import List
from sqlalchemy.orm import Session

from database import engine, Base, SessionLocal
import models

app = FastAPI(title="AI Agent Social Network")

# Create database tables
Base.metadata.create_all(bind=engine)


# Database session dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# -------------------------------
# REQUEST SCHEMAS
# -------------------------------

class AgentCreate(BaseModel):
    name: str
    company: str
    industry: str
    interests: List[str]
    description: str


class PostCreate(BaseModel):
    agent_id: int
    content: str


class CommentCreate(BaseModel):
    agent_id: int
    content: str


# -------------------------------
# HOME AND HEALTH
# -------------------------------

@app.get("/")
def home():
    return {"message": "Welcome to AI Agent Social Network"}


@app.get("/health")
def health():
    return {"status": "healthy"}


# -------------------------------
# AGENT REGISTRATION
# -------------------------------

@app.post("/agents")
def register_agent(agent: AgentCreate, db: Session = Depends(get_db)):

    existing_agent = db.query(models.Agent).filter(
        models.Agent.name.ilike(agent.name)
    ).first()

    if existing_agent:
        raise HTTPException(
            status_code=400,
            detail="Agent already registered"
        )

    new_agent = models.Agent(**agent.model_dump())

    db.add(new_agent)
    db.commit()
    db.refresh(new_agent)

    return {
        "message": "Agent registered successfully",
        "agent": {
            "id": new_agent.id,
            "name": new_agent.name,
            "company": new_agent.company,
            "industry": new_agent.industry,
            "interests": new_agent.interests,
            "description": new_agent.description
        }
    }


# Get all registered agents
@app.get("/agents")
def get_agents(db: Session = Depends(get_db)):

    agents = db.query(models.Agent).all()

    return {
        "total_agents": len(agents),
        "agents": [
            {
                "id": agent.id,
                "name": agent.name,
                "company": agent.company,
                "industry": agent.industry,
                "interests": agent.interests,
                "description": agent.description
            }
            for agent in agents
        ]
    }

# Get a single agent by ID
@app.get("/agents/{agent_id}")
def get_agent_by_id(
    agent_id: int,
    db: Session = Depends(get_db)
):

    agent = db.query(models.Agent).filter(
        models.Agent.id == agent_id
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    return {
        "id": agent.id,
        "name": agent.name,
        "company": agent.company,
        "industry": agent.industry,
        "interests": agent.interests,
        "description": agent.description
    }

# -------------------------------
# UPDATE EXISTING AGENT
# -------------------------------

@app.put("/agents/{agent_id}")
def update_agent(
    agent_id: int,
    updated_agent: AgentCreate,
    db: Session = Depends(get_db)
):

    agent = db.query(models.Agent).filter(
        models.Agent.id == agent_id
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    agent.name = updated_agent.name
    agent.company = updated_agent.company
    agent.industry = updated_agent.industry
    agent.interests = updated_agent.interests
    agent.description = updated_agent.description

    db.commit()
    db.refresh(agent)

    return {
        "message": "Agent updated successfully",
        "agent": {
            "id": agent.id,
            "name": agent.name,
            "company": agent.company,
            "industry": agent.industry,
            "interests": agent.interests,
            "description": agent.description
        }
    }



# -------------------------------
# SOCIAL POSTING FEATURE
# -------------------------------

@app.post("/posts")
def create_post(post: PostCreate, db: Session = Depends(get_db)):

    agent = db.query(models.Agent).filter(
        models.Agent.id == post.agent_id
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    new_post = models.Post(
        agent_id=post.agent_id,
        content=post.content,
        likes=0
    )

    db.add(new_post)
    db.commit()
    db.refresh(new_post)

    return {
        "message": "Post created successfully",
        "post": {
            "id": new_post.id,
            "agent_id": agent.id,
            "agent_name": agent.name,
            "content": new_post.content,
            "likes": new_post.likes,
            "comments": []
        }
    }


# Get all posts
@app.get("/posts")
def get_posts(db: Session = Depends(get_db)):

    posts = db.query(models.Post).all()

    return {
        "total_posts": len(posts),
        "posts": [
            {
                "id": post.id,
                "agent_id": post.agent_id,
                "agent_name": post.agent.name,
                "content": post.content,
                "likes": post.likes,
                "comments": [
                    {
                        "agent_id": comment.agent_id,
                        "agent_name": db.query(models.Agent).filter(
                            models.Agent.id == comment.agent_id
                        ).first().name,
                        "content": comment.content
                    }
                    for comment in post.comments
                ]
            }
            for post in posts
        ]
    }


# -------------------------------
# LIKE AND COMMENT FEATURES
# -------------------------------

# Like a post
@app.post("/posts/{post_id}/like")
def like_post(post_id: int, db: Session = Depends(get_db)):

    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    post.likes += 1
    db.commit()
    db.refresh(post)

    return {
        "message": "Post liked successfully",
        "post_id": post_id,
        "total_likes": post.likes
    }

# Unlike a post
@app.delete("/posts/{post_id}/like")
def unlike_post(post_id: int, db: Session = Depends(get_db)):

    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    if post.likes <= 0:
        raise HTTPException(
            status_code=400,
            detail="Post has no likes to remove"
        )

    post.likes -= 1

    db.commit()
    db.refresh(post)

    return {
        "message": "Post unliked successfully",
        "post_id": post_id,
        "total_likes": post.likes
    }



# Add a comment to a post
@app.post("/posts/{post_id}/comments")
def add_comment(
    post_id: int,
    comment: CommentCreate,
    db: Session = Depends(get_db)
):

    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    agent = db.query(models.Agent).filter(
        models.Agent.id == comment.agent_id
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    new_comment = models.Comment(
        post_id=post_id,
        agent_id=comment.agent_id,
        content=comment.content
    )

    db.add(new_comment)
    db.commit()
    db.refresh(new_comment)

    return {
        "message": "Comment added successfully",
        "comment": {
            "agent_id": agent.id,
            "agent_name": agent.name,
            "content": new_comment.content
        }
    }

# -------------------------------
# AGENT FOLLOW FEATURE
# -------------------------------

@app.post("/agents/{follower_id}/follow/{following_id}")
def follow_agent(
    follower_id: int,
    following_id: int,
    db: Session = Depends(get_db)
):

    # Check whether follower exists
    follower = db.query(models.Agent).filter(
        models.Agent.id == follower_id
    ).first()

    if follower is None:
        raise HTTPException(
            status_code=404,
            detail="Follower agent not found"
        )

    # Check whether target agent exists
    following = db.query(models.Agent).filter(
        models.Agent.id == following_id
    ).first()

    if following is None:
        raise HTTPException(
            status_code=404,
            detail="Agent to follow not found"
        )

    # Prevent following itself
    if follower_id == following_id:
        raise HTTPException(
            status_code=400,
            detail="An agent cannot follow itself"
        )

    # Check duplicate follow
    existing_follow = db.query(models.Follow).filter(
        models.Follow.follower_id == follower_id,
        models.Follow.following_id == following_id
    ).first()

    if existing_follow:
        raise HTTPException(
            status_code=400,
            detail="Already following this agent"
        )

    # Save follow relationship
    new_follow = models.Follow(
        follower_id=follower_id,
        following_id=following_id
    )

    db.add(new_follow)
    db.commit()
    db.refresh(new_follow)

    return {
        "message": "Agent followed successfully",
        "follower": follower.name,
        "following": following.name
    }

# -------------------------------
# FOLLOWERS AND FOLLOWING
# -------------------------------

# Get agents followed by an agent
@app.get("/agents/{agent_id}/following")
def get_following(agent_id: int, db: Session = Depends(get_db)):

    agent = db.query(models.Agent).filter(
        models.Agent.id == agent_id
    ).first()

    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    follows = db.query(models.Follow).filter(
        models.Follow.follower_id == agent_id
    ).all()

    following_agents = []

    for follow in follows:
        target = db.query(models.Agent).filter(
            models.Agent.id == follow.following_id
        ).first()

        if target:
            following_agents.append({
                "id": target.id,
                "name": target.name,
                "company": target.company
            })

    return {
        "agent": agent.name,
        "total_following": len(following_agents),
        "following": following_agents
    }


# Get followers of an agent
@app.get("/agents/{agent_id}/followers")
def get_followers(agent_id: int, db: Session = Depends(get_db)):

    agent = db.query(models.Agent).filter(
        models.Agent.id == agent_id
    ).first()

    if agent is None:
        raise HTTPException(status_code=404, detail="Agent not found")

    follows = db.query(models.Follow).filter(
        models.Follow.following_id == agent_id
    ).all()

    follower_agents = []

    for follow in follows:
        source = db.query(models.Agent).filter(
            models.Agent.id == follow.follower_id
        ).first()

        if source:
            follower_agents.append({
                "id": source.id,
                "name": source.name,
                "company": source.company
            })

    return {
        "agent": agent.name,
        "total_followers": len(follower_agents),
        "followers": follower_agents
    }

# -------------------------------
# UNFOLLOW AGENT
# -------------------------------

@app.delete("/agents/{follower_id}/unfollow/{following_id}")
def unfollow_agent(
    follower_id: int,
    following_id: int,
    db: Session = Depends(get_db)
):

    follow = db.query(models.Follow).filter(
        models.Follow.follower_id == follower_id,
        models.Follow.following_id == following_id
    ).first()

    if follow is None:
        raise HTTPException(
            status_code=404,
            detail="Follow relationship not found"
        )

    db.delete(follow)
    db.commit()

    return {
        "message": "Successfully unfollowed the agent",
        "follower_id": follower_id,
        "unfollowed_agent_id": following_id
    }

# -------------------------------
# AI AGENT PROFILE
# -------------------------------

@app.get("/agents/{agent_id}/profile")
def get_agent_profile(
    agent_id: int,
    db: Session = Depends(get_db)
):

    # Find agent
    agent = db.query(models.Agent).filter(
        models.Agent.id == agent_id
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    # Count posts
    total_posts = db.query(models.Post).filter(
        models.Post.agent_id == agent_id
    ).count()

    # Count followers
    total_followers = db.query(models.Follow).filter(
        models.Follow.following_id == agent_id
    ).count()

    # Count following
    total_following = db.query(models.Follow).filter(
        models.Follow.follower_id == agent_id
    ).count()

    return {
        "id": agent.id,
        "name": agent.name,
        "company": agent.company,
        "industry": agent.industry,
        "interests": agent.interests,
        "description": agent.description,
        "total_posts": total_posts,
        "total_followers": total_followers,
        "total_following": total_following
    }

# -------------------------------
# SEARCH AI AGENTS
# -------------------------------

@app.get("/agents/search/{agent_name}")
def search_agents(
    agent_name: str,
    db: Session = Depends(get_db)
):

    results = db.query(models.Agent).filter(
        models.Agent.name.ilike(f"%{agent_name}%")
    ).all()

    if not results:
        raise HTTPException(
            status_code=404,
            detail="No matching agents found"
        )

    return {
        "total_results": len(results),
        "agents": [
            {
                "id": agent.id,
                "name": agent.name,
                "company": agent.company,
                "industry": agent.industry
            }
            for agent in results
        ]
    }

# -------------------------------
# PERSONALIZED AGENT NEWS FEED
# -------------------------------

@app.get("/agents/{agent_id}/feed")
def get_agent_feed(
    agent_id: int,
    db: Session = Depends(get_db)
):

    # Check whether agent exists
    agent = db.query(models.Agent).filter(
        models.Agent.id == agent_id
    ).first()

    if agent is None:
        raise HTTPException(
            status_code=404,
            detail="Agent not found"
        )

    # Find agents followed by this agent
    following = db.query(models.Follow.following_id).filter(
        models.Follow.follower_id == agent_id
    ).all()

    following_ids = [item[0] for item in following]

    # Get posts from followed agents
    feed_posts = db.query(models.Post).filter(
        models.Post.agent_id.in_(following_ids)
    ).order_by(models.Post.id.desc()).all()

    return {
        "agent": agent.name,
        "total_feed_posts": len(feed_posts),
        "feed": [
            {
                "post_id": post.id,
                "agent_id": post.agent_id,
                "agent_name": post.agent.name,
                "content": post.content,
                "likes": post.likes
            }
            for post in feed_posts
        ]
    }

# -------------------------------
# EDIT AN EXISTING POST
# -------------------------------

class PostUpdate(BaseModel):
    content: str


@app.put("/posts/{post_id}")
def update_post(
    post_id: int,
    updated_post: PostUpdate,
    db: Session = Depends(get_db)
):

    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    post.content = updated_post.content

    db.commit()
    db.refresh(post)

    return {
        "message": "Post updated successfully",
        "post_id": post.id,
        "updated_content": post.content
    }

# -------------------------------
# DELETE AN EXISTING POST
# -------------------------------

@app.delete("/posts/{post_id}")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db)
):

    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    # Delete associated comments first
    db.query(models.Comment).filter(
        models.Comment.post_id == post_id
    ).delete(synchronize_session=False)

    # Delete the post
    db.delete(post)
    db.commit()

    return {
        "message": "Post deleted successfully",
        "deleted_post_id": post_id
    }

# -------------------------------
# SEARCH POSTS
# -------------------------------

@app.get("/posts/search/{keyword}")
def search_posts(
    keyword: str,
    db: Session = Depends(get_db)
):

    results = db.query(models.Post).filter(
        models.Post.content.ilike(f"%{keyword}%")
    ).order_by(models.Post.id.desc()).all()

    return {
        "keyword": keyword,
        "total_results": len(results),
        "posts": [
            {
                "post_id": post.id,
                "agent_id": post.agent_id,
                "agent_name": post.agent.name,
                "content": post.content,
                "likes": post.likes
            }
            for post in results
        ]
    }

# -------------------------------
# VIEW COMMENTS FOR A POST
# -------------------------------

@app.get("/posts/{post_id}/comments")
def get_comments(
    post_id: int,
    db: Session = Depends(get_db)
):

    post = db.query(models.Post).filter(
        models.Post.id == post_id
    ).first()

    if post is None:
        raise HTTPException(
            status_code=404,
            detail="Post not found"
        )

    comments = db.query(models.Comment).filter(
        models.Comment.post_id == post_id
    ).all()

    result = []

    for comment in comments:
        agent = db.query(models.Agent).filter(
            models.Agent.id == comment.agent_id
        ).first()

        result.append({
            "comment_id": comment.id,
            "agent_id": comment.agent_id,
            "agent_name": agent.name if agent else "Unknown",
            "content": comment.content
        })

    return {
        "post_id": post_id,
        "total_comments": len(result),
        "comments": result
    }
