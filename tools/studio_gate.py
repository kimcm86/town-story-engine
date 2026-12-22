"""Studio gates with a fix loop (대표님 지시 2026-12-20).

Every episode (or character set) walks the gates in order. A gate can only pass when every gate before it passed.
When a gate FAILS (copyright problem, legal problem, failed test, review finding...):
  1. a meeting note is created in studio/meetings/ (what happened, cause, decision, who fixes, what is re-checked),
  2. the work goes back to the step that has to be fixed (--fix-at, decided in the meeting),
  3. that step and EVERY gate after it are reset, so the fix is reviewed again: pass 1, pass 2, copyright, legal,
     GM test... all run again, in order. That is the loop.
  4. the same gate failing 3 times is escalated: the GM reports to the CEO before trying again.
Bugs (대표님 지시 2026-12-20: "버그도 항상 점검 수정"):
  * the "bugcheck" gate runs tools/bug_check.py after every render / build; it must find 0 bugs to pass,
  * a bug found at ANY time, in any step, is reported with `bug`: it loops back like a failed gate (meeting note,
    fix, every later gate again) and is always written to studio/archive/lessons.md.

    python tools/studio_gate.py start <name> [--kind episode|character]
        (a new episode walks the professional order: ... voice, storyboard, staging, animatic, blocking, motion,
         render ...; --old-flow keeps the old one; records made before 2026-12-22 keep theirs)
    python tools/studio_gate.py status <name>
    python tools/studio_gate.py pass <name> <gate> [--note "..."]
    python tools/studio_gate.py skip <name> <gate> --note "why it does not apply"     (legal only)
    python tools/studio_gate.py fail <name> <gate> --reason "..." [--fix-at <gate>]
    python tools/studio_gate.py bug <name> --reason "..." [--fix-at <gate>]        (any time, any step)
    python tools/studio_gate.py list

State: studio/gates/<name>.json. Meeting notes: studio/meetings/<date>-<name>-<gate>-loop<N>.md.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GDIR = os.path.join(ROOT, "studio", "gates")
MDIR = os.path.join(ROOT, "studio", "meetings")

# vp = vice-president (CEO, 2026-12-22): decides everything but finished videos, so only episodes go on to "ceo"
GATES = {
    "episode": ["idea", "script", "pass1", "voice", "staging", "render", "bugcheck", "pass2", "copyright", "legal",
                "gm_test", "vp", "ceo"],
    "character": ["concept", "build", "bugcheck", "character_review", "copyright", "legal", "gm_test", "vp"],
    # backgrounds (sets) and props, 2026-12-21: brief -> build -> tool check -> asset review -> ...
    "asset": ["brief", "asset_build", "asset_check", "asset_review", "copyright", "legal", "gm_test", "vp"],
}
# Professional order (CEO approved 2026-12-22, studio/meetings/2026-12-22-pro-workflow.md): episodes STARTED from now
# on carry "flow": "pro" in their record and walk these gates. Records without it keep the order above.
# storyboard (make_video.py board) -> staging (check 0) -> animatic (make_video.py grey + voice; the vice-president
# looks) -> blocking (big poses) -> motion (grey video + numbers pass) -> only then render.
FLOWS = {
    "pro": ["idea", "script", "pass1", "voice", "storyboard", "staging", "animatic", "blocking", "motion", "render",
            "bugcheck", "pass2", "copyright", "legal", "gm_test", "vp", "ceo"],
}
KO = {"storyboard": "콘티 (장면마다 그림 한 장 + 이유)", "animatic": "움직이는 콘티 (목소리 + 회색 영상, 부대표 확인 1)",
      "blocking": "큰 자세 잡기 (무게·발 딛기·실루엣)", "motion": "움직임 다듬기 (회색 영상 + 숫자 합격, 렌더 전)",
      "idea": "아이디어 승인", "script": "대본 (40초 이상)", "pass1": "1차 검수 (내용)", "voice": "목소리 (40초 이상)",
      "staging": "장면 배치 (check 0건)", "render": "렌더", "pass2": "2차 검수 (화면)", "copyright": "저작권 검토",
      "legal": "법률 검증", "gm_test": "총괄 테스트", "vp": "부대표 검토", "ceo": "대표님 결재", "concept": "캐릭터 기획",
      "build": "캐릭터 제작", "character_review": "캐릭터 검토", "bugcheck": "버그 점검 (0건)", "bug": "버그 신고",
      "brief": "배경·소품 기획서", "asset_build": "배경·소품 제작", "asset_check": "검수 도구 (asset_check 0건)",
      "asset_review": "배경·소품 검수"}
# where a failure is usually fixed, if the meeting does not decide otherwise
DEFAULT_FIX = {"storyboard": "storyboard", "animatic": "storyboard", "blocking": "blocking", "motion": "blocking",
               "pass1": "script", "pass2": "staging", "copyright": "script", "legal": "script", "gm_test": "staging",
               "vp": "staging", "ceo": "script", "voice": "script", "staging": "staging", "render": "staging",
               "character_review": "build", "bugcheck": "staging",
               "asset_check": "asset_build", "asset_review": "asset_build"}
BUG_FIX = {"episode": "staging", "character": "build", "asset": "asset_build"}
# which team owns each gate (for hand-off notes)
OWNER = {"storyboard": "콘티 담당", "animatic": "콘티 담당", "blocking": "영상제작팀", "motion": "영상제작팀",
         "idea": "기획팀", "script": "대본팀", "pass1": "영상검토팀", "voice": "사운드팀", "staging": "영상제작팀",
         "render": "영상제작팀", "bugcheck": "영상제작팀", "pass2": "영상검토팀", "copyright": "저작권팀",
         "legal": "법률검증팀", "gm_test": "총괄팀장", "vp": "부대표", "ceo": "대표님", "concept": "캐릭터개발팀",
         "build": "캐릭터개발팀", "character_review": "캐릭터검토팀",
         "brief": "배경·소품팀(기획)", "asset_build": "배경·소품팀(제작)", "asset_check": "배경·소품팀(검수)",
         "asset_review": "배경·소품팀(검수)"}
COMMS = os.path.join(ROOT, "studio", "comms.md")


def comm(kind, name, frm, to, msg):
    """Every hand-off and question between teams goes in one shared log."""
    new = not os.path.exists(COMMS)
    with open(COMMS, "a", encoding="utf8") as f:
        if new:
            f.write("# 팀 간 소통 기록\n\n인계(관문 통과), 문의, 답변을 tools/studio_gate.py 가 자동으로 적어요.\n\n"
                    "| 날짜 | 종류 | 작품 | 보낸 팀 | 받는 팀 | 내용 |\n|---|---|---|---|---|---|\n")
        f.write("| %s | %s | %s | %s | %s | %s |\n" % (now(), kind, name, frm, to, msg.replace("|", "/").replace("\n", " ")))


GAPS = os.path.join(ROOT, "studio", "reviews", "gap-ledger.md")
SKIPPABLE = {"legal"}
# words a review note must hold: score, real-world features found (있음/없음), what was actually looked at
REVIEW_EVIDENCE = {"asset_review": ["점수:", "특징:", "본 것:"], "character_review": ["점수:", "특징:", "본 것:"],
                   "pass2": ["점수:", "본 것:"], "vp": ["점수:", "본 것:"]}
ESCALATE_AFTER = 3


def now():
    return dt.datetime.now(dt.timezone(dt.timedelta(hours=9))).strftime("%Y-%m-%d %H:%M")


def path(name):
    return os.path.join(GDIR, name + ".json")


def with_vp(st):
    """Records from before the vice-president: what the CEO already passed stays passed."""
    if "vp" not in st["gates"]:
        done = st["gates"].get("ceo", {}).get("status") == "pass"
        st["gates"]["vp"] = dict(status="pass" if done else "pending", attempts=0,
                                 note="부대표 자리 전에 대표님이 승인" if done else "")
    return st


def load(name):
    p = path(name)
    if not os.path.exists(p):
        sys.exit("'%s' 기록이 없어요. 먼저: python tools/studio_gate.py start %s" % (name, name))
    return with_vp(json.load(open(p, encoding="utf8")))


def save(st):
    os.makedirs(GDIR, exist_ok=True)
    json.dump(st, open(path(st["name"]), "w", encoding="utf8"), ensure_ascii=False, indent=2)


def order(st):
    return FLOWS.get(st.get("flow"), GATES[st["kind"]])


def next_gate(st):
    for g in order(st):
        if st["gates"][g]["status"] not in ("pass", "skip"):
            return g
    return None


def show(st):
    mark = {"pass": "통과", "skip": "해당 없음", "pending": "대기", "fail": "실패", "redo": "다시 해야 함"}
    print("%s (%s) · 되돌이 %d번" % (st["name"], st["kind"], len(st["loops"])))
    for g in order(st):
        s = st["gates"][g]
        extra = (" · 시도 %d번" % s["attempts"]) if s["attempts"] > 1 else ""
        note = (" · " + s["note"]) if s.get("note") else ""
        print("  %-18s %-8s%s%s" % (KO[g], mark[s["status"]], extra, note))
    g = next_gate(st)
    if g is None:
        print("다음: 모든 관문 통과. 끝!")
    else:
        print("다음 할 일: %s" % KO[g])
    if st.get("escalate"):
        print("주의: %s 이(가) %d번 실패했어요. 부대표에게 먼저 보고하세요." % (KO[st["escalate"]], ESCALATE_AFTER))


def check_order(st, gate):
    if gate not in order(st):
        sys.exit("모르는 관문: %s (가능: %s)" % (gate, ", ".join(order(st))))
    g = next_gate(st)
    if g != gate:
        sys.exit("순서가 아니에요. 지금은 '%s' 차례예요. 건너뛸 수 없어요." % (KO[g] if g else "끝"))


def score_gaps(note, passing=True):
    """CEO, 2026-12-22: 90 is not the goal, solving the missing points is. Every lost point needs a cause and a fix.
    Note form: "점수: 92 / 부족: 발그림자 -5 (흐림 → 진하게), 손 -3 (떠 있음 → 손목 돌리기) / 본 것: ..." """
    m = re.search(r"점수:\s*(\d+)", note)
    if not m:
        sys.exit("점수를 숫자로 적어 주세요. 예: 점수: 92")
    score = int(m.group(1))
    if passing and not 90 <= score <= 100:
        sys.exit("%d점은 통과할 수 없어요 (90~100). fail 로 기록하고 부족한 점수의 원인부터 고치세요." % score)
    gaps = [(what.strip(" ,/"), int(n), why.strip(), fix.strip()) for what, n, why, fix in
            re.findall(r"([^,/:()]+?)\s*-(\d+)\s*\(([^()]*?)→([^()]*?)\)", note)]
    lost = sum(g[1] for g in gaps)
    if lost != 100 - score or any(not g[2] or not g[3] for g in gaps):
        sys.exit("%d점이면 부족한 %d점을 모두 설명해야 해요 (지금 %d점 설명됨).\n"
                 "적는 법: 부족: 무엇 -점수 (원인 → 해결), ..." % (score, 100 - score, lost))
    return gaps


def log_gaps(name, gate, gaps):
    if not gaps:
        return
    new = not os.path.exists(GAPS)
    with open(GAPS, "a", encoding="utf8") as f:
        if new:
            f.write("# 100점까지 남은 점수\n\n합격한 뒤에도 남은 점수를 하나씩 없앤다. 다음 작업을 시작할 때 큰 점수부터 고르고, "
                    "고치면 상태를 '해결'로 바꾼다. 두 작품에서 되풀이된 문제는 먼저 고친다.\n\n"
                    "| 날짜 | 작품 | 관문 | 부족한 것 | 점수 | 원인 | 해결 방법 | 상태 |\n|---|---|---|---|---|---|---|---|\n")
        for what, n, why, fix in sorted(gaps, key=lambda g: -g[1]):
            f.write("| %s | %s | %s | %s | -%d | %s | %s | 남음 |\n" % (now(), name, KO[gate], what, n, why, fix))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["start", "status", "pass", "skip", "fail", "bug", "list", "ask", "answer"])
    ap.add_argument("name", nargs="?")
    ap.add_argument("gate", nargs="?")
    ap.add_argument("--kind", default="episode", choices=list(GATES))
    ap.add_argument("--note", default="")
    ap.add_argument("--reason", default="")
    ap.add_argument("--fix-at", default=None)
    ap.add_argument("--old-flow", action="store_true", help="start: an episode in the old order (no storyboard gates)")
    ap.add_argument("--from", dest="frm", default="")
    ap.add_argument("--to", default="")
    ap.add_argument("--msg", default="")
    a = ap.parse_args()

    if a.cmd == "list":
        for f in sorted(os.listdir(GDIR)) if os.path.isdir(GDIR) else []:
            if f.endswith(".json"):
                st = with_vp(json.load(open(os.path.join(GDIR, f), encoding="utf8")))
                g = next_gate(st)
                print("%-24s 다음: %-16s 되돌이 %d번" % (st["name"], KO[g] if g else "끝", len(st["loops"])))
        return
    if not a.name:
        sys.exit("이름이 필요해요.")

    if a.cmd == "start":
        if os.path.exists(path(a.name)):
            sys.exit("이미 있어요: python tools/studio_gate.py status %s" % a.name)
        st = dict(name=a.name, kind=a.kind, started=now(), loops=[], escalate=None)
        if a.kind == "episode" and not a.old_flow:       # new episodes: the professional order
            st["flow"] = "pro"
        st["gates"] = {g: dict(status="pending", attempts=0, note="") for g in order(st)}
        save(st)
        show(st)
        return

    if a.cmd in ("ask", "answer"):         # a question to another team, or its answer
        if not (a.frm and a.to and a.msg):
            sys.exit("--from 팀 --to 팀 --msg \"내용\" 이 필요해요.")
        comm("문의" if a.cmd == "ask" else "답변", a.name, a.frm, a.to, a.msg)
        print("소통 기록에 적었어요: studio/comms.md")
        return

    st = load(a.name)
    if a.cmd == "status":
        show(st)
        return

    if a.cmd == "bug":                    # any time, any step: no order check
        gate = "bug"
        s = dict(status="fail", attempts=0, note="")
        if st["kind"] == "character" and a.fix_at is None:
            a.fix_at = BUG_FIX["character"]
        a.fix_at = a.fix_at or BUG_FIX[st["kind"]]
    else:
        gate = a.gate
        if not gate:
            sys.exit("관문 이름이 필요해요.")
        check_order(st, gate)
        s = st["gates"][gate]
    s["attempts"] += 1

    if a.cmd in ("pass", "skip"):
        if a.cmd == "skip" and gate not in SKIPPABLE:
            sys.exit("'%s'은(는) 건너뛸 수 없어요." % KO[gate])
        # CEO, 2026-12-22 ("검토 철저히 해서 앞으로 실수 안 하도록 해"): no review passes without its evidence
        need = REVIEW_EVIDENCE.get(gate, []) if a.cmd == "pass" else []
        need = [w for w in need if w not in a.note]
        if need:
            sys.exit("검토 근거가 없어서 통과할 수 없어요. --note 에 꼭 적을 것: %s\n"
                     "예: \"점수: 92 / 부족: 광택 -5 (너무 밋밋함 → 빛 반사 추가), 선 -3 (굵음 → 절반으로) / 특징: 오각형 있음, 육각형 있음, 꿰맨 선 있음 / 본 것: 가까이, 휴대폰 크기, 이어진 24장\""
                     % ", ".join(need))
        gaps = score_gaps(a.note) if a.cmd == "pass" and gate in REVIEW_EVIDENCE else []
        if a.cmd == "skip" and not a.note:
            sys.exit("해당 없는 이유를 --note 로 적어 주세요.")
        if st.get("escalate") == gate or (gate == "bugcheck" and st.get("escalate") == "bug"):
            st["escalate"] = None
        s.update(status=a.cmd, note=a.note, at=now())
        save(st)
        log_gaps(a.name, gate, gaps)
        nxt = next_gate(st)
        comm("인계", a.name, OWNER.get(gate, gate), OWNER.get(nxt, "끝") if nxt else "끝",
             "%s %s → 다음: %s. %s" % (KO[gate], "통과" if a.cmd == "pass" else "해당 없음", KO[nxt] if nxt else "끝",
                                      a.note or "(인계 메모 없음: --note 로 넘겨줄 점을 적어 주세요)"))
        show(st)
        if nxt:
            print("인계: %s → %s (studio/comms.md)" % (OWNER.get(gate, gate), OWNER.get(nxt, nxt)))
        return

    # fail -> meeting note, loop back, reset everything after the fix point
    if not a.reason:
        sys.exit("실패 이유를 --reason 으로 적어 주세요.")
    if gate in REVIEW_EVIDENCE:            # 88 is not "2 short of 90": all 12 missing points need a cause and a fix
        log_gaps(a.name, gate, score_gaps(a.reason, passing=False))
    fix_at = a.fix_at or (BUG_FIX[st["kind"]] if gate in ("vp", "gm_test") else DEFAULT_FIX.get(gate, gate))
    if fix_at not in order(st) or (gate != "bug" and order(st).index(fix_at) > order(st).index(gate)):
        sys.exit("--fix-at 은 '%s'와 같거나 앞의 관문이어야 해요." % KO[gate])
    if gate == "bug":                     # every bug goes to the lessons file, always
        lp = os.path.join(ROOT, "studio", "archive", "lessons.md")
        txt = open(lp, encoding="utf8").read() if os.path.exists(lp) else ""
        if "## 버그 기록" not in txt:
            txt += ("\n## 버그 기록 (tools/studio_gate.py bug 가 자동으로 적음, 원인·재발 방지는 회의 뒤 채우기)\n\n"
                    "| 날짜 | 작품 | 버그 | 되돌아간 곳 | 원인 | 재발 방지 |\n|---|---|---|---|---|---|\n")
        txt = txt.rstrip("\n") + "\n| %s | %s | %s | %s | (회의 뒤) | (회의 뒤) |\n" % (
            now(), a.name, a.reason.replace("|", "/"), KO[fix_at])
        open(lp, "w", encoding="utf8").write(txt)
    n = len(st["loops"]) + 1
    fails_here = sum(1 for lp in st["loops"] if lp["gate"] == gate) + 1
    for g in order(st)[order(st).index(fix_at):]:
        st["gates"][g]["status"] = "redo"
        st["gates"][g]["note"] = ""
    if gate != "bug":
        s.update(status="fail", note=a.reason)
    os.makedirs(MDIR, exist_ok=True)
    mname = "%s-%s-%s-loop%d.md" % (now()[:10], a.name, gate, n)
    st["loops"].append(dict(n=n, gate=gate, reason=a.reason, fix_at=fix_at, at=now(), meeting="studio/meetings/" + mname))
    comm("되돌림", a.name, OWNER.get(gate, "버그 신고"), OWNER.get(fix_at, fix_at), "%s: %s → %s부터 다시 (회의록 %s)" % (KO[gate], a.reason, KO[fix_at], mname))
    if fails_here >= ESCALATE_AFTER:
        st["escalate"] = gate
    redo = [KO[g] for g in order(st)[order(st).index(fix_at):]]
    with open(os.path.join(MDIR, mname), "w", encoding="utf8") as f:
        f.write("""# 수정 회의: %s · %s 실패 (되돌이 %d번째)

