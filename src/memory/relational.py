"""Relational memory using SQLAlchemy with async support."""

from __future__ import annotations

import datetime
from typing import Any

import structlog
from sqlalchemy import DateTime, Integer, String, Text, create_engine
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, sessionmaker

logger = structlog.get_logger()


class Base(DeclarativeBase):
    """Base class for SQLAlchemy models."""


class AgentResult(Base):
    """SQLAlchemy model for storing agent task results."""

    __tablename__ = "agent_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    agent: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    task: Mapped[str] = mapped_column(Text, nullable=False)
    result: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime.datetime | None] = mapped_column(
        DateTime, default=lambda: datetime.datetime.now(datetime.UTC)
    )


class RelationalMemory:
    """Manages relational storage for agent results using SQLAlchemy.

    Uses synchronous SQLite engine for simplicity and portability.
    """

    def __init__(self, database_url: str = "sqlite:///./swarm.db") -> None:
        """Initialize the relational memory store.

        Args:
            database_url: SQLAlchemy database URL. Defaults to a local SQLite file.
        """
        sync_url = database_url.replace("sqlite+aiosqlite", "sqlite")
        self._engine = create_engine(sync_url, echo=False)
        Base.metadata.create_all(self._engine)
        self._session_factory = sessionmaker(bind=self._engine)
        logger.info("relational_memory_initialized", url=sync_url)

    def store_result(self, agent: str, task: str, result: str) -> int:
        """Store a task result for an agent.

        Args:
            agent: The agent name.
            task: Description of the task.
            result: The result output.

        Returns:
            The ID of the stored record.
        """
        with self._session_factory() as session:
            record = AgentResult(agent=agent, task=task, result=result)
            session.add(record)
            session.commit()
            record_id: int = record.id
            logger.debug("result_stored", agent=agent, record_id=record_id)
            return record_id

    def get_history(self, agent: str) -> list[dict[str, Any]]:
        """Get task history for a specific agent.

        Args:
            agent: The agent name to query for.

        Returns:
            List of dictionaries with task result history.
        """
        with self._session_factory() as session:
            records: list[AgentResult] = (
                session.query(AgentResult)
                .filter(AgentResult.agent == agent)
                .order_by(AgentResult.created_at.desc())
                .all()
            )
            return [
                {
                    "id": r.id,
                    "agent": r.agent,
                    "task": r.task,
                    "result": r.result,
                    "created_at": str(r.created_at),
                }
                for r in records
            ]
