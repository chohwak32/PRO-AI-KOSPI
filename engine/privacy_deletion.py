"""Admin-only account and community-data deletion helpers.

These helpers must only be called from the server-side administrator screen
with a Supabase service-role client. Never expose that client to the browser.
"""


def get_member_data_summary(admin_client, user_id):
    """Count community records owned by a member before an irreversible deletion."""
    if admin_client is None:
        raise RuntimeError("SUPABASE_SERVICE_ROLE_KEY 설정이 필요합니다.")

    posts = (
        admin_client.table("board_posts")
        .select("id", count="exact", head=True)
        .eq("author_id", str(user_id))
        .execute()
    )
    comments = (
        admin_client.table("board_comments")
        .select("id", count="exact", head=True)
        .eq("author_id", str(user_id))
        .execute()
    )
    return {
        "posts": int(posts.count or 0),
        "comments": int(comments.count or 0),
    }


def delete_member_and_data(admin_client, user_id):
    """Delete a member's own comments, posts, then Auth account.

    Auth deletion is deliberately last. If a board operation fails (for
    example, because related comments or foreign-key rules block deletion),
    the Auth account is retained so the operator can investigate and retry.
    """
    if admin_client is None:
        raise RuntimeError("SUPABASE_SERVICE_ROLE_KEY 설정이 필요합니다.")

    summary = get_member_data_summary(admin_client, user_id)

    # Remove the member's own comments before their posts.
    (
        admin_client.table("board_comments")
        .delete()
        .eq("author_id", str(user_id))
        .execute()
    )

    # Delete only posts authored by this member. If the database rejects a
    # delete due to dependent records, stop before deleting the Auth account.
    (
        admin_client.table("board_posts")
        .delete()
        .eq("author_id", str(user_id))
        .execute()
    )

    # Do not silently report success if Auth deletion fails.
    auth_result = admin_client.auth.admin.delete_user(str(user_id))
    return {
        "posts": summary["posts"],
        "comments": summary["comments"],
        "auth_result": auth_result,
    }


__all__ = ["get_member_data_summary", "delete_member_and_data"]