- 날짜: %s
- 진행: 총괄팀장 · 참석: 관련 팀장 전원 (%s 담당, %s 담당, 검토부서)

## 1. 무슨 일
%s

## 2. 원인 (왜 앞 단계에서 못 잡았나)
- (회의에서 적기)

## 3. 결정
- 고칠 곳: **%s** 단계부터 다시
- 고칠 내용: (회의에서 적기)
- 담당: (팀장 이름)

## 4. 다시 하는 검수 (순서대로, 하나도 건너뛰지 않음)
%s

## 5. 재발 방지
- studio/archive/lessons.md 에 한 줄 추가 (같은 실수가 두 번째면 체크리스트에도 추가)
%s""" % (a.name, KO[gate], n, now(), KO[gate], KO[fix_at], a.reason, KO[fix_at],
         "\n".join("%d. %s" % (i + 1, r) for i, r in enumerate(redo)),
         ("\n**%s이(가) %d번째 실패: 다시 하기 전에 부대표에게 보고**\n" % (KO[gate], fails_here))
         if fails_here >= ESCALATE_AFTER else ""))
    save(st)
    print("실패 기록: %s → 회의록 studio/meetings/%s" % (KO[gate], mname))
    print("되돌아가는 곳: %s. 다시 하는 순서: %s" % (KO[fix_at], " → ".join(redo)))
    show(st)


if __name__ == "__main__":
    main()
