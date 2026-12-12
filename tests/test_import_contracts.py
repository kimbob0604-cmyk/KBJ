"""import 규칙 — import-linter 계약이 실제로 위반을 잡는지, kbj 가 legacy 를 못 쓰는지.

P9 WRAP(ADR 0038): legacy/ 를 비워 계약 ②(kbj → legacy 금지)와 그 위반 사례 1개를 지웠다(대상 모듈이
없다). kbj 가 선언하지 않은 최상위 이름을 끌어오면 아래 1번 시험이 그대로 잡는다.

1. kbj/ 의 모든 import 는 kbj 자신·표준 라이브러리·선언한 런타임 의존성뿐이다. legacy 의 최상위 이름
   (`core`·`db`·`board`·`server` …)은 legacy 폴더가 sys.path 에 올라와야만 import 되는데, 이 시험은
   이름 목록을 따로 들지 않고 '허용된 것만'을 본다 — legacy 를 어떤 이름으로든 끌어오면 실패한다.
2. 열다섯 계약 각각에 위반을 하나씩 심은 사본에서 lint-imports 가 기대한 계약만 깨졌다고
   하는지 본다(계약이 빈말이 아님). ④~⑦ 은 P2 묶음 I 가 더했다(docs/p2_design.md §9.6):
   ④ KIS 발급 auth 밖 import 금지, ⑤ 텔레그램 HTTP 는 notifier 안에서만(간접 포함 — shim·outbox 의
   Attachment 두 줄만 예외), ⑥ 어댑터는 서비스를 모른다, ⑦ 저장소는 어댑터·서비스를 모른다.
   ⑧~⑩ 은 P3 묶음 S 가 더했다(docs/p3_design.md §2·§7.4·D-P3-3·D-P3-5): ⑧ 공개 내보내기는
   로그인 등급 코드를 모른다, ⑨ 엔진은 순수 계산(I/O 금지), ⑩ 로그인 API 는 로그인 원천
   어댑터·수집기를 모른다. ⑪~⑬ 은 P4 묶음 S 가 더했다(docs/p4_design.md §2): ⑪ 리포트는 로그인
   원천·컨센서스·밸류 엔진·API 를 모른다, ⑫ 공개 엔진(공시·재무)은 로그인 엔진(컨센서스·밸류)을
   모른다, ⑬ 공개 작업(dart_feed·dart_company·fin·engine.filings)은 로그인 원천·엔진·
   저장소를 모른다. ⑭·⑯ 은 P5 웨이브 3(WRAP)이 더했다(docs/p5_design.md D-P5-25): ⑭ 공개 매크로·
   통계 작업(collectors.macro·kofia)과 공개 원천(fred·treasury·nyfed)은 로그인 원천·저장소를 모른다,
   ⑯ 브리핑·리포트(reports.briefs·flows·etf)는 어댑터·수집기·API 를 모른다(발송 시각 외부 호출 0).
   ⑰ 은 P6 WRAP, ⑱·⑲ 는 P7 WRAP(docs/p7_design.md D-P7-20): ⑱ 공개 진단(engines.diagnosis.public·
   engine.diag_pub·public_export.diag_json)은 로그인 원천·저장소·GEX 를 모른다, ⑲ websockets 는
   kbj.services.ws_gateway 안에서만 직접 import 한다. GEX·진단 엔진은 ⑨ 에 든다(사례로 확인).
   ⑳ 은 P8 WRAP(docs/p8_design.md D-P8-22 ①): 개인 기록 쓰기 모듈(kbj.services.personal)은 원천
   어댑터·수집기·발송·API·작업 처리기를 모른다. 규칙·백테스트·저널 엔진은 ⑨ 에 든다(사례로 확인).
   ⑮(분류 사전)는 테마 사전 통합을 사용자가 따로 진행해(2026-10-13 Q1) 번호만 비워 둔다.
   위반 하나가 두 계약에 함께 걸리면(예: 엔진이 auth 를 import — ④·⑨) 둘 다 기대값에 적는다.
"""

from __future__ import annotations

