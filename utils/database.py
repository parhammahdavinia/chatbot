import sqlite3
import aiosqlite
from datetime import datetime
from typing import Optional, List, Dict
import logging

logger = logging.getLogger(__name__)

DB_PATH = "parsabot.db"

# ایجاد جداول در صورت عدم وجود
async def init_db():
    """ایجاد جداول دیتابیس"""
    async with aiosqlite.connect(DB_PATH) as db:
        # جدول کاربران
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                balance INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        
        # جدول سفارش‌ها
        await db.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                order_id TEXT PRIMARY KEY,
                user_id INTEGER,
                service TEXT,
                plan TEXT,
                duration TEXT,
                price INTEGER,
                email TEXT,
                password TEXT,
                status TEXT DEFAULT 'pending',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        # جدول تراکنش‌ها
        await db.execute("""
            CREATE TABLE IF NOT EXISTS transactions (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                type TEXT,
                amount INTEGER,
                description TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        # جدول تیکت‌ها
        await db.execute("""
            CREATE TABLE IF NOT EXISTS tickets (
                ticket_id TEXT PRIMARY KEY,
                user_id INTEGER,
                subject TEXT,
                message TEXT,
                status TEXT DEFAULT 'open',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        await db.commit()
        logger.info("✅ دیتابیس آماده شد")

# توابع کاربران
async def get_or_create_user(user_id: int, username: Optional[str] = None, first_name: Optional[str] = None):
    """دریافت یا ایجاد کاربر"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT * FROM users WHERE user_id = ?",
            (user_id,)
        )
        user = await cursor.fetchone()
        
        if not user:
            await db.execute(
                "INSERT INTO users (user_id, username, first_name) VALUES (?, ?, ?)",
                (user_id, username, first_name)
            )
            await db.commit()
            logger.info(f"✅ کاربر جدید ایجاد شد: {user_id}")
            return {"user_id": user_id, "username": username, "first_name": first_name, "balance": 0}
        
        return {
            "user_id": user[0],
            "username": user[1],
            "first_name": user[2],
            "balance": user[3],
            "created_at": user[4]
        }

async def get_user_balance(user_id: int) -> int:
    """دریافت موجودی کاربر"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT balance FROM users WHERE user_id = ?",
            (user_id,)
        )
        result = await cursor.fetchone()
        return result[0] if result else 0

async def update_user_balance(user_id: int, amount: int):
    """به‌روزرسانی موجودی کاربر"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
            (amount, user_id)
        )
        await db.commit()

# توابع سفارش‌ها
async def create_order(order_id: str, user_id: int, service: str, plan: str, duration: str, 
                       price: int, email: str, password: str):
    """ایجاد سفارش جدید"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO orders (order_id, user_id, service, plan, duration, price, email, password, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'pending')
        """, (order_id, user_id, service, plan, duration, price, email, password))
        await db.commit()
        logger.info(f"✅ سفارش ایجاد شد: {order_id}")

async def get_order(order_id: str) -> Optional[Dict]:
    """دریافت سفارش با شماره سفارش"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT * FROM orders WHERE order_id = ?",
            (order_id,)
        )
        row = await cursor.fetchone()
        if not row:
            return None
        
        return {
            "order_id": row[0],
            "user_id": row[1],
            "service": row[2],
            "plan": row[3],
            "duration": row[4],
            "price": row[5],
            "email": row[6],
            "password": row[7],
            "status": row[8],
            "created_at": row[9]
        }

async def get_user_orders(user_id: int) -> List[Dict]:
    """دریافت تمام سفارش‌های کاربر"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT * FROM orders WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        rows = await cursor.fetchall()
        
        orders = []
        for row in rows:
            orders.append({
                "order_id": row[0],
                "user_id": row[1],
                "service": row[2],
                "plan": row[3],
                "duration": row[4],
                "price": row[5],
                "email": row[6],
                "password": row[7],
                "status": row[8],
                "created_at": row[9]
            })
        return orders

async def update_order_status(order_id: str, status: str):
    """به‌روزرسانی وضعیت سفارش"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "UPDATE orders SET status = ? WHERE order_id = ?",
            (status, order_id)
        )
        await db.commit()

# توابع تراکنش‌ها
async def create_transaction(user_id: int, type: str, amount: int, description: str = ""):
    """ایجاد تراکنش جدید"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO transactions (user_id, type, amount, description)
            VALUES (?, ?, ?, ?)
        """, (user_id, type, amount, description))
        await db.commit()
        logger.info(f"✅ تراکنش ایجاد شد: {user_id} - {type} - {amount}")

async def get_user_transactions(user_id: int) -> List[Dict]:
    """دریافت تراکنش‌های کاربر"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT * FROM transactions WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        rows = await cursor.fetchall()
        
        transactions = []
        for row in rows:
            transactions.append({
                "transaction_id": row[0],
                "user_id": row[1],
                "type": row[2],
                "amount": row[3],
                "description": row[4],
                "created_at": row[5]
            })
        return transactions

# توابع تیکت‌ها
async def create_ticket(ticket_id: str, user_id: int, subject: str, message: str):
    """ایجاد تیکت جدید"""
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
            INSERT INTO tickets (ticket_id, user_id, subject, message, status)
            VALUES (?, ?, ?, ?, 'open')
        """, (ticket_id, user_id, subject, message))
        await db.commit()
        logger.info(f"✅ تیکت ایجاد شد: {ticket_id}")

async def get_user_tickets(user_id: int) -> List[Dict]:
    """دریافت تیکت‌های کاربر"""
    async with aiosqlite.connect(DB_PATH) as db:
        cursor = await db.execute(
            "SELECT * FROM tickets WHERE user_id = ? ORDER BY created_at DESC",
            (user_id,)
        )
        rows = await cursor.fetchall()
        
        tickets = []
        for row in rows:
            tickets.append({
                "ticket_id": row[0],
                "user_id": row[1],
                "subject": row[2],
                "message": row[3],
                "status": row[4],
                "created_at": row[5]
            })
        return tickets

