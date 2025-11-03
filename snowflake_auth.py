"""
Snowflake Authentication Module

Handles both token-based and key-pair authentication for Snowflake Cortex Agents.
"""

import os
import time
import jwt
from typing import Optional
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.backends import default_backend


class SnowflakeAuth:
    """
    Handles authentication for Snowflake API requests.
    Supports both token-based and key-pair authentication.
    """
    
    def __init__(
        self,
        account: str,
        user: Optional[str] = None,
        token: Optional[str] = None,
        private_key_path: Optional[str] = None,
        private_key_passphrase: Optional[str] = None
    ):
        """
        Initialize Snowflake authentication.
        
        Args:
            account: Snowflake account identifier (e.g., 'myorg-myaccount')
            user: Snowflake username (required for key-pair auth)
            token: Pre-generated authentication token (for token-based auth)
            private_key_path: Path to private key file (for key-pair auth)
            private_key_passphrase: Passphrase for encrypted private key (optional)
        """
        self.account = account
        self.user = user
        self.token = token
        self.private_key_path = private_key_path
        self.private_key_passphrase = private_key_passphrase
        self._private_key = None
        
        # Determine authentication method
        if token:
            self.auth_method = "token"
        elif private_key_path and user:
            self.auth_method = "keypair"
            self._load_private_key()
        else:
            raise ValueError(
                "Must provide either 'token' or both 'user' and 'private_key_path' "
                "for authentication"
            )
    
    def _load_private_key(self):
        """Load and parse the private key from file."""
        if not os.path.exists(self.private_key_path):
            raise FileNotFoundError(f"Private key file not found: {self.private_key_path}")
        
        with open(self.private_key_path, 'rb') as key_file:
            private_key_data = key_file.read()
        
        # Determine the password for the key
        password = None
        if self.private_key_passphrase:
            password = self.private_key_passphrase.encode()
        
        try:
            # Try loading as PEM format (most common)
            self._private_key = serialization.load_pem_private_key(
                private_key_data,
                password=password,
                backend=default_backend()
            )
        except Exception as e:
            raise ValueError(f"Failed to load private key: {str(e)}")
    
    def get_jwt_token(self, lifetime: int = 3600) -> str:
        """
        Generate a JWT token for key-pair authentication.
        
        Args:
            lifetime: Token lifetime in seconds (default: 3600 = 1 hour)
            
        Returns:
            JWT token string
        """
        if not self._private_key:
            raise ValueError("Private key not loaded. Cannot generate JWT token.")
        
        # Prepare the qualified username
        account_upper = self.account.upper().replace('-', '_')
        user_upper = self.user.upper()
        qualified_username = f"{account_upper}.{user_upper}"
        
        # Current time
        now = int(time.time())
        
        # JWT payload
        payload = {
            "iss": f"{qualified_username}.SHA256:{self._get_public_key_fingerprint()}",
            "sub": qualified_username,
            "iat": now,
            "exp": now + lifetime
        }
        
        # Generate JWT token - pass the key object directly, not DER bytes
        token = jwt.encode(
            payload,
            self._private_key,
            algorithm='RS256'
        )
        
        return token
    
    def _get_public_key_fingerprint(self) -> str:
        """
        Generate the SHA-256 fingerprint of the public key.
        
        Returns:
            Base64-encoded fingerprint string
        """
        import hashlib
        import base64
        
        # Extract public key
        public_key = self._private_key.public_key()
        
        # Serialize to DER format
        public_key_der = public_key.public_bytes(
            encoding=serialization.Encoding.DER,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )
        
        # Calculate SHA-256 hash
        sha256_hash = hashlib.sha256(public_key_der).digest()
        
        # Encode to base64
        fingerprint = base64.b64encode(sha256_hash).decode('utf-8')
        
        return fingerprint
    
    def get_auth_token(self) -> str:
        """
        Get authentication token for API requests.
        
        Returns:
            Authentication token (either pre-provided token or generated JWT)
        """
        if self.auth_method == "token":
            return self.token
        elif self.auth_method == "keypair":
            return self.get_jwt_token()
        else:
            raise ValueError(f"Unknown authentication method: {self.auth_method}")
    
    def get_auth_headers(self) -> dict:
        """
        Get authentication headers for API requests.
        
        Returns:
            Dictionary of HTTP headers
        """
        token = self.get_auth_token()
        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }


def create_auth_from_env() -> SnowflakeAuth:
    """
    Create a SnowflakeAuth instance from environment variables.
    
    Environment Variables:
        SNOWFLAKE_ACCOUNT: Snowflake account identifier (required)
        SNOWFLAKE_USER: Snowflake username (required for key-pair auth)
        SNOWFLAKE_TOKEN: Pre-generated token (for token-based auth)
        SNOWFLAKE_PRIVATE_KEY_PATH: Path to private key (for key-pair auth)
        SNOWFLAKE_PRIVATE_KEY_PASSPHRASE: Passphrase for private key (optional)
    
    Returns:
        SnowflakeAuth instance
    """
    account = os.getenv("SNOWFLAKE_ACCOUNT")
    if not account:
        raise ValueError("SNOWFLAKE_ACCOUNT environment variable is required")
    
    user = os.getenv("SNOWFLAKE_USER")
    token = os.getenv("SNOWFLAKE_TOKEN")
    private_key_path = os.getenv("SNOWFLAKE_PRIVATE_KEY_PATH")
    private_key_passphrase = os.getenv("SNOWFLAKE_PRIVATE_KEY_PASSPHRASE")
    
    return SnowflakeAuth(
        account=account,
        user=user,
        token=token,
        private_key_path=private_key_path,
        private_key_passphrase=private_key_passphrase
    )