import ast
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
# pyproject `dependencies` 의 import 이름. P2 S0: exchange_calendars(캘린더)·defusedxml(외부 XML).
# fastapi·uvicorn 은 P3(메인 결정 D4)
RUNTIME_IMPORTS = {
    "bs4",  # P4 공시 원문·주석 표 파싱(beautifulsoup4 — docs/p4_design.md D-P4-20)
    "certifi",  # ETF 운용사 수집 TLS 문맥(kbj.data.private.etf_issuers.base — 뿌리 CA 묶음 경로)
    "openpyxl",  # P4 dart-report 엑셀 빌더(kbj.reports.dart_excel)
    "defusedxml",
    "exchange_calendars",
    "fastapi",  # P3 로그인 API(docs/p3_design.md §1.1·D-P3-3)
    "matplotlib",  # P5 flows.report 차트(docs/p5_design.md D-P5-16 — legacy 그룹에서 런타임으로)
    "starlette",  # fastapi 가 끌어온다(정적 파일·미들웨어)
    "uvicorn",
    "vollib",  # P7 GEX 순수 계산(kbj.core.gex — Black-76·IV·그릭스, D-P7-19)
    "websockets",  # P7 KIS 웹소켓(kbj.services.ws_gateway 안에서만 — 계약은 WRAP, D-P7-20 나)
    "httpx",
    "psycopg",
    "pydantic",
    "pydantic_settings",
    "redis",
    "yaml",
}
LINT_IMPORTS = Path(sys.executable).with_name("lint-imports")


