import sqlite3
from pathlib import Path
from typing import Optional, List, Tuple

from config.config import DATABASE_PATH


# ---------------------------------------------------------
# Database Connection
# ---------------------------------------------------------

def get_connection():
    """
    Create and return a SQLite database connection.
    """

    database_path = Path(DATABASE_PATH)

    database_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(
        database_path,
        check_same_thread=False
    )

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


# ---------------------------------------------------------
# Initialize Database
# ---------------------------------------------------------

def init_database():
    """
    Create the designs table if it does not exist.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS designs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            created_at TIMESTAMP
                DEFAULT CURRENT_TIMESTAMP,

            fabric_summary TEXT NOT NULL,

            design_spec TEXT NOT NULL,

            image_path TEXT,

            garment_type TEXT,

            occasion TEXT,

            fabric_length REAL,

            fabric_width REAL
        )
        """
    )

    connection.commit()
    connection.close()


# ---------------------------------------------------------
# Save Design
# ---------------------------------------------------------

def save_design(
    fabric_summary: str,
    design_spec: str,
    image_path: Optional[str] = None,
    garment_type: Optional[str] = None,
    occasion: Optional[str] = None,
    fabric_length: Optional[float] = None,
    fabric_width: Optional[float] = None
):
    """
    Save a generated design to the database.

    Returns:
        ID of the newly created design.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        INSERT INTO designs (
            fabric_summary,
            design_spec,
            image_path,
            garment_type,
            occasion,
            fabric_length,
            fabric_width
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            fabric_summary,
            design_spec,
            image_path,
            garment_type,
            occasion,
            fabric_length,
            fabric_width
        )
    )

    design_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return design_id


# ---------------------------------------------------------
# Get All Designs
# ---------------------------------------------------------

def get_design_history(
    limit: int = 50
) -> List[Tuple]:
    """
    Return recently generated designs.

    The return format is compatible with the
    existing pages/history.py.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            created_at,
            fabric_summary,
            design_spec,
            image_path
        FROM designs
        ORDER BY created_at DESC
        LIMIT ?
        """,
        (limit,)
    )

    rows = cursor.fetchall()

    connection.close()

    return rows


# ---------------------------------------------------------
# Get Design By ID
# ---------------------------------------------------------

def get_design_by_id(
    design_id: int
):
    """
    Get a single design by ID.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            id,
            created_at,
            fabric_summary,
            design_spec,
            image_path,
            garment_type,
            occasion,
            fabric_length,
            fabric_width
        FROM designs
        WHERE id = ?
        """,
        (design_id,)
    )

    row = cursor.fetchone()

    connection.close()

    return row


# ---------------------------------------------------------
# Delete Design
# ---------------------------------------------------------

def delete_design(
    design_id: int
):
    """
    Delete a design from the database.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        DELETE FROM designs
        WHERE id = ?
        """,
        (design_id,)
    )

    deleted = cursor.rowcount > 0

    connection.commit()
    connection.close()

    return deleted


# ---------------------------------------------------------
# Count Designs
# ---------------------------------------------------------

def count_designs():
    """
    Return total number of saved designs.
    """

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM designs"
    )

    count = cursor.fetchone()[0]

    connection.close()

    return count


# ---------------------------------------------------------
# Initialize database when module loads
# ---------------------------------------------------------

init_database()