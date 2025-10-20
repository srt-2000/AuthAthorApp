from sqlalchemy import Text, String
from sqlalchemy.orm import mapped_column, Mapped

from app.database import Base


class Item(Base):
    id: Mapped[int] = mapped_column(primary_key=True)
    item_name: Mapped[str] = mapped_column(String(100), nullable=False)
    item_description: Mapped[str] = mapped_column(Text, nullable=True)

    def __str__(self):
        return (f"{self.__class__.__name__}(id={self.id}, "
                f"item_name={self.item_name!r})"
                f"item_description={self.item_description!r})"
                )

    def __repr__(self):
        return str(self)