"""宠物服务模块，处理宠物CRUD和统计"""

from typing import Optional

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundException
from app.models.pet import Pet
from app.schemas.pet import PetCreate, PetUpdate
from app.utils.pagination import paginate


class PetService:
    """宠物服务类"""

    @staticmethod
    def get_pet_by_id(db: Session, pet_id: int) -> Pet:
        """根据ID获取宠物

        Args:
            db: 数据库会话
            pet_id: 宠物ID

        Returns:
            宠物对象

        Raises:
            NotFoundException: 宠物不存在
        """
        pet = db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            raise NotFoundException(message="宠物不存在")
        return pet

    @staticmethod
    def get_pet_list(
        db: Session,
        page: int = 1,
        page_size: int = 10,
        species: Optional[str] = None,
        is_available: Optional[bool] = None,
        keyword: Optional[str] = None,
    ) -> dict:
        """获取宠物列表（分页）

        Args:
            db: 数据库会话
            page: 页码
            page_size: 每页数量
            species: 物种筛选
            is_available: 是否可售筛选
            keyword: 搜索关键词

        Returns:
            分页结果字典
        """
        query = db.query(Pet)

        if species:
            query = query.filter(Pet.species == species)

        if is_available is not None:
            query = query.filter(Pet.is_available == is_available)

        if keyword:
            query = query.filter(
                (Pet.name.like(f"%{keyword}%"))
                | (Pet.breed.like(f"%{keyword}%"))
                | (Pet.description.like(f"%{keyword}%"))
            )

        query = query.order_by(Pet.created_at.desc())

        return paginate(query, page, page_size)

    @staticmethod
    def create_pet(db: Session, pet_data: PetCreate) -> Pet:
        """创建宠物

        Args:
            db: 数据库会话
            pet_data: 宠物创建数据

        Returns:
            创建的宠物对象
        """
        pet = Pet(**pet_data.model_dump())
        db.add(pet)
        db.commit()
        db.refresh(pet)
        return pet

    @staticmethod
    def update_pet(db: Session, pet_id: int, pet_data: PetUpdate) -> Pet:
        """更新宠物

        Args:
            db: 数据库会话
            pet_id: 宠物ID
            pet_data: 宠物更新数据

        Returns:
            更新后的宠物对象

        Raises:
            NotFoundException: 宠物不存在
        """
        pet = PetService.get_pet_by_id(db, pet_id)

        update_fields = pet_data.model_dump(exclude_unset=True)
        for field, value in update_fields.items():
            setattr(pet, field, value)

        db.commit()
        db.refresh(pet)
        return pet

    @staticmethod
    def delete_pet(db: Session, pet_id: int) -> None:
        """删除宠物

        Args:
            db: 数据库会话
            pet_id: 宠物ID

        Raises:
            NotFoundException: 宠物不存在
        """
        pet = PetService.get_pet_by_id(db, pet_id)
        db.delete(pet)
        db.commit()

    @staticmethod
    def get_statistics(db: Session) -> dict:
        """获取宠物统计信息

        Args:
            db: 数据库会话

        Returns:
            统计信息字典
        """
        total = db.query(Pet).count()
        available = db.query(Pet).filter(Pet.is_available == True).count()

        # 按物种统计
        from sqlalchemy import func
        species_stats = (
            db.query(Pet.species, func.count(Pet.id))
            .group_by(Pet.species)
            .all()
        )

        return {
            "total": total,
            "available": available,
            "by_species": {species: count for species, count in species_stats},
        }
