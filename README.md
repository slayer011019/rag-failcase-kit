# rag-failcase-kit

[![PyPI version](https://img.shields.io/pypi/v/rag-failcase-kit.svg)](https://pypi.org/project/rag-failcase-kit/)
[![Python versions](https://img.shields.io/pypi/pyversions/rag-failcase-kit.svg)](https://pypi.org/project/rag-failcase-kit/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

`rag-failcase-kit`은 RAG 파이프라인의 `retrieval`, `fallback`, `latency`, `answer status`를 JSONL trace로 기록하는 경량 Python 패키지입니다.

## 왜 만들었나요?

PixelDoctor 의료 RAG 프로젝트를 만들면서 답변 품질이 갑자기 나빠지는 상황을 자주 만났습니다. 답변이 비어 있거나, 관련 없는 내용을 말하거나, fallback 답변이 나왔을 때 실제 원인이 어디에 있는지 사후에 확인하기가 어려웠습니다.

문제는 단순히 "답변 생성이 실패했다"가 아니었습니다.

- 검색된 문서가 애초에 관련이 없었는지
- similarity score가 낮은 문서를 그대로 사용했는지
- fallback 로직이 의도대로 동작했는지
- answer generation 단계에서 에러가 났는지
- 특정 query에서만 latency가 비정상적으로 길었는지

이런 정보를 `print` 로그로 남기면 당장은 확인할 수 있지만, 나중에 실패 케이스를 다시 비교하거나 재현하기 어렵습니다.

`rag-failcase-kit`은 기능 구현을 돕는 RAG 프레임워크가 아니라, 운영 중 발생한 실패 원인을 추적하기 위한 작은 기록 도구입니다. RAG 실행 1회를 하나의 trace로 보고, 디버깅에 필요한 정보를 구조화된 JSONL로 남기는 데 집중합니다.

## 주요 기능

- `RagLogger`와 context manager 기반 trace API
- query별 retrieved documents 기록
- document `content_preview`, `metadata`, `source`, `score` 저장
- `top_k`, `min_score`, `retrieved_count` 기록
- fallback 사용 여부, strategy, reason 기록
- answer와 `answer_preview` 기록
- `latency_ms`, `status`, `error`, `created_at` 자동 기록
- JSONL 파일에 trace 1개를 한 줄로 저장
- `summary`, `failures`, `inspect` CLI 제공
- LangChain, LangGraph, FastAPI 등에 직접 의존하지 않는 framework-agnostic 설계

## 설치 방법

PyPI에서 설치합니다.

```bash
pip install rag-failcase-kit
```

개발 환경에서 직접 실행하려면:

```bash
git clone https://github.com/slayer011019/rag-failcase-kit.git
cd rag-failcase-kit
pip install -e ".[dev]"
pytest
```

현재 v0.1.0 기준 테스트는 `7 passed` 상태입니다.

## 30초 사용 예시

```python
from rag_failcase_kit import RagLogger


logger = RagLogger(project="pixeldoctor-rag", log_path="logs/rag_traces.jsonl")

query = "갑상선 결절 검사 결과는 어떻게 해석하나요?"

with logger.trace(query=query) as trace:
    documents = [
        {
            "content": "갑상선 결절은 초음파 소견과 크기, 세포검사 결과를 함께 고려합니다.",
            "metadata": {"chunk_id": "thyroid-001"},
            "source": "medical_guideline.md",
            "score": 0.87,
        }
    ]

    trace.log_retrieval(documents, top_k=3, min_score=0.7)

    if not documents:
        trace.log_fallback("no_documents", reason="Retriever returned no documents.")
        trace.log_answer("관련 문서를 찾지 못해 답변할 수 없습니다.")
        trace.finish(status="fallback")
    else:
        answer = "갑상선 결절은 초음파 소견, 크기, 세포검사 결과를 함께 보고 판단합니다."
        trace.log_answer(answer)
```

`with logger.trace(...)` 블록이 끝나면 trace가 자동으로 저장됩니다. 명시적으로 `trace.finish(status="...")`를 호출하면 해당 status로 한 번만 저장됩니다.

## CLI 사용법

`rag-failcase` 명령어는 JSONL 로그를 빠르게 조회하기 위한 도구입니다.

전체 요약을 봅니다.

```bash
rag-failcase summary logs/rag_traces.jsonl
```

출력 예:

```json
{
  "total_traces": 12,
  "successes": 9,
  "failures": 3,
  "fallback_used": 4,
  "avg_latency_ms": 128.42
}
```

실패한 trace만 확인합니다. 현재 구현에서는 `status`가 `"success"`가 아닌 record를 failure로 봅니다.

```bash
rag-failcase failures logs/rag_traces.jsonl
```

특정 trace를 자세히 확인합니다.

```bash
rag-failcase inspect logs/rag_traces.jsonl --trace-id <trace_id>
```

## 로그 스키마 예시

JSONL 파일에는 trace 1개가 한 줄의 JSON object로 저장됩니다.

```json
{
  "trace_id": "9fcd7b91-6b12-46fb-8ff1-5f6f1ef49b15",
  "project": "pixeldoctor-rag",
  "query": "갑상선 결절 검사 결과는 어떻게 해석하나요?",
  "retrieval": {
    "documents": [
      {
        "content_preview": "갑상선 결절은 초음파 소견과 크기, 세포검사 결과를 함께 고려합니다.",
        "metadata": {
          "chunk_id": "thyroid-001"
        },
        "source": "medical_guideline.md",
        "score": 0.87
      }
    ],
    "top_k": 3,
    "min_score": 0.7
  },
  "retrieved_count": 1,
  "fallback": {
    "used": false,
    "strategy": null,
    "reason": null
  },
  "answer": "갑상선 결절은 초음파 소견, 크기, 세포검사 결과를 함께 보고 판단합니다.",
  "answer_preview": "갑상선 결절은 초음파 소견, 크기, 세포검사 결과를 함께 보고 판단합니다.",
  "latency_ms": 3.241,
  "status": "success",
  "error": null,
  "created_at": "2026-07-09T00:00:00+00:00"
}
```

주요 필드:

- `trace_id`: trace별 UUID
- `project`: 프로젝트 이름
- `query`: 사용자 query
- `retrieval.documents`: 검색된 문서 목록
- `retrieved_count`: 저장된 검색 문서 수
- `fallback.used`: fallback 사용 여부
- `answer_preview`: answer의 짧은 preview
- `latency_ms`: trace 시작부터 저장까지 걸린 시간
- `status`: `success`, `error`, `fallback` 등 사용자가 남긴 상태값
- `error`: 에러 타입, 메시지, traceback 정보
- `created_at`: trace 생성 시각

## Integration 예시

`rag-failcase-kit`은 FastAPI, LangGraph, LangChain에 런타임 의존성을 두지 않습니다. 필요한 위치에 `RagLogger`를 감싸서 사용하면 됩니다.

FastAPI에서는 request handler 안에서 하나의 query 처리 구간을 trace로 감쌀 수 있습니다.

```python
from fastapi import FastAPI
from rag_failcase_kit import RagLogger


app = FastAPI()
logger = RagLogger(project="fastapi-rag", log_path="logs/fastapi_rag.jsonl")


@app.get("/ask")
def ask(query: str) -> dict:
    with logger.trace(query=query) as trace:
        documents = [{"content": "FastAPI is a Python web framework.", "score": 0.88}]
        trace.log_retrieval(documents, top_k=1)

        answer = "FastAPI is commonly used to build Python APIs."
        trace.log_answer(answer)

        return {"answer": answer, "trace_id": trace.trace_id}
```

LangGraph에서는 node 함수 내부에서 retrieval과 answer generation 구간을 trace로 남길 수 있습니다.

```python
from rag_failcase_kit import RagLogger


logger = RagLogger(project="langgraph-rag", log_path="logs/langgraph_rag.jsonl")


def rag_node(state):
    query = state["query"]

    with logger.trace(query=query) as trace:
        documents = [{"content": "Graph nodes can share state.", "score": 0.83}]
        trace.log_retrieval(documents, top_k=2)

        answer = "A graph node can log retrieval and answer events inside one trace."
        trace.log_answer(answer)

        return {**state, "documents": documents, "answer": answer, "trace_id": trace.trace_id}
```

전체 예제는 아래 파일에서 확인할 수 있습니다.

- [examples/basic_usage.py](examples/basic_usage.py)
- [examples/fastapi_example.py](examples/fastapi_example.py)
- [examples/langgraph_example.py](examples/langgraph_example.py)

## 설계 원칙

- **lightweight**: 런타임 외부 의존성을 추가하지 않고 표준 라이브러리 중심으로 구현합니다.
- **framework-agnostic**: 특정 RAG 프레임워크에 묶이지 않도록 dict와 document-like object를 모두 받습니다.
- **JSONL-first**: trace 1개를 JSONL 한 줄로 저장해 검색, 필터링, append가 쉽도록 합니다.
- **debuggability over complexity**: 자동 평가나 대시보드보다 실패 케이스를 나중에 확인할 수 있는 기록을 우선합니다.
- **bounded log size**: document 원문 전체 대신 `content_preview`를 저장해 로그가 과도하게 커지는 것을 피합니다.

## Roadmap

아래 항목은 아직 구현되지 않았고, 이후 버전에서 검토할 기능입니다.

- prompt logging과 redaction 옵션
- HTML/Markdown report 생성
- log rotation
- sampling
- framework adapter
- failure reason auto classification

## License

MIT License. 자세한 내용은 [LICENSE](LICENSE)를 확인하세요.
