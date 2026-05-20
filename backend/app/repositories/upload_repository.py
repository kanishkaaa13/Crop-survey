from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.upload import Upload


class UploadRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, upload_id: str) -> Upload | None:
        return await self.session.get(Upload, upload_id)

    async def list_by_owner(self, owner_id: str, field_id: str | None = None) -> list[Upload]:
        stmt = select(Upload).where(Upload.user_id == owner_id)
        if field_id:
            stmt = stmt.where(Upload.field_id == field_id)
        stmt = stmt.order_by(Upload.created_at.desc())
        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def create(self, upload: Upload) -> Upload:
        self.session.add(upload)
        await self.session.flush()
        await self.session.refresh(upload)
        return upload
