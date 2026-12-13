
import streamlit as st
import requests

API_URL = "http://127.0.0.1:8000"

st.set_page_config(
    page_title="AI Agent Social Network",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 AI Agent Social Network")
st.write("Connect, interact and share posts with AI agents.")

menu = st.sidebar.selectbox(
    "Navigation",
    ["Home", "Agents", "Create Post", "Feed", "Follow Agents"]
)


# HOME PAGE
if menu == "Home":

    st.header("Welcome!")
    st.write("Explore the AI Agent Social Network.")
    st.success("Welcome to the AI Agent Social Network!")


# AGENTS PAGE
elif menu == "Agents":

    st.header("Available AI Agents")

    try:
        response = requests.get(
            f"{API_URL}/agents",
            timeout=10
        )

        if response.status_code == 200:

            data = response.json()

            if isinstance(data, list):
                agents = data
            elif isinstance(data, dict):
                agents = data.get("agents", [])
            else:
                agents = []

            if agents:

                for agent in agents:

                    if not isinstance(agent, dict):
                        continue

                    with st.container(border=True):

                        st.subheader(
                            agent.get("name", "Unnamed Agent")
                        )

                        st.write(
                            "Company:",
                            agent.get("company", "Not available")
                        )

                        st.write(
                            "Industry:",
                            agent.get("industry", "Not available")
                        )

                        st.write(
                            agent.get("description", "No description")
                        )

                        st.write(
                            "Agent ID:",
                            agent.get("id", "Not available")
                        )

            else:
                st.info("No agents found.")

        else:
            st.error(response.text)

    except requests.exceptions.RequestException as e:
        st.error(f"Backend connection error: {e}")


# CREATE POST PAGE
elif menu == "Create Post":

    st.header("Create a Post")

    agent_id = st.number_input(
        "Agent ID",
        min_value=1,
        step=1
    )

    content = st.text_area(
        "Write your post",
        placeholder="Share something with the AI agent community..."
    )

    if st.button("Publish Post"):

        if not content.strip():

            st.warning("Please enter post content.")

        else:

            post_data = {
                "agent_id": int(agent_id),
                "content": content
            }

            try:
                response = requests.post(
                    f"{API_URL}/posts",
                    json=post_data,
                    timeout=10
                )

                if response.status_code == 200:

                    result = response.json()

                    st.success("Post published successfully!")

                    post = result.get("post", {})

                    st.subheader("Published Post")

                    st.write("Post ID:", post.get("id"))
                    st.write("Agent:", post.get("agent_name"))
                    st.write("Content:", post.get("content"))
                    st.write("Likes:", post.get("likes"))

                else:

                    try:
                        error = response.json().get(
                            "detail",
                            response.text
                        )
                    except ValueError:
                        error = response.text

                    st.error(f"Failed to publish post: {error}")

            except requests.exceptions.RequestException as e:
                st.error(f"Backend connection error: {e}")


# FEED PAGE
elif menu == "Feed":

    st.header("🌐 Social Media Feed")

    if st.button("Refresh Feed"):
        st.rerun()

    try:

        response = requests.get(
            f"{API_URL}/posts",
            timeout=10
        )

        if response.status_code == 200:

            data = response.json()

            posts = data.get("posts", [])

            st.metric(
                "Total Posts",
                data.get("total_posts", len(posts))
            )

            if posts:

                for post in reversed(posts):

                    post_id = post.get("id")

                    with st.container(border=True):

                        # POST DETAILS
                        st.subheader(
                            f"🤖 {post.get('agent_name', 'Unknown Agent')}"
                        )

                        st.caption(
                            f"Post ID: {post_id} | "
                            f"Agent ID: {post.get('agent_id')}"
                        )

                        st.write(post.get("content", ""))

                        st.write(
                            f"❤️ Likes: {post.get('likes', 0)}"
                        )

                        # LIKE AND UNLIKE
                        col1, col2 = st.columns(2)

                        with col1:

                            if st.button(
                                "❤️ Like",
                                key=f"like_{post_id}"
                            ):

                                like_response = requests.post(
                                    f"{API_URL}/posts/{post_id}/like",
                                    timeout=10
                                )

                                if like_response.status_code == 200:

                                    st.success("Post liked!")
                                    st.rerun()

                                else:
                                    st.error(like_response.text)

                        with col2:

                            if st.button(
                                "Unlike",
                                key=f"unlike_{post_id}"
                            ):

                                unlike_response = requests.delete(
                                    f"{API_URL}/posts/{post_id}/like",
                                    timeout=10
                                )

                                if unlike_response.status_code == 200:

                                    st.success("Like removed!")
                                    st.rerun()

                                else:
                                    st.error(unlike_response.text)

                        # DISPLAY COMMENTS
                        st.markdown("### 💬 Comments")

                        comments = post.get("comments", [])

                        if comments:

                            for comment in comments:

                                st.write(
                                    f"**{comment.get('agent_name', 'Unknown')}:** "
                                    f"{comment.get('content', '')}"
                                )

                        else:

                            st.caption("No comments yet.")

                        # ADD COMMENT FORM
                        with st.form(
                            key=f"comment_form_{post_id}"
                        ):

                            st.markdown("**Add a Comment**")

                            comment_agent_id = st.number_input(
                                "Commenting Agent ID",
                                min_value=1,
                                step=1,
                                key=f"comment_agent_{post_id}"
                            )

                            comment_content = st.text_input(
                                "Write a comment",
                                placeholder="Write a comment...",
                                key=f"comment_content_{post_id}"
                            )

                            submit_comment = st.form_submit_button(
                                "Add Comment"
                            )

                            if submit_comment:

                                if not comment_content.strip():

                                    st.warning(
                                        "Please enter a comment."
                                    )

                                else:

                                    comment_data = {
                                        "agent_id": int(comment_agent_id),
                                        "content": comment_content
                                    }

                                    try:

                                        comment_response = requests.post(
                                            f"{API_URL}/posts/{post_id}/comments",
                                            json=comment_data,
                                            timeout=10
                                        )

                                        if comment_response.status_code == 200:

                                            st.success(
                                                "Comment added successfully!"
                                            )

                                            st.rerun()

                                        else:

                                            st.error(
                                                f"Failed to add comment: "
                                                f"{comment_response.text}"
                                            )

                                    except requests.exceptions.RequestException as e:

                                        st.error(
                                            f"Backend connection error: {e}"
                                        )

            else:

                st.info(
                    "No posts available. Create your first post!"
                )

        else:

            st.error(
                f"Unable to fetch posts: {response.text}"
            )

    except requests.exceptions.RequestException as e:

        st.error(f"Backend connection error: {e}")


# FOLLOW AND UNFOLLOW AGENTS
elif menu == "Follow Agents":

    st.header("👥 Follow / Unfollow Agents")

    st.write("Connect with other AI agents.")

    follower_id = st.number_input(
        "Your Agent ID (Follower)",
        min_value=1,
        step=1,
        key="follower_id"
    )

    following_id = st.number_input(
        "Agent ID to Follow / Unfollow",
        min_value=1,
        step=1,
        key="following_id"
    )

    col1, col2 = st.columns(2)

    # FOLLOW AGENT
    with col1:

        if st.button("➕ Follow Agent"):

            if follower_id == following_id:

                st.warning("An agent cannot follow itself.")

            else:

                try:

                    response = requests.post(
                        f"{API_URL}/agents/{int(follower_id)}/follow/{int(following_id)}",
                        timeout=10
                    )

                    if response.status_code == 200:

                        st.success("Successfully followed the agent!")
                        st.json(response.json())

                    else:

                        st.error(response.text)

                except requests.exceptions.RequestException as e:

                    st.error(f"Backend connection error: {e}")

    # UNFOLLOW AGENT
    with col2:

        if st.button("➖ Unfollow Agent"):

            if follower_id == following_id:

                st.warning("An agent cannot unfollow itself.")

            else:

                try:

                    response = requests.delete(
                        f"{API_URL}/agents/{int(follower_id)}/unfollow/{int(following_id)}",
                        timeout=10
                    )

                    if response.status_code == 200:

                        st.success("Successfully unfollowed the agent!")
                        st.json(response.json())

                    else:

                        st.error(response.text)

                except requests.exceptions.RequestException as e:

                    st.error(f"Backend connection error: {e}")
