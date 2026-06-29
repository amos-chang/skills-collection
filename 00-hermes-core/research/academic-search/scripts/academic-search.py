#!/usr/bin/env python3
"""
Academic Search — 学术检索工具（全球 + 日韩 + 书籍）
用法: python3 academic-search.py <关键词> [--sources ...] [--limit N] [--json]

数据源:
  openalex   — 全球学术索引 2.5 亿条，免费无 key
  crossref   — 全球 DOI 注册中心
  cinii      — 日本国立情报学研究所学术论文 (API 公开)
  ndl        — 日本国会図書館（需免费注册 API key）
  riss       — 韩国教育学术情报院（可能需韩国 IP）
  kci        — 韩国学术期刊引文索引
  bibli      — Open Library 全球书籍搜索

依赖: pip install pyalex requests
"""

import argparse
import json
import sys


def search_openalex(query, limit=10):
    """OpenAlex — 2.5亿学术作品，全球覆盖"""
    from pyalex import Works
    results = Works().search(query).get()
    papers = []
    for r in results[:limit]:
        papers.append({
            "source": "OpenAlex",
            "title": r.get("title", ""),
            "doi": r.get("doi", ""),
            "year": r.get("publication_year", ""),
            "authors": [a.get("author", {}).get("display_name", "?") for a in r.get("authorships", [])[:4]],
            "journal": r.get("primary_location", {}).get("source", {}).get("display_name", ""),
            "url": f"https://doi.org/{r.get('doi','').replace('https://doi.org/','')}" if r.get("doi") else "",
            "type": r.get("type", ""),
            "cited_by": r.get("cited_by_count", 0),
        })
    return papers


def search_crossref(query, limit=10):
    """CrossRef — DOI 注册中心"""
    import requests
    r = requests.get("https://api.crossref.org/works",
        params={"query": query, "rows": limit, "sort": "relevance"}, timeout=15)
    data = r.json()
    papers = []
    for item in data.get("message", {}).get("items", []):
        papers.append({
            "source": "CrossRef",
            "title": (item.get("title") or ["N/A"])[0],
            "doi": item.get("DOI", ""),
            "year": (item.get("published-print") or item.get("published-online") or {}).get("date-parts", [[None]])[0][0],
            "authors": [a.get("family", "?") for a in item.get("author", [])[:4]],
            "journal": (item.get("container-title") or ["N/A"])[0],
            "url": f"https://doi.org/{item.get('DOI','')}" if item.get("DOI") else "",
            "type": item.get("type", ""),
            "cited_by": item.get("is-referenced-by-count", 0),
        })
    return papers


def search_cinii(query, limit=10):
    """CiNii — 日本国立情报学研究所 学术论文 (API 完全公开)"""
    import requests
    r = requests.get("https://cir.nii.ac.jp/api/opensearch",
        params={"q": query, "format": "json", "count": limit, "lang": "ja"},
        headers={"User-Agent": "AcademicSearch/1.0"}, timeout=15)
    data = r.json()
    papers = []
    for item in data.get("items", []):
        papers.append({
            "source": "CiNii (日本)",
            "title": item.get("title", ""),
            "doi": item.get("doi", ""),
            "year": item.get("year", ""),
            "authors": [a.get("name", "") for a in item.get("author", []) if isinstance(a, dict)],
            "journal": item.get("journal_title", ""),
            "url": item.get("link", ""),
        })
    return papers or [{"info": "CiNii 无结果或网络不通"}]


def search_ndl(query, limit=10):
    """NDL — 日本国会図書館（需免费注册 API key）"""
    return [{"source": "NDL (日本国会図書館)",
             "info": "需免费注册 API key: https://developer.ndl.go.jp/"}]


def search_riss(query, limit=10):
    """RISS — 韩国教育学术情报院"""
    import requests
    try:
        requests.get("http://www.riss.kr/search/Search.do",
            params={"query": query, "rows": limit, "format": "json"},
            headers={"User-Agent": "AcademicSearch/1.0"}, timeout=15)
        return [{"source": "RISS (韩国)", "info": "返回非 JSON，可能需韩国 IP"}]
    except Exception as e:
        return [{"error": f"RISS: {e}"}]


