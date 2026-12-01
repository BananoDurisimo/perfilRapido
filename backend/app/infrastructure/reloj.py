"""Hora actual en UTC (se inyecta para poder fijarla en las pruebas)."""

from datetime import UTC, datetime


class RelojSistema:
    def ahora(self) -> datetime:
        return datetime.now(UTC)
