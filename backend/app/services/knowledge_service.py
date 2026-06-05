"""知识库服务模块，处理知识库CRUD和统计"""

from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.models.knowledge import KnowledgeBase
from app.schemas.knowledge import KnowledgeBaseCreate, KnowledgeBaseUpdate
from app.utils.pagination import paginate


class KnowledgeService:
    """知识库服务类"""

    @staticmethod
    def get_knowledge_base_by_id(db: Session, kb_id: int) -> KnowledgeBase:
        """根据ID获取知识库

        Args:
            db: 数据库会话
            kb_id: 知识库ID

        Returns:
            知识库对象

        Raises:
            NotFoundException: 知识库不存在
        """
        kb = db.query(KnowledgeBase).filter(KnowledgeBase.id == kb_id).first()
        if not kb:
            raise NotFoundException(message="知识库不存在")
        return kb

    @staticmethod
    def get_knowledge_base_list(
        db: Session,
        page: int = 1,
        page_size: int = 10,
        keyword: Optional[str] = None,
        is_active: Optional[bool] = None,
    ) -> dict:
        """获取知识库列表（分页）

        Args:
            db: 数据库会话
            page: 页码
            page_size: 每页数量
            keyword: 搜索关键词
            is_active: 是否启用筛选

        Returns:
            分页结果字典
        """
        query = db.query(KnowledgeBase)

        if keyword:
            query = query.filter(
                (KnowledgeBase.name.like(f"%{keyword}%"))
                | (KnowledgeBase.description.like(f"%{keyword}%"))
            )

        if is_active is not None:
            query = query.filter(KnowledgeBase.is_active == is_active)

        query = query.order_by(KnowledgeBase.created_at.desc())

        return paginate(query, page, page_size)

    @staticmethod
    def create_knowledge_base(
        db: Session, kb_data: KnowledgeBaseCreate, user_id: Optional[int] = None
    ) -> KnowledgeBase:
        """创建知识库

        Args:
            db: 数据库会话
            kb_data: 知识库创建数据
            user_id: 创建者ID

        Returns:
            创建的知识库对象
        """
        kb = KnowledgeBase(
            name=kb_data.name,
            description=kb_data.description,
            embedding_model=kb_data.embedding_model,
            created_by=user_id,
        )
        db.add(kb)
        db.commit()
        db.refresh(kb)
        return kb

    @staticmethod
    def update_knowledge_base(
        db: Session, kb_id: int, kb_data: KnowledgeBaseUpdate
    ) -> KnowledgeBase:
        """更新知识库

        Args:
            db: 数据库会话
            kb_id: 知识库ID
            kb_data: 知识库更新数据

        Returns:
            更新后的知识库对象

        Raises:
            NotFoundException: 知识库不存在
        """
        kb = KnowledgeService.get_knowledge_base_by_id(db, kb_id)

        update_fields = kb_data.model_dump(exclude_unset=True)
        for field, value in update_fields.items():
            setattr(kb, field, value)

        db.commit()
        db.refresh(kb)
        return kb

    @staticmethod
    def delete_knowledge_base(db: Session, kb_id: int) -> None:
        """删除知识库

        Args:
            db: 数据库会话
            kb_id: 知识库ID

        Raises:
            NotFoundException: 知识库不存在
        """
        kb = KnowledgeService.get_knowledge_base_by_id(db, kb_id)
        db.delete(kb)
        db.commit()

    @staticmethod
    def get_statistics(db: Session) -> dict:
        """获取知识库统计信息

        Args:
            db: 数据库会话

        Returns:
            统计信息字典
        """
        total_count = db.query(KnowledgeBase).count()
        active_count = db.query(KnowledgeBase).filter(KnowledgeBase.is_active == True).count()
        from app.models.knowledge import Document, DocumentChunk
        document_count = db.query(Document).count()
        chunk_count = db.query(DocumentChunk).count()

        return {
            "total_knowledge_bases": total_count,
            "active_knowledge_bases": active_count,
            "total_documents": document_count,
            "total_chunks": chunk_count,
        }
