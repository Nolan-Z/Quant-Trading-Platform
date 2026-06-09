import httpx
import pandas as pd

from app.config import settings


class QuestDBClient:
    """QuestDB HTTP client for time-series data."""

    def __init__(self):
        self.base_url = f"http://{settings.QUESTDB_HOST}:{settings.QUESTDB_HTTP_PORT}"

    async def query(self, sql: str) -> pd.DataFrame:
        """Execute SQL query and return DataFrame."""
        async with httpx.AsyncClient() as client:
            resp = await client.get(
                f"{self.base_url}/exec",
                params={"query": sql},
                timeout=30.0,
            )
            resp.raise_for_status()
            data = resp.json()
            if "dataset" not in data:
                return pd.DataFrame()
            columns = [col["name"] for col in data["columns"]]
            return pd.DataFrame(data["dataset"], columns=columns)

    async def get_klines(
        self, stock_code: str, frequency: str = "daily", limit: int = 500
    ) -> pd.DataFrame:
        """Get K-line data for a stock."""
        sql = f"""
        SELECT ts, open, high, low, close, volume, amount
        FROM klines
        WHERE stock_id = '{stock_code}' AND frequency = '{frequency}'
        ORDER BY ts DESC
        LIMIT {limit}
        """
        df = await self.query(sql)
        if not df.empty:
            df = df.sort_values("ts").reset_index(drop=True)
        return df


questdb = QuestDBClient()
