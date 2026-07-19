import os
from datetime import datetime, timezone

import aiosqlite


class Database:
    def __init__(self, path: str) -> None:
        self.path = path

    async def init(self) -> None:
        os.makedirs(os.path.dirname(self.path) or ".", exist_ok=True)
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS payments (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    full_name TEXT,
                    telegram_payment_charge_id TEXT UNIQUE NOT NULL,
                    provider_payment_charge_id TEXT,
                    amount_kopecks INTEGER NOT NULL,
                    paid_at TEXT NOT NULL
                )
                """
            )
            await db.commit()

    async def has_paid(self, user_id: int) -> bool:
        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute(
                "SELECT 1 FROM payments WHERE user_id = ?",
                (user_id,),
            )
            row = await cursor.fetchone()
            return row is not None

    async def save_payment(
        self,
        *,
        user_id: int,
        username: str | None,
        full_name: str,
        telegram_payment_charge_id: str,
        provider_payment_charge_id: str | None,
        amount_kopecks: int,
    ) -> None:
        paid_at = datetime.now(timezone.utc).isoformat()
        async with aiosqlite.connect(self.path) as db:
            await db.execute(
                """
                INSERT INTO payments (
                    user_id, username, full_name,
                    telegram_payment_charge_id, provider_payment_charge_id,
                    amount_kopecks, paid_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(user_id) DO UPDATE SET
                    username = excluded.username,
                    full_name = excluded.full_name,
                    telegram_payment_charge_id = excluded.telegram_payment_charge_id,
                    provider_payment_charge_id = excluded.provider_payment_charge_id,
                    amount_kopecks = excluded.amount_kopecks,
                    paid_at = excluded.paid_at
                """,
                (
                    user_id,
                    username,
                    full_name,
                    telegram_payment_charge_id,
                    provider_payment_charge_id,
                    amount_kopecks,
                    paid_at,
                ),
            )
            await db.commit()

    async def count_payments(self) -> int:
        async with aiosqlite.connect(self.path) as db:
            cursor = await db.execute("SELECT COUNT(*) FROM payments")
            row = await cursor.fetchone()
            return int(row[0]) if row else 0
