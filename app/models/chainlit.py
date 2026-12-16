from sqlalchemy import Boolean, ForeignKey, Integer, String

from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class ChainlitUser(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    
    identifier: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    
    metadata_: Mapped[str] = mapped_column("metadata", String, nullable=False)
    
    createdAt: Mapped[str | None] = mapped_column(String, nullable=True)


class ChainlitThread(Base):
    __tablename__ = "threads"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    
    createdAt: Mapped[str | None] = mapped_column(String, nullable=True)
    
    name: Mapped[str | None] = mapped_column(String, nullable=True)
    
    userId: Mapped[str | None] = mapped_column(
        String, 
        ForeignKey("users.id", ondelete="CASCADE"), 
        nullable=True
    )
    
    userIdentifier: Mapped[str | None] = mapped_column(String, nullable=True)
    
    tags: Mapped[str | None] = mapped_column(String, nullable=True)
    
    metadata_: Mapped[str | None] = mapped_column("metadata", String, nullable=True)


class ChainlitStep(Base):
    __tablename__ = "steps"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    
    name: Mapped[str] = mapped_column(String, nullable=False)
    
    type: Mapped[str] = mapped_column(String, nullable=False)
    
    threadId: Mapped[str] = mapped_column(
        String, 
        ForeignKey("threads.id", ondelete="CASCADE"), 
        nullable=False
    )

    autoCollapse: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    
    parentId: Mapped[str | None] = mapped_column(String, nullable=True)
    
    streaming: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    
    waitForAnswer: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    
    isError: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    
    metadata_: Mapped[str | None] = mapped_column("metadata", String, nullable=True)
    
    tags: Mapped[str | None] = mapped_column(String, nullable=True)
    
    input: Mapped[str | None] = mapped_column(String, nullable=True)
    
    output: Mapped[str | None] = mapped_column(String, nullable=True)
    
    createdAt: Mapped[str | None] = mapped_column(String, nullable=True)
    
    command: Mapped[str | None] = mapped_column(String, nullable=True)
    
    start: Mapped[str | None] = mapped_column(String, nullable=True)
    
    end: Mapped[str | None] = mapped_column(String, nullable=True)
    
    generation: Mapped[str | None] = mapped_column(String, nullable=True)
    
    showInput: Mapped[str | None] = mapped_column(String, nullable=True)
    
    language: Mapped[str | None] = mapped_column(String, nullable=True)
    
    indent: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    defaultOpen: Mapped[bool | None] = mapped_column(Boolean, nullable=True)


class ChainlitElement(Base):
    __tablename__ = "elements"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    
    threadId: Mapped[str | None] = mapped_column(
        String, 
        ForeignKey("threads.id", ondelete="CASCADE"), 
        nullable=True
    )
    
    type: Mapped[str | None] = mapped_column(String, nullable=True)
    
    url: Mapped[str | None] = mapped_column(String, nullable=True)
    
    chainlitKey: Mapped[str | None] = mapped_column(String, nullable=True)
    
    name: Mapped[str] = mapped_column(String, nullable=False)
    
    display: Mapped[str | None] = mapped_column(String, nullable=True)
    
    objectKey: Mapped[str | None] = mapped_column(String, nullable=True)
    
    size: Mapped[str | None] = mapped_column(String, nullable=True)
    
    page: Mapped[int | None] = mapped_column(Integer, nullable=True)
    
    language: Mapped[str | None] = mapped_column(String, nullable=True)
    
    forId: Mapped[str | None] = mapped_column(String, nullable=True)
    
    mime: Mapped[str | None] = mapped_column(String, nullable=True)
    
    props: Mapped[str | None] = mapped_column(String, nullable=True)


class ChainlitFeedback(Base):
    __tablename__ = "feedbacks"

    id: Mapped[str] = mapped_column(String, primary_key=True)
    
    forId: Mapped[str] = mapped_column(String, nullable=False)
    
    threadId: Mapped[str] = mapped_column(
        String,
        ForeignKey("threads.id", ondelete="CASCADE"), 
        nullable=False
    )
    
    value: Mapped[int] = mapped_column(Integer, nullable=False)

    comment: Mapped[str | None] = mapped_column(String, nullable=True)
