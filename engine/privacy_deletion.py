"""Admin-only account and community-data deletion helpers.

These helpers must only be called from the server-side administrator screen
with a Supabase service-role client. Never expose that client to the browser.
"""


def get_member_data_summary(admin_client, user_id):
    """Count community records and detect other members' comments on owned posts."""
    if admin_client is None:
        raise RuntimeError("SUPABASE_SERVICE_ROLE_KEY 설정이 필요합니다.")

    posts = (
        admin_client.table("board_posts")
        .select("id", count="exact")
        .eq("author_id", str(user_id))
        .limit(1001)
        .execute()
    )
    post_ids = [row["id"] for row in (posts.data or [])]
    post_count = int(posts.count or 0)
    if post_count > 1000:
        raise RuntimeError("게시글이 1,000개를 초과합니다. 자동 삭제를 중단하고 Supabase에서 페이지 단위로 수동 검토해야 합니다.")

    comments = (
        admin_client.table("board_comments")
        .select("id", count="exact", head=True)
        .eq("author_id", str(user_id))
        .execute()
    )
    other_comments = 0
    if post_ids:
        dependent = (
            admin_client.table("board_comments")
            .select("id", count="exact", head=True)
            .in_("post_id", post_ids)
            .neq("author_id", str(user_id))
            .execute()
        )
        other_comments = int(dependent.count or 0)

    return {
        "posts": post_count,
        "comments": int(comments.count or 0),
        "other_comments_on_posts": other_comments,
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
    if summary["other_comments_on_posts"]:
        raise RuntimeError(
            "회원 게시글에 다른 회원의 댓글 "
            f'{summary["other_comments_on_posts"]}개가 연결되어 있습니다. '
            "제3자 댓글을 보호하기 위해 자동 삭제를 중단했습니다. 게시글·댓글 관계를 수동 검토해 주세요."
        )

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
