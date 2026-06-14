import mysql.connector
from mysql.connector.pooling import MySQLConnectionPool
from app.core.config import settings

# Connection pool agar tidak buka koneksi baru setiap request
_pool = MySQLConnectionPool(
    pool_name="main_pool",
    pool_size=5,
    host=settings.DB_HOST,
    port=settings.DB_PORT,
    user=settings.DB_USER,
    password=settings.DB_PASSWORD,
    database=settings.DB_NAME,
    autocommit=False,
)


def get_connection():
    """Ambil koneksi dari pool. Selalu pakai sebagai context manager."""
    return _pool.get_connection()