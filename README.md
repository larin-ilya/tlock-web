
Web interface for tlock/tle with Docker support
# 🔒 tlock-web

Web interface for [tlock/tle](https://github.com/drand/tlock) — time-based encryption/decryption using drand threshold networks.

## ✨ Features
- 🌐 Browser-based UI for encrypting/decrypting files with tlock
- 🐳 Ready-to-run Docker image (no Go/Python setup required)
- 🔐 Uses official tlock v1.2.0 binary from GitHub Releases
- 📦 Supports both duration-based (`-D`) and round-based (`-r`) encryption

## 🚀 Quick Start

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/tlock-web
cd tlock-web

# Build and run
docker build -t tlock-web .
docker run -d -p 49381:49381 --name tlock-web-app tlock-web

# Open in browser
# 👉 http://localhost:49381
```
🛠 Usage
Encrypt: Upload a file, set duration (e.g. 10s, 5m, 1h), download .tle file
Decrypt: Upload .tle file after the time has passed, get original file back
⚙️ Configuration
Env Var Default Description PORT
49381
Web server port
MAX_FILE_SIZE
100MB
Max upload size
🔗 Links
Original tlock: https://github.com/drand/tlock
Drand network: https://drand.love/
Quicknet chainhash: 52db9ba70e0cc0f6eaf7803dd07447a1f5477735fd3f661792ba94600c84e971
📄 License
MIT — see LICENSE file.
