"""책 QR 자료실 페이지를 만든다.

주소 규칙: /r/<장>-<섹션>/  예) /r/13-01/ , 비법노트는 /r/14-n1/
장 번호는 책 전체 기준(봄 01~04, 여름 05~08, 가을 09~12, 겨울 13~16).
자료는 r/data/<id>.json 에 넣는다:
{"prompts":[{"title":"...","text":"..."}],
 "sheets":[{"title":"...","file":"files/13-01-1.pdf"}],   # r/<id>/ 안의 상대 경로
 "links":[{"title":"...","url":"https://..."}]}
실행: python3 r/build.py
"""
import json, html, os

ROOT = os.path.dirname(os.path.abspath(__file__))
SEASON = {"13": "겨울", "14": "겨울", "15": "겨울", "16": "겨울"}
SECTIONS = [
    ("13-01", "패들렛으로 롤링페이퍼 남기기"),
    ("13-02", "브루로 우리 반 1년 회고 영상 만들기"),
    ("14-01", "수학 · 스노클AI로 풀이 과정 말하기"),
    ("14-02", "수학 · 캔바 코드로 복습 게임 만들기"),
    ("14-03", "제미나이 노트북으로 교과서를 만화로 만들기"),
    ("14-n1", "비법노트 · 클래스룸 제미나이로 방학 복습 문제 만들기"),
    ("15-01", "우리 반 1년 대시보드 만들기"),
    ("15-02", "행동특성 및 종합의견 초안 쓰기"),
    ("15-03", "클리포로 교과학습발달상황 다듬기"),
    ("15-04", "바이브코딩으로 업무 도구 만들기"),
    ("15-n1", "비법노트 · Claude로 연구 보고서 작성하기"),
    ("15-n2", "비법노트 · 제미나이 노트북으로 내년 업무 도우미 만들기"),
    ("16-01", "지구를 위한 산타의 마켓 열기"),
]

CSS = """:root{color-scheme:light dark;--bg:light-dark(#f4f3f1,#141215);--paper:light-dark(#fff,#1e1b1f);--ink:light-dark(#111,#f3eff2);--sub:light-dark(#5b5658,#b9b0b5);--line:light-dark(#e4e0de,#353036);--soft:light-dark(#faf8f6,#19161a);--pt:#E3157A}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.65 "Pretendard Variable",Pretendard,"Apple SD Gothic Neo","Malgun Gothic",sans-serif;word-break:keep-all}
.wrap{max-width:760px;margin:0 auto;padding:28px 20px 64px}
.top{font-size:13px;color:var(--sub)}.top a{color:inherit}
h1{font-size:26px;line-height:1.3;margin:10px 0 4px}h2{font-size:18px;margin:34px 0 12px}
.id{display:inline-block;font:600 12px/1 ui-monospace,monospace;background:var(--ink);color:var(--paper);border-radius:6px;padding:4px 7px}
.box{background:var(--paper);border:1px solid var(--line);border-radius:16px;padding:16px 18px;margin:12px 0}
.box h3{font-size:15px;margin:0 0 10px;display:flex;justify-content:space-between;gap:12px;align-items:center}
pre{margin:0;white-space:pre-wrap;font-family:inherit;font-size:14px;line-height:1.7;background:var(--soft);border-radius:10px;padding:12px 14px}
button{font-family:inherit;font-weight:600;font-size:13px;border:1px solid var(--line);background:var(--paper);color:var(--ink);border-radius:999px;padding:6px 14px;cursor:pointer;flex:none}
button.ok{background:var(--ink);color:var(--paper)}
a.file{display:block;color:inherit;text-decoration:none}a.file:hover{border-color:var(--ink)}
.empty{color:var(--sub)}ul.list{list-style:none;padding:0;margin:0}ul.list a{display:flex;gap:10px;align-items:center;color:inherit;text-decoration:none;padding:12px 4px;border-bottom:1px solid var(--line)}
footer{margin-top:48px;font-size:13px;color:var(--sub)}"""

JS = """document.querySelectorAll('button[data-c]').forEach(b=>b.onclick=async()=>{const t=document.getElementById(b.dataset.c).innerText;try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.appendChild(a);a.select();document.execCommand('copy');a.remove()}b.textContent='복사했어요';b.classList.add('ok');setTimeout(()=>{b.textContent='복사';b.classList.remove('ok')},1600)})"""

e = html.escape


def page(title, body, back):
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)} · 바로 쓰는 AI 초등편 자료실</title><meta name="robots" content="noindex"><style>{CSS}</style></head>
<body><div class="wrap"><div class="top">{back}</div>{body}
<footer>『바쁜 교사를 위한 바로 쓰는 AI』 초등편 자료실. 프롬프트는 복사해서 우리 반에 맞게 고쳐 쓰세요. 자료 속 학생 이름과 기록은 모두 연습용으로 만든 가상 자료입니다.</footer></div><script>{JS}</script></body></html>"""


def section(sid, name):
    p = os.path.join(ROOT, "data", sid + ".json")
    d = json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}
    out = [f'<span class="id">{sid.upper()}</span> <span class="top">{SEASON.get(sid[:2],"")}</span><h1>{e(name)}</h1>']
    pr, sh, ln = d.get("prompts", []), d.get("sheets", []), d.get("links", [])
    if not (pr or sh or ln):
        out.append('<p class="empty">자료를 준비하고 있어요. 곧 이 자리에 프롬프트와 활동지를 올립니다.</p>')
    if pr:
        out.append("<h2>프롬프트</h2>")
        for i, x in enumerate(pr, 1):
            out.append(f'<div class="box"><h3>{e(x["title"])}<button data-c="p{i}">복사</button></h3><pre id="p{i}">{e(x["text"])}</pre></div>')
    if sh:
        out.append("<h2>활동지·자료</h2>")
        for x in sh:
            f = "files/" + x["file"] if "/" not in x["file"] else x["file"]
            if f.endswith(".html"):
                out.append(f'<div class="box"><h3>{e(x["title"])}<span><a href="{e(f)}" target="_blank" rel="noopener"><button>열기</button></a> <a href="{e(f)}" download><button>다운로드</button></a></span></h3></div>')
            else:
                out.append(f'<a class="box file" href="{e(f)}" download>⬇ {e(x["title"])}</a>')
    if ln:
        out.append("<h2>함께 보기</h2>")
        for x in ln:
            out.append(f'<a class="box file" href="{e(x["url"])}" target="_blank" rel="noopener">↗ {e(x["title"])}</a>')
    os.makedirs(os.path.join(ROOT, sid), exist_ok=True)
    open(os.path.join(ROOT, sid, "index.html"), "w", encoding="utf-8").write(
        page(name, "\n".join(out), '<a href="../">← 자료실 전체</a>'))
    return bool(pr or sh or ln)


ready = {sid: section(sid, n) for sid, n in SECTIONS}
items = "".join(f'<li><a href="{sid}/"><span class="id">{sid.upper()}</span>{e(n)}{"" if ready[sid] else " <span class=empty>· 준비 중</span>"}</a></li>' for sid, n in SECTIONS)
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page("자료실",
    f'<h1>책 QR 자료실</h1><p class="top">섹션마다 프롬프트 전문과 활동지를 모았어요. 책에 있는 QR을 찍으면 해당 섹션으로 바로 옵니다.</p><h2>4부 겨울</h2><ul class="list">{items}</ul>',
    '<a href="/">바로 쓰는 AI 초등편</a>'))
print({k: v for k, v in ready.items()})