def _imports(path: Path) -> list[tuple[int, str]]:
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found += [(node.lineno, a.name) for a in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            found.append((node.lineno, node.module))
    return found


def test_kbj_imports_only_kbj_stdlib_and_declared_deps() -> None:
    allowed = {"kbj", "__future__"} | set(sys.stdlib_module_names) | RUNTIME_IMPORTS
    bad = [
        f"{p.relative_to(ROOT)}:{line}: {name}"
        for p in sorted((ROOT / "kbj").rglob("*.py"))
        for line, name in _imports(p)
        if name.split(".")[0] not in allowed
    ]
    assert bad == []


@pytest.mark.skipif(not LINT_IMPORTS.exists(), reason="lint-imports 가 이 환경에 없다(dev 그룹)")
@pytest.mark.parametrize(
    ("module", "violation", "contract"),
    [
        ("kbj/data/public/_leak.py", "import kbj.data.private\n", "①"),
        # ② kbj 는 legacy 를 import 하지 않는다 — P9 WRAP(ADR 0038)에 legacy/ 를 비워 계약을 지웠다.
        #    같은 일은 위 '선언한 의존성만' 시험이 한다(legacy 를 어떤 이름으로든 끌어오면 실패)
        ("kbj/core/_leak.py", "from kbj.services import notifier\n", "③"),
        ("kbj/core/_io.py", "import httpx\n", "③"),
        # ④ — 발급자 클래스는 kbj/services/auth/issuer.py 에만(메인 결정 D1).
        #     어느 서비스든 끌어오면 실패
        ("kbj/services/scheduler/_leak.py", "import kbj.services.auth.issuer\n", "④"),
        ("kbj/services/notifier/_leak.py", "from kbj.services.auth import service\n", "④"),
        ("kbj/engines/_leak.py", "import kbj.services.auth\n", "④⑨"),  # 엔진은 ⑨ 에도 걸린다
        ("kbj/services/collectors/_leak.py", "import kbj.services.auth\n", "④"),
        # ⑤ — 텔레그램 HTTP 클라이언트를 notifier 밖에서 직접 쓰면 실패
        ("kbj/services/scheduler/_tg.py", "import kbj.services.notifier.telegram_api\n", "⑤"),
        (
            "kbj/services/ops/_tg.py",
            "from kbj.services.notifier.telegram_api import TelegramApi\n",
            "⑤",
        ),
        #     발송 루프(notifier.service)를 거쳐 간접으로 끌어와도 실패 — shim(client)만 허용
        ("kbj/services/scheduler/_svc.py", "import kbj.services.notifier.service\n", "⑤"),
        (
            "kbj/services/collectors/_svc.py",
            "from kbj.services.notifier.service import NotifierService\n",
            "⑤",
        ),
        # ⑥ — 어댑터가 서비스·엔진·리포트를 알면 실패
        ("kbj/data/_leak.py", "import kbj.services.runtime\n", "⑥"),
        ("kbj/data/public/dart/_leak.py", "import kbj.engines\n", "⑥"),
        ("kbj/data/private/_leak.py", "import kbj.reports\n", "⑥"),
        # ⑦ — 저장소가 어댑터·서비스·엔진을 알면 실패
        ("kbj/store/_leak.py", "import kbj.data.spec\n", "⑦"),
        ("kbj/store/legacy_import/_leak.py", "import kbj.services.scheduler\n", "⑦"),
        ("kbj/store/_eng.py", "import kbj.engines\n", "⑦"),
        # ⑧ — 공개 내보내기가 로그인 등급 코드(원천 어댑터·엔진·API·수집기·SQL 저장소)를 알면 실패
        ("kbj/services/public_export/_leak.py", "import kbj.data.private.krx\n", "⑧"),
        ("kbj/services/public_export/_eng.py", "import kbj.engines.board\n", "⑧"),
        ("kbj/services/public_export/_repo.py", "from kbj.store.repos import Repos\n", "⑧"),
        ("kbj/services/public_export/_api.py", "import kbj.services.api\n", "⑧"),
        # ⑨ — 엔진이 저장소·어댑터·네트워크/DB 라이브러리를 알면 실패
        ("kbj/engines/flows/_leak.py", "import kbj.store.repos\n", "⑨"),
        ("kbj/engines/board/_io.py", "import httpx\n", "⑨"),
        ("kbj/engines/etf/_io.py", "import psycopg\n", "⑨"),
        ("kbj/engines/market/_svc.py", "import kbj.services.runtime\n", "⑨"),
        # ⑩ — 로그인 API 가 원천 어댑터·수집기를 끌어오면(간접 포함) 실패
        ("kbj/services/api/_leak.py", "import kbj.data.private.kis.rest\n", "⑩"),
        ("kbj/services/api/_col.py", "from kbj.services.collectors import krx_daily\n", "⑩"),
        # ④ — P4 새 패키지 관심종목 CLI 도 발급을 못 쓴다
        ("kbj/services/watchlist/_leak.py", "import kbj.services.auth\n", "④"),
        # ⑪ — 리포트가 로그인 원천·컨센서스·밸류 엔진·API 를 알면 실패
        ("kbj/reports/_leak.py", "import kbj.engines.valuation\n", "⑪"),
        ("kbj/reports/dart_excel/_leak.py", "import kbj.data.private.krx\n", "⑪"),
        ("kbj/reports/dart_excel/_api.py", "import kbj.services.api\n", "⑪"),
        # ⑫ — 공개 엔진이 컨센서스·밸류 엔진을 알면 실패(로그인 원천은 ⑨ 에도 걸린다)
        ("kbj/engines/filings/_leak.py", "import kbj.engines.consensus\n", "⑫"),
        ("kbj/engines/financials/_leak.py", "from kbj.engines.valuation import band\n", "⑫"),
        ("kbj/engines/financials/_src.py", "import kbj.data.private.krx\n", "⑨⑫"),
        # ⑬ — 공개 작업 모듈(사본을 덮어쓴다)이 로그인 원천·엔진·저장소를 끌어오면(간접 포함) 실패
        ("kbj/services/engine/filings.py", "from kbj.store.repos import Repos\n", "⑬"),
        ("kbj/services/collectors/fin.py", "import kbj.services.collectors._p3\n", "⑬"),
        ("kbj/services/collectors/dart_feed.py", "import kbj.engines.valuation\n", "⑬"),
        ("kbj/services/collectors/dart_company.py", "import kbj.store.repos.journal\n", "⑬"),
        # ⑭ — 공개 매크로·통계 작업·공개 원천이 로그인 원천·저장소를 끌어오면 실패
        ("kbj/services/collectors/kofia.py", "import kbj.store.repos.macro_prv\n", "⑭"),
        # ⑰ 에도 걸린다 — engine.trade_map 이 collectors.macro 를 쓴다
        ("kbj/services/collectors/macro.py", "import kbj.services.collectors._p3\n", "⑭⑰"),
        ("kbj/data/public/fred/_leak.py", "import kbj.data.private.yahoo\n", "①⑭"),
        # ⑯ — 브리핑·리포트가 어댑터·수집기·API 를 알면 실패(API 는 ⑪ 에도 걸린다)
        ("kbj/reports/flows/_leak.py", "import kbj.data.http\n", "⑯"),
        ("kbj/reports/briefs/_leak.py", "import kbj.data.public.fred\n", "⑯"),
        ("kbj/reports/_etf_leak.py", "import kbj.services.api\n", "⑪"),
        ("kbj/reports/briefs/_api.py", "import kbj.services.api\n", "⑪⑯"),
        # ⑰ — 수출입 작업·공개 내보내기가 로그인 저장소·관심종목 CLI 를 끌어오면 실패
        ("kbj/services/engine/trade_map.py", "import kbj.store.repos.journal\n", "⑰"),
        ("kbj/services/collectors/customs.py", "import kbj.services.engine.verify_trade\n", "⑰"),
        ("kbj/services/public_export/trade_stock_json.py", "import kbj.store.repos.market\n", "⑧⑰"),
        # ⑱ — 공개 진단이 로그인 저장소·GEX·로그인 진단을 끌어오면 실패(P7 WRAP, D-P7-20 가)
        ("kbj/services/engine/diag_pub.py", "import kbj.store.repos.diag_prv\n", "⑱"),
        ("kbj/engines/diagnosis/public.py", "import kbj.engines.gex.daily\n", "⑱"),
        ("kbj/services/public_export/diag_json.py", "import kbj.engines.diagnosis.verdict\n", "⑧⑱"),
        # ⑲ — 웹소켓 라이브러리는 ws-gateway 밖에서 직접 import 하지 않는다(D-P7-20 나)
        ("kbj/services/recorder/_leak.py", "import websockets\n", "⑲"),
        ("kbj/services/engine/_ws.py", "from websockets.asyncio.client import connect\n", "⑲"),
        # D-P7-20 다 — GEX·진단 엔진도 계약 ⑨(순수)에 든다(새 계약 없이 확인)
        ("kbj/engines/gex/_io.py", "import psycopg\n", "⑨"),
        ("kbj/engines/diagnosis/_svc.py", "import kbj.store.repos.diag\n", "⑨"),
        # ⑳ — 개인 기록 쓰기 모듈이 HTTP·API·작업 처리기를 끌어오면 실패(P8 WRAP, D-P8-22 ①)
        ("kbj/services/personal/_leak.py", "import httpx\n", "⑳"),
        ("kbj/services/personal/_api.py", "import kbj.services.api.writes\n", "⑳"),
        ("kbj/services/personal/_job.py", "import kbj.services.engine.rules\n", "⑳"),
        # D-P8-22 ① — 규칙·백테스트·저널 엔진도 계약 ⑨(순수)에 든다(새 계약 없이 확인)
        ("kbj/engines/rules/_io.py", "import kbj.store.repos.rules\n", "⑨"),
        ("kbj/engines/journal/_svc.py", "import kbj.services.personal\n", "⑨"),
        ("kbj/engines/backtest/_db.py", "import psycopg\n", "⑨"),
    ],
)
def test_contract_catches_violation(
    tmp_path: Path, module: str, violation: str, contract: str
) -> None:
    shutil.copytree(ROOT / "kbj", tmp_path / "kbj", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(ROOT / "pyproject.toml", tmp_path / "pyproject.toml")
    # 설치된 kbj 보다 사본이 먼저 잡히게. 넓은 폭으로 — 계약 이름이 줄바꿈되지 않게
    env = {**os.environ, "PYTHONPATH": str(tmp_path), "COLUMNS": "400"}

    def run() -> subprocess.CompletedProcess[str]:
        return subprocess.run(  # noqa: S603 — 고정 인자
            [str(LINT_IMPORTS), "--no-cache", "--config", "pyproject.toml"],
            cwd=tmp_path,
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )

    clean = run()
    assert clean.returncode == 0, clean.stdout + clean.stderr
    (tmp_path / module).write_text(violation, encoding="utf-8")
    broken = run()
    assert broken.returncode != 0
    n_contracts = clean.stdout.count(" KEPT")
    want = set(contract)
    assert f"Contracts: {n_contracts - len(want)} kept, {len(want)} broken." in broken.stdout, (
        broken.stdout
    )
    _, _, section = broken.stdout.partition("Broken contracts")
    assert all(c in section for c in want), broken.stdout


def test_fifteen_contracts_are_declared() -> None:
    """P3 묶음 S — 계약 ⑧~⑩, P4 묶음 S — ⑪~⑬, P5 WRAP — ⑭·⑯, P6 WRAP — ⑰, P7 WRAP — ⑱·⑲,
    P8 WRAP — ⑳ 이 실제로 들어 있다(이름 첫 글자 기호로). ⑮ 는 테마 사전 작업 몫으로 비어 있다.
    ② 는 P9 WRAP(ADR 0038)에 legacy/ 와 함께 지웠다 — 번호는 다시 매기지 않는다(kept 19 → 18)."""
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    names = [
        line.split("=", 1)[1].strip().strip('"')
        for line in text.splitlines()
        if line.startswith("name = ")
        and line.split("=", 1)[1].strip().strip('"')[:1] in "①②③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑮⑯⑰⑱⑲⑳"
    ]
    assert [n[0] for n in names] == list("①③④⑤⑥⑦⑧⑨⑩⑪⑫⑬⑭⑯⑰⑱⑲⑳")
