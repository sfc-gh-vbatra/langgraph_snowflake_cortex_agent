#!/bin/bash

# Setup script for Key-Pair Authentication with Snowflake
# This script helps you generate and configure RSA key pair for Snowflake authentication

set -e  # Exit on error

echo "========================================================="
echo "Snowflake Key-Pair Authentication Setup"
echo "========================================================="
echo ""

# Check if OpenSSL is available
if ! command -v openssl &> /dev/null; then
    echo "❌ Error: OpenSSL is not installed"
    echo "   Please install OpenSSL first:"
    echo "   - macOS: brew install openssl"
    echo "   - Ubuntu/Debian: sudo apt-get install openssl"
    exit 1
fi

echo "✓ OpenSSL is available"
echo ""

# Create keys directory if it doesn't exist
KEYS_DIR="./Users/vbatra/RandomStuff"
if [ ! -d "$KEYS_DIR" ]; then
    mkdir -p "$KEYS_DIR"
    echo "✓ Created keys directory: $KEYS_DIR"
else
    echo "✓ Keys directory exists: $KEYS_DIR"
fi
echo ""

# Check if keys already exist
PRIVATE_KEY="$KEYS_DIR/rsa_key.p8"
PUBLIC_KEY="$KEYS_DIR/rsa_key.pub"

if [ -f "$PRIVATE_KEY" ] || [ -f "$PUBLIC_KEY" ]; then
    echo "⚠️  Warning: Key files already exist"
    echo "   Private key: $PRIVATE_KEY"
    echo "   Public key: $PUBLIC_KEY"
    echo ""
    read -p "Do you want to overwrite existing keys? (y/N): " -n 1 -r
    echo ""
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        echo "Setup cancelled. Using existing keys."
        exit 0
    fi
    echo ""
fi

# Generate RSA key pair
echo "Generating RSA key pair..."
echo ""

# Ask if user wants to encrypt the private key
read -p "Do you want to encrypt the private key with a passphrase? (Y/n): " -n 1 -r
echo ""
ENCRYPT_KEY=$REPLY

if [[ $ENCRYPT_KEY =~ ^[Nn]$ ]]; then
    # Generate unencrypted private key
    echo "Generating unencrypted 2048-bit RSA private key..."
    openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out "$PRIVATE_KEY" -nocrypt
    PASSPHRASE_REQUIRED="no"
else
    # Generate encrypted private key
    echo "Generating encrypted 2048-bit RSA private key..."
    echo "You will be asked to enter a passphrase."
    openssl genrsa 2048 | openssl pkcs8 -topk8 -inform PEM -out "$PRIVATE_KEY"
    PASSPHRASE_REQUIRED="yes"
fi

echo "✓ Private key generated: $PRIVATE_KEY"
echo ""

# Extract public key
echo "Extracting public key..."
openssl rsa -in "$PRIVATE_KEY" -pubout -out "$PUBLIC_KEY"
echo "✓ Public key generated: $PUBLIC_KEY"
echo ""

# Set secure permissions
chmod 600 "$PRIVATE_KEY"
chmod 644 "$PUBLIC_KEY"
echo "✓ Set secure file permissions"
echo ""

# Display public key for Snowflake
echo "========================================================="
echo "Public Key for Snowflake (copy this):"
echo "========================================================="
echo ""

# Extract public key content (without header/footer)
PUBLIC_KEY_CONTENT=$(grep -v "BEGIN PUBLIC KEY" "$PUBLIC_KEY" | grep -v "END PUBLIC KEY" | tr -d '\n')
echo "$PUBLIC_KEY_CONTENT"
echo ""

# Instructions for Snowflake
echo "========================================================="
echo "Next Steps:"
echo "========================================================="
echo ""
echo "1. Copy the public key content above"
echo ""
echo "2. In Snowflake, run this SQL command (replace placeholders):"
echo ""
echo "   ALTER USER your_username SET RSA_PUBLIC_KEY='$PUBLIC_KEY_CONTENT';"
echo ""
echo "   Replace 'your_username' with your Snowflake username"
echo ""
echo "3. Update your .env file with these settings:"
echo ""
echo "   SNOWFLAKE_ACCOUNT=your_account_identifier"
echo "   SNOWFLAKE_USER=your_username"
echo "   SNOWFLAKE_PRIVATE_KEY_PATH=$PRIVATE_KEY"

if [ "$PASSPHRASE_REQUIRED" = "yes" ]; then
    echo "   SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=your_passphrase"
else
    echo "   # SNOWFLAKE_PRIVATE_KEY_PASSPHRASE=  (leave empty for unencrypted key)"
fi

echo ""
echo "4. Remove or comment out the SNOWFLAKE_TOKEN line in .env:"
echo "   # SNOWFLAKE_TOKEN=..."
echo ""
echo "========================================================="
echo "Security Notes:"
echo "========================================================="
echo ""
echo "⚠️  Keep your private key secure!"
echo "   - Never commit it to version control"
echo "   - The keys/ directory is already in .gitignore"
echo "   - Consider encrypting the key with a passphrase"
echo ""
echo "✓ Setup complete!"
echo ""

