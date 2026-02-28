# 🔐 SecureCloudStore

SecureCloudStore is a simple encrypted file storage tool built in Python.  
It protects files before storing them using strong cryptography.

This project was created to demonstrate how hybrid encryption works in practice using:

- RSA (for secure key encryption)
- AES-256 GCM (for file encryption and integrity protection)

The goal of this tool is simple:
Encrypt files securely before placing them into a simulated cloud storage folder.

---

## 🚀 Features

- AES-256 file encryption
- RSA-2048 key encryption
- Authenticated encryption using AES-GCM
- Password-protected private key
- Upload and download functionality
- Encrypted cloud storage simulation
- CLI-based interface

## ⚙️ Installation

1. Clone the repository:
   git clone https://github.com/AchManas/SecureCloudStorageSimulation.git

2. Install dependencies:
    pip install -r requirements.txt


## 🛠 Usage

### Upload and encrypt a file

    python3 secure_cloud.py -u <filename>

### Download and decrypt a file

    python secure_cloud.py -d <filename>

### List encrypted files

    python secure_cloud.py -l

### Regenerate RSA keys

    python secure_cloud.py -g

---

## 🔐 How It Works

This tool uses hybrid encryption:

1. A random AES-256 key is generated.
2. The file is encrypted using AES-GCM.
3. The AES key is encrypted using RSA-2048.
4. The encrypted file, encrypted AES key, IV, and authentication tag are stored.

During download:
- The RSA private key decrypts the AES key.
- The AES key decrypts the file.
- GCM verifies file integrity.

---

## ⚠️ Important Notes

- Never upload your `keys/` folder to GitHub.
- Do not share your private key.
- Always remember your private key password.








