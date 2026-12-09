"""Supabase-backed public discussion board for PICKSTOCK AI."""
from datetime import datetime, timezone

CATEGORIES = ["공지사항", "자유게시판", "종목 토론방", "AI 추천주 토론", "투자 수익 인증", "고객 문의·건의"]


def _table(client, name):
    if client is None:
        raise RuntimeError("Supabase 연결이 필요합니다. Streamlit Secrets의 SUPABASE_URL과 SUPABASE_ANON_KEY를 확인해 주세요.")
    return client.table(name)


def list_posts(client, category="전체", keyword="", limit=100):
    query = _table(client, "board_posts").select(
        "id,title,content,category,ticker,stock_name,author_name,author_id,created_at,updated_at"
    ).eq("status", "published")
    if category and category != "전체":
        query = query.eq("category", category)
    if keyword:
        safe = str(keyword).replace("%", "").replace(",", " ").strip()[:60]
        if safe:
            query = query.ilike("title", f"%{safe}%")
    result = query.order("created_at", desc=True).limit(min(max(int(limit), 1), 200)).execute()
    return result.data or []


def get_post(client, post_id):
    result = _table(client, "board_posts").select(
        "id,title,content,category,ticker,stock_name,author_name,author_id,created_at,updated_at"
    ).eq("id", int(post_id)).eq("status", "published").limit(1).execute()
    return (result.data or [None])[0]


def create_post(client, user, category, title, content, ticker="", stock_name=""):
    if not user or not user.get("id"):
        raise RuntimeError("글을 작성하려면 로그인해 주세요.")
    title = str(title).strip()
    content = str(content).strip()
    if not title or len(title) > 120:
        raise ValueError("제목은 1~120자까지 입력할 수 있습니다.")
    if not content or len(content) > 10000:
        raise ValueError("내용은 1~10,000자까지 입력할 수 있습니다.")
    if category not in CATEGORIES:
        raise ValueError("올바른 게시판 분류를 선택해 주세요.")
    if category == "종목 토론방" and not (str(ticker).strip() or str(stock_name).strip()):
        raise ValueError("종목 토론에는 종목명 또는 종목코드를 입력해 주세요.")
    row = {
        "category": category, "title": title, "content": content,
        "ticker": str(ticker).strip()[:12] or None,
        "stock_name": str(stock_name).strip()[:60] or None,
        "author_id": user["id"],
        "author_name": str(user.get("display_name") or user.get("email", "회원"))[:40],
        "status": "published",
    }
    result = _table(client, "board_posts").insert(row).execute()
    return (result.data or [{}])[0]


def list_comments(client, post_id):
    result = _table(client, "board_comments").select(
        "id,post_id,content,author_id,author_name,created_at"
    ).eq("post_id", int(post_id)).order("created_at", desc=False).limit(300).execute()
    return result.data or []


def create_comment(client, user, post_id, content):
    if not user or not user.get("id"):
        raise RuntimeError("댓글을 작성하려면 로그인해 주세요.")
    content = str(content).strip()
    if not content or len(content) > 2000:
        raise ValueError("댓글은 1~2,000자까지 입력할 수 있습니다.")
    row = {
        "post_id": int(post_id), "content": content,
        "author_id": user["id"],
        "author_name": str(user.get("display_name") or user.get("email", "회원"))[:40],
    }
    result = _table(client, "board_comments").insert(row).execute()
    return (result.data or [{}])[0]


def delete_post(admin_client, post_id):
    if admin_client is None:
        raise RuntimeError("관리자 삭제에는 SUPABASE_SERVICE_ROLE_KEY 설정이 필요합니다.")
    _table(admin_client, "board_posts").delete().eq("id", int(post_id)).execute()


def delete_comment(admin_client, comment_id):
    if admin_client is None:
        raise RuntimeError("관리자 삭제에는 SUPABASE_SERVICE_ROLE_KEY 설정이 필요합니다.")
    _table(admin_client, "board_comments").delete().eq("id", int(comment_id)).execute()
