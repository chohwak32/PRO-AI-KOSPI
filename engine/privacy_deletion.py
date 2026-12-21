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


def run_privacy_deletion_self_test(admin_client):
    import secrets, uuid
    if admin_client is None:
        raise RuntimeError('SUPABASE_SERVICE_ROLE_KEY 설정이 필요합니다.')
    marker = uuid.uuid4().hex
    email = 'privacy-test-' + marker + '@example.com'
    password = secrets.token_urlsafe(32)
    user_id = post_id = comment_id = None
    completed = False
    try:
        created = admin_client.auth.admin.create_user({'email': email, 'password': password, 'email_confirm': True, 'user_metadata': {'display_name': '개인정보 삭제 테스트 계정'}})
        test_user = getattr(created, 'user', None)
        user_id = getattr(test_user, 'id', None)
        if not user_id:
            raise RuntimeError('테스트 Auth 계정 ID를 확인하지 못했습니다.')
        post_result = admin_client.table('board_posts').insert({'category':'자유게시판','title':'[자동삭제 테스트] '+marker[:12],'content':'개인정보 삭제 자체 테스트용 임시 게시글입니다.','ticker':None,'stock_name':None,'author_id':str(user_id),'author_name':'삭제 테스트 계정','status':'published'}).execute()
        post = (post_result.data or [None])[0]
        post_id = post.get('id') if post else None
        if post_id is None:
            raise RuntimeError('테스트 게시글 생성 결과를 확인하지 못했습니다.')
        comment_result = admin_client.table('board_comments').insert({'post_id':int(post_id),'content':'개인정보 삭제 자체 테스트용 임시 댓글입니다.','author_id':str(user_id),'author_name':'삭제 테스트 계정'}).execute()
        comment = (comment_result.data or [None])[0]
        comment_id = comment.get('id') if comment else None
        if comment_id is None:
            raise RuntimeError('테스트 댓글 생성 결과를 확인하지 못했습니다.')
        before = get_member_data_summary(admin_client, user_id)
        if before != {'posts':1,'comments':1,'other_comments_on_posts':0}:
            raise RuntimeError('삭제 전 테스트 데이터 집계가 예상과 다릅니다: ' + str(before))
        result = delete_member_and_data(admin_client, user_id)
        rp = admin_client.table('board_posts').select('id',count='exact',head=True).eq('author_id',str(user_id)).execute()
        rc = admin_client.table('board_comments').select('id',count='exact',head=True).eq('author_id',str(user_id)).execute()
        if int(rp.count or 0) or int(rc.count or 0):
            raise RuntimeError('삭제 후에도 테스트 게시글 또는 댓글이 남아 있습니다.')
        try:
            lookup = admin_client.auth.admin.get_user_by_id(str(user_id))
            if getattr(lookup,'user',None) is not None:
                raise RuntimeError('삭제 후에도 테스트 Auth 계정이 조회됩니다.')
        except RuntimeError:
            raise
        except Exception as exc:
            status = getattr(exc,'status',None) or getattr(exc,'status_code',None)
            msg = str(exc).lower()
            if status not in (400,404) and 'not found' not in msg and 'user not found' not in msg:
                raise RuntimeError('Auth 계정 삭제 여부를 확인하지 못했습니다. Supabase에서 직접 확인해 주세요.') from exc
        completed = True
        return {'passed':True,'email':email,'posts_deleted':result['posts'],'comments_deleted':result['comments'],'auth_deleted':True}
    finally:
        if not completed:
            try:
                if comment_id is not None:
                    admin_client.table('board_comments').delete().eq('id',comment_id).execute()
                if post_id is not None:
                    admin_client.table('board_posts').delete().eq('id',post_id).execute()
                if user_id:
                    try: admin_client.auth.admin.delete_user(str(user_id))
                    except Exception: pass
            except Exception: pass


__all__ = ['get_member_data_summary', 'delete_member_and_data', 'run_privacy_deletion_self_test']
