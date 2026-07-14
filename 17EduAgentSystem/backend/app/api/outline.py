"""Course-outline generation, archive, version and export APIs."""

import io
from typing import Any, Literal

from fastapi import APIRouter, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from ..core.config import get_settings
from ..core.exceptions import ModelUnavailableError, ResourceNotFoundError
from ..core.logging import get_logger
from ..schemas.common import success_response
from ..services.outline_export import export_outline
from ..services.outline_repository import get_outline_repository
from ..services.outline_service import generate_outline as generate_outline_with_graph

router = APIRouter(prefix="/outlines", tags=["课程大纲"])
legacy_router = APIRouter(tags=["课程大纲"])
logger = get_logger(__name__)


class OutlineRequest(BaseModel):
    course_name: str = Field(min_length=2, max_length=100)
    course_description: str = Field(min_length=2, max_length=1000)
    difficulty_level: str = Field(min_length=1, max_length=30)
    target_audience: str = Field(min_length=2, max_length=100)
    total_hours: int = Field(default=32, ge=4, le=1000)
    chapter_count: int = Field(default=5, ge=1, le=20)
    knowledge_density: Literal["compact", "standard", "detailed"] = "standard"
    teaching_scenario: Literal[
        "general", "vocational", "postgraduate", "exam", "corporate"
    ] = "general"


class SaveVersionRequest(BaseModel):
    content: dict[str, Any]
    change_note: str = Field(default="手动保存版本", min_length=1, max_length=200)


class ReuseRequest(BaseModel):
    version: int | None = Field(default=None, ge=1)


def _get_outline(outline_id: str, version: int | None = None) -> dict:
    try:
        return get_outline_repository().get(outline_id, version)
    except KeyError as exc:
        raise ResourceNotFoundError("课程大纲或指定版本不存在") from exc


@router.post("")
@legacy_router.post("/generate-outline")
async def generate_outline(req: OutlineRequest):
    """Run the LangGraph multi-agent workflow and archive version 1."""
    settings = get_settings()
    payload = req.model_dump()
    try:
        result = await run_in_threadpool(generate_outline_with_graph, payload)
    except Exception as exc:
        logger.bind(model=settings.llm_model, error=type(exc).__name__).exception(
            "outline_graph_failed"
        )
        if not settings.llm_allow_simulation:
            raise ModelUnavailableError(
                f"模型服务调用失败（当前模型：{settings.llm_model}）"
            ) from exc
        result = await run_in_threadpool(
            generate_outline_with_graph, payload, force_fake=True
        )
        result["provider"] = "fallback"
        result["fallback_reason"] = "真实模型暂时不可用，已使用本地确定性流程"

    archived = await run_in_threadpool(get_outline_repository().create, result, "首次生成")
    return success_response(archived)


@router.get("")
async def list_outlines(limit: int = Query(default=50, ge=1, le=200)):
    return success_response(await run_in_threadpool(get_outline_repository().list, limit))


@router.get("/{outline_id}")
async def get_outline(outline_id: str, version: int | None = Query(default=None, ge=1)):
    return success_response(await run_in_threadpool(_get_outline, outline_id, version))


@router.get("/{outline_id}/versions")
async def list_versions(outline_id: str):
    try:
        versions = await run_in_threadpool(
            get_outline_repository().list_versions, outline_id
        )
    except KeyError as exc:
        raise ResourceNotFoundError("课程大纲不存在") from exc
    return success_response(versions)


@router.post("/{outline_id}/versions")
async def save_version(outline_id: str, req: SaveVersionRequest):
    _get_outline(outline_id)
    try:
        saved = await run_in_threadpool(
            get_outline_repository().add_version,
            outline_id,
            req.content,
            req.change_note,
        )
    except KeyError as exc:
        raise ResourceNotFoundError("课程大纲不存在") from exc
    return success_response(saved)


@router.post("/{outline_id}/reuse")
async def reuse_outline(outline_id: str, req: ReuseRequest | None = None):
    try:
        reused = await run_in_threadpool(
            get_outline_repository().reuse,
            outline_id,
            req.version if req else None,
        )
    except KeyError as exc:
        raise ResourceNotFoundError("课程大纲或指定版本不存在") from exc
    return success_response(reused)


@router.get("/{outline_id}/export")
async def download_outline(
    outline_id: str,
    format: Literal["json", "xlsx", "docx"] = Query(default="json"),
    version: int | None = Query(default=None, ge=1),
):
    outline = await run_in_threadpool(_get_outline, outline_id, version)
    content, media_type, extension = await run_in_threadpool(export_outline, outline, format)
    filename = f"course_outline_{outline_id}_v{outline['version']}.{extension}"
    return StreamingResponse(
        io.BytesIO(content),
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
