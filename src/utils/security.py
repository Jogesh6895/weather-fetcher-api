"""Module for secure API key encryption and decryption.

This module provides functionality to encrypt and decrypt API keys
using Fernet symmetric encryption from the cryptography library.
"""

from cryptography.fernet import Fernet
import os
from pathlib import Path
from typing import Optional
from .exceptions import EncryptionError


class SecurityManager:
    """Manages encryption and decryption of sensitive data like API keys."""

    def __init__(self, encryption_key_path: Optional[str] = None):
        """Initialize the SecurityManager.

        Args:
            encryption_key_path: Path to encryption key file.
                If None, uses default path from environment or .encryption.key
        """
        if encryption_key_path is None:
            encryption_key_path = os.getenv("ENCRYPTION_KEY_PATH", ".encryption.key")

        self.encryption_key_path = Path(encryption_key_path)
        self._fernet: Optional[Fernet] = None

    def _generate_key(self) -> bytes:
        """Generate a new Fernet encryption key.

        Returns:
            New encryption key as bytes.
        """
        return Fernet.generate_key()

    def _load_key(self) -> bytes:
        """Load encryption key from file.

        Returns:
            Encryption key as bytes.

        Raises:
            EncryptionError: If key file doesn't exist or cannot be read.
        """
        if not self.encryption_key_path.exists():
            raise EncryptionError(
                f"Encryption key file not found at {self.encryption_key_path}. "
                "Please generate a key first."
            )

        try:
            with open(self.encryption_key_path, "rb") as key_file:
                return key_file.read()
        except (IOError, OSError) as e:
            raise EncryptionError(f"Failed to read encryption key: {e}")

    def save_key(self, key: Optional[bytes] = None) -> str:
        """Generate and save encryption key to file.

        Args:
            key: Optional custom key. If None, generates new key.

        Returns:
            Path to saved key file.

        Raises:
            EncryptionError: If key cannot be saved.
        """
        if key is None:
            key = self._generate_key()

        try:
            self.encryption_key_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.encryption_key_path, "wb") as key_file:
                key_file.write(key)

            return str(self.encryption_key_path)
        except (IOError, OSError) as e:
            raise EncryptionError(f"Failed to save encryption key: {e}")

    def encrypt(self, plaintext: str) -> bytes:
        """Encrypt plaintext string.

        Args:
            plaintext: String to encrypt.

        Returns:
            Encrypted bytes.

        Raises:
            EncryptionError: If encryption fails.
        """
        try:
            key = self._load_key()
            fernet = Fernet(key)
            encrypted = fernet.encrypt(plaintext.encode())
            return encrypted
        except Exception as e:
            raise EncryptionError(f"Failed to encrypt data: {e}")

    def decrypt(self, ciphertext: bytes) -> str:
        """Decrypt ciphertext bytes.

        Args:
            ciphertext: Encrypted bytes to decrypt.

        Returns:
            Decrypted plaintext string.

        Raises:
            EncryptionError: If decryption fails.
        """
        try:
            key = self._load_key()
            fernet = Fernet(key)
            decrypted = fernet.decrypt(ciphertext)
            return decrypted.decode()
        except Exception as e:
            raise EncryptionError(f"Failed to decrypt data: {e}")

    def save_encrypted_api_key(
        self, api_key: str, encrypted_key_path: Optional[str] = None
    ) -> str:
        """Encrypt and save API key to file.

        Args:
            api_key: API key to encrypt and save.
            encrypted_key_path: Path to save encrypted key.
                If None, uses path from environment or .encrypted_api.key

        Returns:
            Path to saved encrypted API key file.

        Raises:
            EncryptionError: If operation fails.
        """
        if encrypted_key_path is None:
            encrypted_key_path = os.getenv(
                "ENCRYPTED_API_KEY_PATH", ".encrypted_api.key"
            )

        encrypted_key_path = Path(encrypted_key_path)

        try:
            encrypted_data = self.encrypt(api_key)
            encrypted_key_path.parent.mkdir(parents=True, exist_ok=True)
            with open(encrypted_key_path, "wb") as enc_file:
                enc_file.write(encrypted_data)

            return str(encrypted_key_path)
        except Exception as e:
            raise EncryptionError(f"Failed to save encrypted API key: {e}")

    def load_decrypted_api_key(self, encrypted_key_path: Optional[str] = None) -> str:
        """Load and decrypt API key from file.

        Args:
            encrypted_key_path: Path to encrypted API key file.
                If None, uses path from environment or .encrypted_api.key

        Returns:
            Decrypted API key as string.

        Raises:
            EncryptionError: If operation fails.
        """
        if encrypted_key_path is None:
            encrypted_key_path = os.getenv(
                "ENCRYPTED_API_KEY_PATH", ".encrypted_api.key"
            )

        encrypted_key_path = Path(encrypted_key_path)

        if not encrypted_key_path.exists():
            raise EncryptionError(
                f"Encrypted API key file not found at {encrypted_key_path}."
            )

        try:
            with open(encrypted_key_path, "rb") as enc_file:
                encrypted_data = enc_file.read()

            return self.decrypt(encrypted_data)
        except Exception as e:
            raise EncryptionError(f"Failed to load decrypted API key: {e}")


def setup_api_key(api_key: str) -> SecurityManager:
    """Setup encryption and save API key.

    This is a convenience function to generate an encryption key
    and save the encrypted API key in one operation.

    Args:
        api_key: The API key to encrypt and save.

    Returns:
        Configured SecurityManager instance.

    Raises:
        EncryptionError: If setup fails.
    """
    security_manager = SecurityManager()

    security_manager.save_key()
    security_manager.save_encrypted_api_key(api_key)

    return security_manager


def get_api_key() -> str:
    """Load and return decrypted API key.

    This is a convenience function to load the encrypted API key
    and return the decrypted value.

    Returns:
        Decrypted API key as string.

    Raises:
        EncryptionError: If loading fails.
    """
    security_manager = SecurityManager()
    return security_manager.load_decrypted_api_key()


if __name__ == "__main__":
    print("This module provides encryption utilities for API keys.")
    print("Usage:")
    print("  from src.utils.security import setup_api_key, get_api_key")
    print("  security_manager = setup_api_key('your_api_key_here')")
    print("  api_key = get_api_key()")
