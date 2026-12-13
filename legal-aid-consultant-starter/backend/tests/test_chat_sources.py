import asyncio
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from types import SimpleNamespace
from unittest.mock import AsyncMock
from uuid import uuid4

from app.db.repositories import ConversationRepository, MessageRepository
from app.services.chat import (
    ChatContext,
    ChatService,
    build_retrieval_query,
    build_sources_payload,
    clean_citation_markers,
    has_relevant_passage,
)
from app.services.chroma_retriever import CATEGORY_MAPPING, ChromaHybridRetriever
from app.services.llm.base import LLMMessage
from app.services.retrieval import RetrievedPassage


def test_clean_citation_markers_removes_only_unknown_source_numbers():
    assert clean_citation_markers(
        "Supported [1], unsupported [3], also [2].",
        {1, 2},
    ) == "Supported [1], unsupported, also [2]."


def test_sources_payload_has_title_page_and_limited_excerpt():
    sources = build_sources_payload(
        [
            RetrievedPassage(
                content="Legal text " * 50,
                title="Example Act",
                page=12,
            )
        ]
    )

    assert sources == [
        {
            "id": 1,
            "title": "Example Act",
            "page": 12,
            "excerpt": " ".join(("Legal text " * 50).split())[:300],
        }
    ]


def test_relevance_check_rejects_low_score_without_matching_terms():
    assert not has_relevant_passage(
        "Where can I ask about rent?",
        RetrievedPassage(
            content="Marriage registration forms",
            relevance=0.01,
        ),
    )
    assert has_relevant_passage(
        "Where can I ask about rent?",
        RetrievedPassage(
            content="Rent disputes may be taken to the rent tribunal.",
            relevance=0.01,
        ),
    )


def test_retrieval_query_expands_unpaid_salary_terms_and_includes_context():
    context = ChatContext(
        user_id=uuid4(),
        conversation_id=uuid4(),
        category_slug="employer-labour",
        category_label="Employer and Labour",
        category_confidence=0.9,
        category_source="ai",
        language="en",
        question="My employer is not giving me salary",
        user_message=SimpleNamespace(),
        history=[
            LLMMessage(role="user", content="I work at a factory."),
            LLMMessage(role="assistant", content="Understood."),
        ],
    )

    query = build_retrieval_query(context)

    assert "My employer is not giving me salary" in query
    assert "Employer and Labour" in query
    assert "I work at a factory." in query
    assert "unpaid wages salary not paid employer" in query


def test_chroma_retriever_searches_all_domains_and_forwards_metadata(monkeypatch):
    calls = []

    def fake_hybrid_search(*, question, domain, top_k):
        calls.append(domain)
        return [
            {
                "score": 0.02,
                "text": f"Passage from {domain}.",
                "metadata": {"title": f"Title {domain}", "source_page": 4},
            }
        ]

    monkeypatch.setattr(
        "app.services.chroma_retriever.hybrid_search",
        fake_hybrid_search,
    )
    retriever = ChromaHybridRetriever()

    async def retrieve_all():
        return await retriever.retrieve("question", None, "en")

    passages = asyncio.run(retrieve_all())

    assert calls == list(CATEGORY_MAPPING.values())
    assert [passage.title for passage in passages] == [
        f"Title {domain}" for domain in CATEGORY_MAPPING.values()
    ]
    assert all(passage.page == 4 for passage in passages)


def test_empty_sources_returns_no_support_answer(monkeypatch):
    class IrrelevantRetriever:
        async def retrieve(self, query, category_slug, language):
            return [
                RetrievedPassage(
                    content="Marriage registration forms",
                    title="Unrelated document",
                    page=2,
                    relevance=0.01,
                )
            ]

    class UnusedProvider:
        async def stream(self, messages, system_instruction):
            if False:
                yield ""
            raise AssertionError("Generation must not run without supporting sources.")

    answer = (
        "I could not find matching legal text, so please contact a lawyer or "
        "legal-aid office.\n\nThis is general information, not legal advice."
    )
    assistant_message = SimpleNamespace(
        id=uuid4(),
        role="assistant",
        content=answer,
        created_at=datetime.now(UTC),
    )
    monkeypatch.setattr(
        MessageRepository,
        "create",
        AsyncMock(return_value=assistant_message),
    )
    monkeypatch.setattr(
        ConversationRepository,
        "get_owned",
        AsyncMock(return_value=None),
    )

    @asynccontextmanager
    async def fake_transaction_session(*args, **kwargs):
        yield object()

    monkeypatch.setattr(
        "app.services.chat.transaction_session",
        fake_transaction_session,
    )
    context = ChatContext(
        user_id=uuid4(),
        conversation_id=uuid4(),
        category_slug=None,
        category_label=None,
        category_confidence=0,
        category_source="ai",
        language="en",
        question="What are my rights?",
        user_message=SimpleNamespace(
            id=uuid4(),
            role="user",
            content="What are my rights?",
            created_at=datetime.now(UTC),
        ),
        history=[],
    )
    service = ChatService(
        session_factory=object(),
        provider=UnusedProvider(),
        retriever=IrrelevantRetriever(),
    )

    async def collect_events():
        return [event async for event in service.stream(context)]

    events = asyncio.run(collect_events())

    assert events[0]["event"] == "meta"
    assert events[0]["data"]["sources"] == []
    assert events[1]["event"] == "token"
    assert "could not find matching legal text" in events[1]["data"]["text"]
    assert events[-1]["event"] == "done"