def search_kci(query, limit=10):
    """KCI — 韩国学术期刊引文索引"""
    return [{"source": "KCI (韩国)",
             "info": "KCI 论文可通过 OpenAlex 搜索 Korean 机构覆盖更多",
             "web_url": "https://www.kci.go.kr/"}]


def search_openlibrary(query, limit=10):
    """Open Library — 全球书籍"""
    import requests
    r = requests.get("https://openlibrary.org/search.json",
        params={"q": query, "limit": limit}, timeout=15)
    data = r.json()
    papers = []
    for doc in data.get("docs", [])[:limit]:
        papers.append({
            "source": "Open Library",
            "title": doc.get("title", ""),
            "year": doc.get("first_publish_year", ""),
            "authors": doc.get("author_name", [])[:4],
            "url": f"https://openlibrary.org{doc.get('key','')}",
            "type": "book",
            "isbn": (doc.get("isbn") or [""])[0],
        })
    return papers


SOURCES = {
    "openalex": search_openalex,
    "crossref": search_crossref,
    "cinii": search_cinii,
    "ndl": search_ndl,
    "riss": search_riss,
    "kci": search_kci,
    "bibli": search_openlibrary,
}

SOURCE_DESC = {
    "openalex": "OpenAlex — 全球 2.5 亿学术作品",
    "crossref": "CrossRef — 全球 DOI 注册中心",
    "cinii": "CiNii — 日本 NII 学术论文 (API 公开)",
    "ndl": "NDL — 日本国会図書館 (需注册)",
    "riss": "RISS — 韩国教育学术情报院",
    "kci": "KCI — 韩国期刊引文索引",
    "bibli": "Open Library — 全球书籍",
}


def main():
    parser = argparse.ArgumentParser(
        description="学术检索 — 全球 + 日韩 + 书籍",
        epilog="""数据源:
  openalex  — 全球 2.5亿学术作品
  crossref  — 全球 DOI 注册中心
  cinii     — 日本 NII 学术论文
  ndl       — 日本国会図書館
  riss      — 韩国教育学术情报院
  kci       — 韩国期刊引文索引
  bibli     — Open Library 全球书籍

示例:
  academic-search "fried chicken batter"
  academic-search "唐揚げ 衣 サクサク" --sources cinii
  academic-search "치킨 튀김옷" --sources riss,kci
  academic-search "starch" --sources openalex,crossref --limit 20 --json
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("query", help="搜索关键词（支持多语言）")
    parser.add_argument("--sources", default="openalex,crossref,bibli",
                        help="数据源逗号分隔 (默认: openalex,crossref,bibli)")
    parser.add_argument("--limit", type=int, default=10, help="每源返回条数")
    parser.add_argument("--json", action="store_true", help="JSON 格式输出")
    args = parser.parse_args()

    selected = [s.strip().lower() for s in args.sources.split(",")]
    all_papers = []

    for src in selected:
        if src in SOURCES:
            print(f"  🔍 {src} — {SOURCE_DESC.get(src, src)}", file=sys.stderr)
            try:
                all_papers.extend(SOURCES[src](args.query, args.limit))
            except Exception as e:
                print(f"  ❌ {src} 出错: {e}", file=sys.stderr)
        else:
            print(f"  ⚠️  未知数据源: {src}", file=sys.stderr)

    if args.json:
        print(json.dumps(all_papers, ensure_ascii=False, indent=2))
    else:
        print(f"\n{'='*70}")
        print(f"  检索: {args.query}")
        print(f"  数据源: {', '.join(selected)} | 总计: {len(all_papers)} 条")
        print(f"{'='*70}\n")
        for i, p in enumerate(all_papers, 1):
            title = p.get("title", "N/A")
            print(f"  [{i}] {title}")
            print(f"      来源: {p.get('source','?')} | 年份: {p.get('year','?')} | 引用: {p.get('cited_by',0)}")
            if p.get("authors"):
                print(f"      作者: {', '.join(p['authors'][:3])}")
            if p.get("doi"):
                print(f"      DOI: {p['doi']}")
            if p.get("url"):
                print(f"      链接: {p['url']}")
            if p.get("journal"):
                print(f"      期刊: {p['journal']}")
            if p.get("isbn"):
                print(f"      ISBN: {p['isbn']}")
            if p.get("error"):
                print(f"      ⚠️  {p['error']}")
            if p.get("info"):
                print(f"      ℹ️  {p['info']}")
            print()


if __name__ == "__main__":
    main()
