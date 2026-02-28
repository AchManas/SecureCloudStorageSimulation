import os
import sys
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives import hashes
from cryptography.exceptions import InvalidTag

BASE_DIR = Path(__file__).resolve().parent
KEYS_DIR = BASE_DIR / "keys"
CLOUD_DIR = BASE_DIR / "cloud_storage"
PRIVATE_KEY_PATH = KEYS_DIR / "private.pem"
PUBLIC_KEY_PATH = KEYS_DIR / "public.pem"

# Display banner
def banner():
    print("")
    print("")
    print("")
    print(" SecureCloudStore")
    print("\033[0m")
    print(" 🔐 Encrypted File Protection 🔐")
    print()

# Prompt for private key password
def get_key_password():
    return input("Enter password to protect/load private key: ").encode()

# Generate and securely store rsa key pair
def generate_rsa_keys():
    password = get_key_password()

    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048
    )

    public_key = private_key.public_key()

    with open(PRIVATE_KEY_PATH, "wb") as f:
        f.write(
            private_key.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.PKCS8,
                encryption_algorithm=serialization.BestAvailableEncryption(password)
            )
        )

    try:
        os.chmod(PRIVATE_KEY_PATH, 0o600)
    except:
        pass

    with open(PUBLIC_KEY_PATH, "wb") as f:
        f.write(
            public_key.public_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PublicFormat.SubjectPublicKeyInfo
            )
        )

    print("RSA key pair generated and saved securely.")

# Generate random 256-bit AES key
def generate_aes_key():
    return os.urandom(32)

# Encrypt file using AES-GCM
def encrypt_file(file_path, aes_key):
    with open(file_path, "rb") as f:
        data = f.read()

    iv = os.urandom(12)
    cipher = Cipher(algorithms.AES(aes_key), modes.GCM(iv))
    encryptor = cipher.encryptor()
    ciphertext = encryptor.update(data) + encryptor.finalize()

    return ciphertext, iv, encryptor.tag

# Decrypts encrypted data
def decrypt_file(ciphertext, aes_key, iv, tag):
    try:
        cipher = Cipher(algorithms.AES(aes_key), modes.GCM(iv, tag))
        decryptor = cipher.decryptor()
        decrypted_data = decryptor.update(ciphertext) + decryptor.finalize()
        return decrypted_data
    except InvalidTag:
        print("Decryption failed: Data integrity check failed.")
        return None

# Encrypt AES key using RSA public key
def encrypt_aes_key(aes_key, public_key):
    encrypted_key = public_key.encrypt(
        aes_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return encrypted_key

# Decrypt AES key using RSA private key
def decrypt_aes_key(encrypted_key, private_key):
    decrypted_key = private_key.decrypt(
        encrypted_key,
        padding.OAEP(
            mgf=padding.MGF1(algorithm=hashes.SHA256()),
            algorithm=hashes.SHA256(),
            label=None
        )
    )
    return decrypted_key

# Load encrypted private key from disk
def load_private_key():
    password = get_key_password()

    with open(PRIVATE_KEY_PATH, "rb") as f:
        private_key = serialization.load_pem_private_key(
            f.read(),
            password=password
        )
    return private_key

# Loads public key
def load_public_key():
    with open(PUBLIC_KEY_PATH, "rb") as f:
        public_key = serialization.load_pem_public_key(f.read())
    return public_key

# Ensure RSA keys exist
def initialize_keys():
    if PRIVATE_KEY_PATH.exists() and PUBLIC_KEY_PATH.exists():
        pass
    else:
        generate_rsa_keys()

# Creates required project directories
def setup_directories():
    KEYS_DIR.mkdir(exist_ok=True)
    CLOUD_DIR.mkdir(exist_ok=True)

# Encrypts and uploads files to cloud storage
def upload(file_path):
    if not Path(file_path).is_file():
        print("Invalid file path.")
        return

    public_key = load_public_key()
    aes_key = generate_aes_key()
    ciphertext, iv, tag = encrypt_file(file_path, aes_key)
    encrypted_aes_key = encrypt_aes_key(aes_key, public_key)

    file_name = Path(file_path).name
    encrypted_file_path = CLOUD_DIR / (file_name + ".enc")
    encrypted_key_path = CLOUD_DIR / (file_name + ".key")
    iv_path = CLOUD_DIR / (file_name + ".iv")
    tag_path = CLOUD_DIR / (file_name + ".tag")

    with open(encrypted_file_path, "wb") as f:
        f.write(ciphertext)

    with open(encrypted_key_path, "wb") as f:
        f.write(encrypted_aes_key)

    with open(iv_path, "wb") as f:
        f.write(iv)

    with open(tag_path, "wb") as f:
        f.write(tag)

    print("File encrypted and uploaded successfully.")

# Downloads and decrypts file from cloud storage
def download(file_name):
    if "/" in file_name or "\\" in file_name:
        print("Invalid file name.")
        return

    private_key = load_private_key()

    encrypted_file_path = CLOUD_DIR / (file_name + ".enc")
    encrypted_key_path = CLOUD_DIR / (file_name + ".key")
    iv_path = CLOUD_DIR / (file_name + ".iv")
    tag_path = CLOUD_DIR / (file_name + ".tag")

    if not encrypted_file_path.exists():
        print("Encrypted file not found.")
        return

    with open(encrypted_file_path, "rb") as f:
        ciphertext = f.read()

    with open(encrypted_key_path, "rb") as f:
        encrypted_aes_key = f.read()

    with open(iv_path, "rb") as f:
        iv = f.read()

    with open(tag_path, "rb") as f:
        tag = f.read()

    aes_key = decrypt_aes_key(encrypted_aes_key, private_key)
    decrypted_data = decrypt_file(ciphertext, aes_key, iv, tag)

    if decrypted_data is None:
        return

    output_path = BASE_DIR / ("decrypted_" + file_name)

    with open(output_path, "wb") as f:
        f.write(decrypted_data)

    print("File downloaded and decrypted successfully.")

# List stored encrypted files
def list_files():
    files = [f.name.replace(".enc", "") for f in CLOUD_DIR.glob("*.enc")]

    if not files:
        print("No encrypted files found.")
        return

    print("Encrypted files:")
    for f in files:
        print(" -", f)

# Display help menu
def help_menu():
    print("Usage:")
    print(" -u <file_path> Upload and encrypt file")
    print(" -d <file_name> Download and decrypt file")
    print(" -g Regenerate RSA keys")
    print(" -l List encrypted files")
    print(" -h Show help menu")


def main():
    banner()
    setup_directories()
    initialize_keys()

    if len(sys.argv) < 2:
        help_menu()
        return

    flag = sys.argv[1]

    if flag == "-u" and len(sys.argv) == 3:
        file_path = sys.argv[2]
        if not os.path.exists(file_path):
            print("File does not exist.")
            return
        upload(file_path)

    elif flag == "-d" and len(sys.argv) == 3:
        file_name = sys.argv[2]
        download(file_name)

    elif flag == "-g":
        generate_rsa_keys()

    elif flag == "-l":
        list_files()

    elif flag == "-h":
        help_menu()

    else:
        help_menu()


if __name__ == "__main__":
    main()
