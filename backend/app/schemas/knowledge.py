"""知识库相关的Pydantic Schema"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


# ==================== 知识库 ====================

class KnowledgeBaseCreate(BaseModel):
    """创建知识库请求"""

    name: str = Field(..., min_length=1, max_length=100, description="知识库名称")
    description: Optional[str] = Field(None, description="知识库描述")
    embedding_model: Optional[str] = Field(None, description="嵌入模型名称")


class KnowledgeBaseUpdate(BaseModel):
    """更新知识库请求"""

    name: Optional[str] = Field(None, min_length=1, max_length=100, description="知识库名称")
    description: Optional[str] = Field(None, description="知识库描述")
    is_active: Optional[bool] = Field(None, description="是否启用")


class KnowledgeBaseResponse(BaseModel):
    """知识库响应"""

    id: int = Field(..., description="知识库ID")
    name: str = Field(..., description="知识库名称")
    description: Optional[str] = Field(None, description="知识库描述")
    embedding_model: Optional[str] = Field(None, description="嵌入模型名称")
    document_count: int = Field(default=0, description="文档数量")
    chunk_count: int = Field(default=0, description="分块数量")
    is_active: bool = Field(..., description="是否启用")
    created_by: Optional[int] = Field(None, description="创建者ID")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")

    model_config = {"from_attributes": True}


# ==================== 文档 ====================

class DocumentUpload(BaseModel):
    """文档上传请求"""

    knowledge_base_id: int = Field(..., description="知识库ID")


class DocumentResponse(BaseModel):
    """文档响应"""

    id: int = Field(..., description="文档ID")
    knowledge_base_id: int = Field(..., description="知识库ID")
    title: str = Field(..., description="文档标题")
    file_name: str = Field(..., description="原始文件名")
    file_type: str = Field(..., description="文件类型")
    file_size: int = Field(default=0, description="文件大小(字节)")
    chunk_count: int = Field(default=0, description="分块数量")
    status: str = Field(..., description="处理状态")
    error_message: Optional[str] = Field(None, description="错误信息")
    created_by: Optional[int] = Field(None, description="上传者ID")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")

    model_config = {"from_attributes": True}


class DocumentChunkResponse(BaseModel):
    """文档分块响应"""

    id: int = Field(..., description="分块ID")
    document_id: int = Field(..., description="文档ID")
    chunk_index: int = Field(..., description="分块索引")
    content: str = Field(..., description="分块内容")
    token_count: int = Field(default=0, description="Token数量")
    created_at: datetime = Field(..., description="创建时间")

    model_config = {"from_attributes": True}
