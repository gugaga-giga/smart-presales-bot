"""文档路由模块"""

from typing import Optional

from fastapi import APIRouter, Depends, Query, UploadFile, File, Form
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import get_current_active_user, get_pagination_params, PaginationParams
from app.models.user import User
from app.schemas.knowledge import DocumentChunkResponse, DocumentResponse
from app.services.document_service import DocumentService
from app.utils.response import page_response, success_response

router = APIRouter(prefix="/documents", tags=["文档管理"])


@router.get("", summary="获取文档列表")
def get_document_list(
    knowledge_base_id: Optional[int] = Query(None, description="知识库ID"),
    status: Optional[str] = Query(None, description="处理状态"),
    pagination: PaginationParams = Depends(get_pagination_params),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """获取文档列表（分页）"""
    result = DocumentService.get_document_list(
        db, knowledge_base_id=knowledge_base_id,
        page=pagination.page, page_size=pagination.page_size,
        status=status,
    )
    items = [DocumentResponse.model_validate(doc).model_dump() for doc in result["items"]]
    return page_response(items, result["total"], result["page"], result["page_size"])


@router.get("/{doc_id}", summary="获取文档详情")
def get_document_detail(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """根据ID获取文档详情"""
    doc = DocumentService.get_document_by_id(db, doc_id)
    return success_response(data=DocumentResponse.model_validate(doc).model_dump())


@router.post("/upload", summary="上传文档")
async def upload_document(
    knowledge_base_id: int = Form(..., description="知识库ID"),
    file: UploadFile = File(..., description="上传的文件"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """上传文档到知识库

    支持的文件类型: pdf, docx, xlsx, txt, md, csv
    """
    doc = await DocumentService.upload_document(
        db, knowledge_base_id, file, user_id=current_user.id
    )
    return success_response(
        data=DocumentResponse.model_validate(doc).model_dump(),
        message="上传成功",
    )


@router.get("/{doc_id}/chunks", summary="获取文档分块列表")
def get_document_chunks(
    doc_id: int,
    pagination: PaginationParams = Depends(get_pagination_params),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """获取文档的分块列表"""
    result = DocumentService.get_document_chunks(
        db, doc_id, page=pagination.page, page_size=pagination.page_size,
    )
    items = [DocumentChunkResponse.model_validate(chunk).model_dump() for chunk in result["items"]]
    return page_response(items, result["total"], result["page"], result["page_size"])


@router.delete("/{doc_id}", summary="删除文档")
def delete_document(
    doc_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> dict:
    """删除文档"""
    DocumentService.delete_document(db, doc_id)
    return success_response(message="删除成功")
