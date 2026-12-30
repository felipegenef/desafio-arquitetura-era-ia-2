import json
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Header, HTTPException

from . import cache, config, db, hr, knowledge, llm, retrieval, telemetry
from .safety import safe_context, unsafe_request
from .prompt import build_messages
from .schemas import AskRequest, AskResponse, DocumentRequest

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")


@asynccontextmanager
async def lifespan(_: FastAPI):
    telemetry.setup()
    db.init()
    knowledge.seed()
    yield


app = FastAPI(title="Vereda RH - assistente", lifespan=lifespan)


def require_tenant(tenant_id: str | None) -> str:
    if not tenant_id:
        raise HTTPException(status_code=401, detail="tenant não identificado")
    return tenant_id


def require_hr(role: str | None) -> None:
    if role != "hr":
        raise HTTPException(status_code=403, detail="apenas o RH da empresa pode gerenciar documentos")


def parse_model_output(text: str) -> tuple[str, list[str]]:
    try:
        data = json.loads(text)
        return str(data["answer"]), [str(s) for s in data.get("sources", [])]
    except (ValueError, KeyError, TypeError):
        return text, []


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/ask", response_model=AskResponse)
def ask(body: AskRequest,
        x_tenant_id: str | None = Header(default=None),
        x_employee_id: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    question = body.question

    with telemetry.tracer.start_as_current_span("ask") as span:
        span.set_attribute("app.tenant_id", tenant_id)
        personal = hr.is_personal(question)
        with telemetry.tracer.start_as_current_span("cache") as lookup:
            lookup.set_attribute("app.bypass", personal)
            cached = None if personal else cache.get_exact(tenant_id, question)
            if cached is not None:
                span.set_attribute("app.origin", "exact_cache")
                return {**cached, "origin": "exact_cache"}

            embedding = llm.embed([question])[0]
            semantic = None if personal else cache.get_semantic(tenant_id, embedding)
            if semantic is not None:
                response, similarity = semantic
                span.set_attribute("app.origin", "semantic_cache")
                span.set_attribute("app.semantic_similarity", similarity)
                return {**response, "origin": "semantic_cache"}

        employee = hr.get_employee(tenant_id, x_employee_id) if personal and x_employee_id else None
        with telemetry.tracer.start_as_current_span("retrieval"):
            chunks = safe_context(retrieval.search(tenant_id, embedding))
        messages = build_messages(tenant_id, question, chunks, employee)
        with telemetry.tracer.start_as_current_span("model") as model:
            if config.APP_ENV == "development":
                model.set_attribute("app.system", messages[0]["content"])
                model.set_attribute("app.user", messages[1]["content"])
            text, usage = llm.chat(messages)
            model.set_attribute("gen_ai.request.model", config.CHAT_MODEL)
            model.set_attribute("gen_ai.usage.input_tokens", usage["prompt_tokens"])
            model.set_attribute("gen_ai.usage.output_tokens", usage["completion_tokens"])
            model.set_attribute("gen_ai.usage.cache_read.input_tokens",
                                usage.get("prompt_tokens_details", {}).get("cached_tokens", 0))
        answer, cited = parse_model_output(text)
        if unsafe_request(answer):
            answer, cited = "Consulte o RH pelo portal oficial.", []

        titles = {c["doc_id"]: c["title"] for c in chunks}
        sources = [{"document_id": doc_id, "title": titles[doc_id]} for doc_id in dict.fromkeys(cited)
                   if doc_id in titles]
        response = {"answer": answer, "sources": sources}

        if not personal:
            cache.put_exact(tenant_id, question, response)
            cache.put_semantic(tenant_id, question, embedding, response)

        span.set_attribute("app.origin", "model")
        span.set_attribute("app.total_tokens", usage.get("total_tokens", 0))
        return {**response, "origin": "model"}


@app.get("/admin/documents")
def list_documents(x_tenant_id: str | None = Header(default=None), x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    return knowledge.list_documents(tenant_id)


@app.post("/admin/documents")
def publish_document(body: DocumentRequest,
                     x_tenant_id: str | None = Header(default=None),
                     x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    with db.connect() as conn, conn.transaction():
        knowledge.upsert_document(conn, tenant_id, body.doc_id, body.title, body.content)
        return {"doc_id": body.doc_id, "reindex": knowledge.reindex(conn, tenant_id)}


@app.delete("/admin/documents/{doc_id}")
def revoke_document(doc_id: str,
                    x_tenant_id: str | None = Header(default=None),
                    x_role: str | None = Header(default=None)):
    tenant_id = require_tenant(x_tenant_id)
    require_hr(x_role)
    with db.connect() as conn, conn.transaction():
        if not knowledge.delete_document(conn, tenant_id, doc_id):
            raise HTTPException(status_code=404, detail="documento não encontrado")
        return {"doc_id": doc_id, "reindex": knowledge.reindex(conn, tenant_id)}
