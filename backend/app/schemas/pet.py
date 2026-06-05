"""宠物相关的Pydantic Schema"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class PetCreate(BaseModel):
    """创建宠物请求"""

    name: str = Field(..., min_length=1, max_length=100, description="宠物名称")
    species: str = Field(..., description="物种: cat/dog/bird/rabbit/fish/hamster/other")
    breed: Optional[str] = Field(None, max_length=100, description="品种")
    age: Optional[int] = Field(None, ge=0, description="年龄(月)")
    gender: Optional[str] = Field(None, description="性别: male/female/unknown")
    weight: Optional[str] = Field(None, description="体重")
    color: Optional[str] = Field(None, max_length=50, description="毛色")
    description: Optional[str] = Field(None, description="描述")
    image_url: Optional[str] = Field(None, description="图片URL")
    health_status: Optional[str] = Field(None, description="健康状况")
    is_available: bool = Field(default=True, description="是否可售")
    price: Optional[str] = Field(None, description="价格")


class PetUpdate(BaseModel):
    """更新宠物请求"""

    name: Optional[str] = Field(None, min_length=1, max_length=100, description="宠物名称")
    species: Optional[str] = Field(None, description="物种")
    breed: Optional[str] = Field(None, max_length=100, description="品种")
    age: Optional[int] = Field(None, ge=0, description="年龄(月)")
    gender: Optional[str] = Field(None, description="性别")
    weight: Optional[str] = Field(None, description="体重")
    color: Optional[str] = Field(None, max_length=50, description="毛色")
    description: Optional[str] = Field(None, description="描述")
    image_url: Optional[str] = Field(None, description="图片URL")
    health_status: Optional[str] = Field(None, description="健康状况")
    is_available: Optional[bool] = Field(None, description="是否可售")
    price: Optional[str] = Field(None, description="价格")


class PetResponse(BaseModel):
    """宠物响应"""

    id: int = Field(..., description="宠物ID")
    name: str = Field(..., description="宠物名称")
    species: str = Field(..., description="物种")
    breed: Optional[str] = Field(None, description="品种")
    age: Optional[int] = Field(None, description="年龄(月)")
    gender: Optional[str] = Field(None, description="性别")
    weight: Optional[str] = Field(None, description="体重")
    color: Optional[str] = Field(None, description="毛色")
    description: Optional[str] = Field(None, description="描述")
    image_url: Optional[str] = Field(None, description="图片URL")
    health_status: Optional[str] = Field(None, description="健康状况")
    is_available: bool = Field(..., description="是否可售")
    price: Optional[str] = Field(None, description="价格")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")

    model_config = {"from_attributes": True}
