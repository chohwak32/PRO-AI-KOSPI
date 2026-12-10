"""Public research-feed adapters for PICKSTOCK AI.

Only publicly accessible RSS/Atom feeds are consumed. No login/session bypass,
private content scraping, or automated extraction of paywalled material.
"""
from datetime import datetime, timezone
import re
import xml.etree.ElementTree as ET

import requests
import streamlit as st

YOUTUBE_CHANNEL_ID = "UCMupe3fvv1-Hi3SRxZzSsTw"


def _secret(name, default=""):
    try:
        return st.secrets.get(name, default)
    except Exception:
        return default


def _youtube_channel_id():
    # Verified public channel ID for @미국주식 - 미국 주식 채널, 에디 Eddie.
    return str(_secret("YOUTUBE_CHANNEL_ID", YOUTUBE_CHANNEL_ID)).strip()


def _parse_feed(url, source, limit=12):
    response = requests.get(
        url,
        headers={"User-Agent": "Mozilla/5.0 (compatible; PICKSTOCKAI/1.0)"},
        timeout=12,
    )
    response.raise_for_status()
    root = ET.fromstring(response.content)
    entries = []
    for node in root.findall(".//item") + root.findall(".//{http://www.w3.org/2005/Atom}entry"):
        def child_text(names):
            for name in names:
                found = node.find(name)
                if found is not None and found.text:
                    return found.text.strip()
            return ""
        title = child_text(["title", "{http://www.w3.org/2005/Atom}title"])
        link = child_text(["link"])
        if not link:
            atom_link = node.find("{http://www.w3.org/2005/Atom}link")
            if atom_link is not None:
                link = atom_link.attrib.get("href", "")
        published = child_text(["pubDate", "published", "updated",
                                "{http://www.w3.org/2005/Atom}published",
                                "{http://www.w3.org/2005/Atom}updated"])
        summary = child_text(["description", "summary",
                              "{http://www.w3.org/2005/Atom}summary"])
        if title and link:
            entries.append({
                "출처": source,
                "제목": re.sub(r"<[^>]+>", " ", title).strip(),
                "게시 시각": published,
                "요약": re.sub(r"<[^>]+>", " ", summary).strip()[:500],
                "링크": link,
            })
        if len(entries) >= limit:
            break
    return entries


@st.cache_data(ttl=900, show_spinner=False)
def load_public_research(limit=12):
    results = []
    status = []
    # YouTube's official public RSS feed; resolve the channel ID from its public page.
    try:
        channel_id = _youtube_channel_id()
        url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + channel_id
        results.extend(_parse_feed(url, "미국주식 유튜브", limit))
        status.append("유튜브: 공개 최신 영상 피드 연결")
    except Exception as exc:
        status.append("유튜브: 공개 피드 확인 실패 (" + str(exc)[:160] + ")")

    # Official public YouTube RSS for 삼프로TV (@3protv). Only public metadata
    # (title, publication date, description) is used; no transcripts or paid content.
    threepro_channel_id = str(_secret("THREEPROTV_CHANNEL_ID", "UChlv4GSd7OQl3js-jkLOnFA")).strip()
    threepro_feed = str(_secret("THREEPROTV_RSS_URL", "")).strip()
    if not threepro_feed and threepro_channel_id:
        threepro_feed = "https://www.youtube.com/feeds/videos.xml?channel_id=" + threepro_channel_id
    if threepro_feed:
        try:
            results.extend(_parse_feed(threepro_feed, "삼프로TV", limit))
            status.append("삼프로TV: 공식 공개 YouTube RSS 연결")
        except Exception as exc:
            status.append("삼프로TV: 공개 RSS 수집 실패 (" + str(exc)[:160] + ")")
    else:
        status.append("삼프로TV: 공개 RSS 주소 미설정. 회원 전용 콘텐츠는 자동 수집하지 않음")

    return results, status, datetime.now(timezone.utc).isoformat()