def test_sources_are_sent_in_meta_and_invalid_answer_markers_are_removed(monkeypatch):
    passage = RetrievedPassage(
        content="A tenant may ask the rent tribunal to resolve a rent dispute.",
        title="Punjab Rented Premises Act",
        page=8,
        relevance=0.02,
    )

    class Retriever:
        async def retrieve(self, query, category_slug, language):
            return [passage]

    class Provider:
        async def stream(self, messages, system_instruction):
            yield "A tenant may ask the rent tribunal [1] [9]."

    async def create_message(session, conversation_id, role, content, sources=None):
        return SimpleNamespace(
            id=uuid4(),
            role=role,
            content=content,
            sources=sources or [],
            created_at=datetime.now(UTC),
        )

    monkeypatch.setattr(MessageRepository, "create", create_message)
    monkeypatch.setattr(
        ConversationRepository,
        "get_owned",
        AsyncMock(return_value=None),
    )

    @asynccontextmanager
    async def fake_transaction_session(*args, **kwargs):
        yield object()

    monkeypatch.setattr(
        "app.services.chat.transaction_session",
        fake_transaction_session,
    )
    context = ChatContext(
        user_id=uuid4(),
        conversation_id=uuid4(),
        category_slug="tenant-property",
        category_label="Tenant and Property",
        category_confidence=0.9,
        category_source="ai",
        language="en",
        question="What can a tenant do?",
        user_message=SimpleNamespace(
            id=uuid4(),
            role="user",
            content="What can a tenant do?",
            created_at=datetime.now(UTC),
        ),
        history=[],
    )
    service = ChatService(
        session_factory=object(),
        provider=Provider(),
        retriever=Retriever(),
    )

    async def collect_events():
        return [event async for event in service.stream(context)]

    events = asyncio.run(collect_events())
    meta = events[0]["data"]
    done = events[-1]["data"]

    assert meta["sources"] == [
        {
            "id": 1,
            "title": "Punjab Rented Premises Act",
            "page": 8,
            "excerpt": passage.content,
        }
    ]
    assert "[1]" in done["message"]["content"]
    assert "[9]" not in done["message"]["content"]
    assert done["message"]["sources"] == meta["sources"]


def _install_fake_message_storage(monkeypatch):
    created = []

    async def create_message(
        session,
        conversation_id,
        role,
        content,
        sources=None,
        message_type="answer",
    ):
        message = SimpleNamespace(
            id=uuid4(),
            role=role,
            content=content,
            message_type=message_type,
            sources=sources or [],
            created_at=datetime.now(UTC),
        )
        created.append(message)
        return message

    monkeypatch.setattr(MessageRepository, "create", create_message)
    monkeypatch.setattr(
        ConversationRepository,
        "get_owned",
        AsyncMock(return_value=None),
    )

    @asynccontextmanager
    async def fake_transaction_session(*args, **kwargs):
        yield object()

    monkeypatch.setattr(
        "app.services.chat.transaction_session",
        fake_transaction_session,
    )
    return created


def _clarification_context(count):
    return ChatContext(
        user_id=uuid4(),
        conversation_id=uuid4(),
        category_slug=None,
        category_label=None,
        category_confidence=0,
        category_source="ai",
        language="en",
        question="I need help",
        user_message=SimpleNamespace(
            id=uuid4(),
            role="user",
            content="I need help",
            created_at=datetime.now(UTC),
        ),
        history=[],
        needs_clarification=True,
        clarifying_question="What happened?",
        clarification_count=count,
    )


def test_clarification_skips_retrieval_and_generation_and_has_no_sources(monkeypatch):
    created = _install_fake_message_storage(monkeypatch)

    class UnusedRetriever:
        async def retrieve(self, query, category_slug, language):
            raise AssertionError("Retrieval must not run for clarification.")

    class UnusedProvider:
        async def stream(self, messages, system_instruction):
            raise AssertionError("Generation must not run for clarification.")
            yield ""

    service = ChatService(
        session_factory=object(),
        provider=UnusedProvider(),
        retriever=UnusedRetriever(),
    )

    async def collect_events():
        return [event async for event in service.stream(_clarification_context(2))]

    events = asyncio.run(collect_events())

    assert [event["event"] for event in events] == ["meta", "token", "done"]
    assert events[0]["data"]["type"] == "clarification"
    assert events[0]["data"]["sources"] == []
    assert events[1]["data"]["text"] == "What happened?"
    assert events[-1]["data"]["message"]["message_type"] == "clarification"
    assert created[0].message_type == "clarification"
    assert created[0].sources == []


def test_three_previous_clarifications_do_not_block_answer_generation(monkeypatch):
    created = _install_fake_message_storage(monkeypatch)
    passage = RetrievedPassage(
        content="A worker may apply to the labour court.",
        title="Labour Act",
        page=4,
        relevance=0.02,
    )

    class Retriever:
        async def retrieve(self, query, category_slug, language):
            return [passage]

    class Provider:
        called = False

        async def stream(self, messages, system_instruction):
            self.called = True
            assert "Do not ask another question" in system_instruction
            yield (
                "A worker may apply to the labour court [1].\n\n"
                "This is general information, not legal advice."
            )

    provider = Provider()
    service = ChatService(
        session_factory=object(),
        provider=provider,
        retriever=Retriever(),
    )

    async def collect_events():
        return [event async for event in service.stream(_clarification_context(3))]

    events = asyncio.run(collect_events())

    assert provider.called
    assert events[0]["data"]["type"] == "answer"
    assert events[-1]["data"]["message"]["message_type"] == "answer"
    assert created[0].message_type == "answer"
