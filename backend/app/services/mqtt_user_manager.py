"""
MQTT User Management Service
Manages MQTT user creation and ACL permissions directly via PostgreSQL.
"""

import logging
import secrets
import string
from typing import Optional, Tuple
import asyncpg

from app.core.config import settings

logger = logging.getLogger(__name__)


class MQTTUserManager:
    """
    Manages MQTT users and ACL permissions via direct database access.

    EMQX reads authentication and authorization from PostgreSQL tables.
    """

    @staticmethod
    def generate_password(length: int = 16) -> str:
        """
        Generate a secure random password.

        Args:
            length: Password length (default: 16)

        Returns:
            Secure random password
        """
        alphabet = string.ascii_letters + string.digits + "!@#$%^&*"
        password = ''.join(secrets.choice(alphabet) for _ in range(length))
        return password

    @staticmethod
    async def create_mqtt_user(
        device_id: str,
        password: Optional[str] = None
    ) -> Tuple[bool, str, Optional[str]]:
        """
        Create MQTT user and ACL entry directly in database.

        Args:
            device_id: Device ID (will be used as MQTT username)
            password: Password for the user (auto-generated if not provided)

        Returns:
            Tuple of (success: bool, password: str, error_message: Optional[str])

        Example:
            success, password, error = await create_mqtt_user("AQS-001")
            if success:
                print(f"MQTT user created with password: {password}")
        """
        if not password:
            password = MQTTUserManager.generate_password()

        conn = None
        try:
            # Connect to auth database
            conn = await asyncpg.connect(
                host=settings.AUTH_DB_HOST,
                port=settings.AUTH_DB_PORT,
                user=settings.AUTH_DB_USER,
                password=settings.AUTH_DB_PASSWORD,
                database=settings.AUTH_DB_NAME,
            )

            # Check if user already exists
            existing_user = await conn.fetchrow(
                "SELECT username FROM mqtt_user WHERE username = $1",
                device_id
            )

            if existing_user:
                logger.warning(f"MQTT user '{device_id}' already exists")
                return False, password, f"MQTT user '{device_id}' already exists"

            # Create MQTT user with bcrypt password hash
            await conn.execute(
                """
                INSERT INTO mqtt_user (username, password_hash, is_superuser)
                VALUES ($1, crypt($2, gen_salt('bf')), FALSE)
                """,
                device_id,
                password
            )

            logger.info(f"Created MQTT user: {device_id}")

            # Create ACL entry for the user
            # Allow pub/sub to sensors/{device_id}/#
            topic = f"sensors/{device_id}/#"
            await conn.execute(
                """
                INSERT INTO mqtt_acl (username, permission, action, topic)
                VALUES ($1, 'allow', 'pubsub', $2)
                ON CONFLICT (username, action, topic) DO NOTHING
                """,
                device_id,
                topic
            )

            logger.info(f"Created ACL entry for {device_id}: {topic}")

            return True, password, None

        except Exception as e:
            error_msg = f"Failed to create MQTT user '{device_id}': {str(e)}"
            logger.error(error_msg, exc_info=True)
            return False, password, error_msg

        finally:
            if conn:
                await conn.close()

    @staticmethod
    async def delete_mqtt_user(device_id: str) -> Tuple[bool, Optional[str]]:
        """
        Delete MQTT user and associated ACL entries from database.

        Args:
            device_id: Device ID (MQTT username)

        Returns:
            Tuple of (success: bool, error_message: Optional[str])
        """
        conn = None
        try:
            # Connect to auth database
            conn = await asyncpg.connect(
                host=settings.AUTH_DB_HOST,
                port=settings.AUTH_DB_PORT,
                user=settings.AUTH_DB_USER,
                password=settings.AUTH_DB_PASSWORD,
                database=settings.AUTH_DB_NAME,
            )

            # Delete ACL entries
            await conn.execute(
                "DELETE FROM mqtt_acl WHERE username = $1",
                device_id
            )

            # Delete user
            result = await conn.execute(
                "DELETE FROM mqtt_user WHERE username = $1",
                device_id
            )

            if result == "DELETE 0":
                logger.warning(f"MQTT user '{device_id}' not found")
                return False, f"MQTT user '{device_id}' not found"

            logger.info(f"Deleted MQTT user and ACL entries for: {device_id}")
            return True, None

        except Exception as e:
            error_msg = f"Failed to delete MQTT user '{device_id}': {str(e)}"
            logger.error(error_msg, exc_info=True)
            return False, error_msg

        finally:
            if conn:
                await conn.close()

    @staticmethod
    async def create_mqtt_user_with_uuid(
        device_uuid: str
    ) -> Tuple[bool, Optional[str]]:
        """
        Create MQTT user with UUID as username and password.

        Args:
            device_uuid: UUID string (used as both username and password)

        Returns:
            Tuple of (success: bool, error_message: Optional[str])
        """
        # Use UUID as both username and password
        success, _, error = await MQTTUserManager.create_mqtt_user(
            device_id=device_uuid,
            password=device_uuid
        )
        return success, error

    @staticmethod
    async def user_exists(device_id: str) -> bool:
        """
        Check if MQTT user exists in database.

        Args:
            device_id: Device ID (MQTT username)

        Returns:
            True if user exists, False otherwise
        """
        conn = None
        try:
            conn = await asyncpg.connect(
                host=settings.AUTH_DB_HOST,
                port=settings.AUTH_DB_PORT,
                user=settings.AUTH_DB_USER,
                password=settings.AUTH_DB_PASSWORD,
                database=settings.AUTH_DB_NAME,
            )

            result = await conn.fetchrow(
                "SELECT username FROM mqtt_user WHERE username = $1",
                device_id
            )

            return result is not None

        except Exception as e:
            logger.error(f"Failed to check MQTT user existence: {e}")
            return False

        finally:
            if conn:
                await conn.close()


# Global instance
mqtt_user_manager = MQTTUserManager()
