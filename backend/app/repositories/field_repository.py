from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.field import Field


class FieldRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, field_id: str) -> Field | None:
        return await self.session.get(Field, field_id)

    async def list_by_owner(self, owner_id: str) -> list[Field]:
        stmt = select(Field).where(Field.user_id == owner_id).order_by(Field.created_at.desc())
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def create(self, field: Field) -> Field:
        self.session.add(field)
        await self.session.flush()
        await self.session.refresh(field)
        return field

    async def update(self, field: Field, **data: object) -> Field:
        for key, value in data.items():
            setattr(field, key, value)
        await self.session.flush()
        await self.session.refresh(field)
        return field

    async def delete(self, field: Field) -> None:
        await self.session.delete(field)
        await self.session.flush()
