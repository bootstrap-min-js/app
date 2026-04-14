# Subscription Manager - Tauri Desktop Application

A modern desktop application built with Tauri (Rust) and vanilla JavaScript for managing subscriptions via API with MAC address authentication.

## Features

- **Automatic MAC Address Detection**: Automatically detects the device's MAC address on Windows, macOS, and Linux
- **Subscription Management**: Create new subscriptions and extend existing ones
- **Real-time Status**: View subscription status, start date, end date, and days remaining
- **Account Information**: Store and display account name and phone number
- **Activity Logging**: Track all operations with timestamps
- **Modern UI**: Beautiful gradient design with responsive layout

## Architecture

```
tauri-app/
├── src/                    # Frontend (HTML/CSS/JS)
│   └── index.html         # Main UI and application logic
├── src-tauri/             # Backend (Rust)
│   ├── src/
│   │   └── main.rs        # Rust backend with Tauri commands
│   ├── icons/             # Application icons
│   ├── Cargo.toml         # Rust dependencies
│   ├── tauri.conf.json    # Tauri configuration
│   └── build.rs           # Build script
└── package.json           # Node.js dependencies
```

## Prerequisites

1. **Node.js** (v16 or later)
2. **Rust** (latest stable version)
3. **Backend API Server** running on `http://localhost:5000`

## Installation

### 1. Install Rust

If you don't have Rust installed:

```bash
curl --proto '=https' --tlsv1.2 -sSf https://sh.rustup.rs | sh
```

### 2. Install Dependencies

```bash
cd tauri-app
npm install
```

### 3. Start the Backend API

Make sure the backend API server is running:

```bash
cd ../backend
pip install flask flask-sqlalchemy
python app.py
```

### 4. Run the Application

**Development mode:**
```bash
npm run tauri dev
```

**Build for production:**
```bash
npm run tauri build
```

## API Integration

The application communicates with a Flask backend API that provides the following endpoints:

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/subscription` | Create a new subscription |
| GET | `/api/subscription/<mac>` | Get subscription details |
| PUT | `/api/subscription/<mac>` | Extend subscription |
| GET | `/api/subscription/<mac>/verify` | Verify subscription status |

## Configuration

### API URL

To change the API server URL, modify the `API_BASE_URL` constant in `src-tauri/src/main.rs`:

```rust
const API_BASE_URL: &str = "http://localhost:5000/api";
```

### Window Settings

Adjust window size and other settings in `src-tauri/tauri.conf.json`:

```json
"app": {
  "windows": [
    {
      "title": "Subscription Manager",
      "width": 800,
      "height": 700
    }
  ]
}
```

## Usage

1. **Launch the application** - The app will automatically detect your MAC address
2. **Create Subscription** - Click "Subscribe" and enter:
   - Duration (in days)
   - Account name
   - Phone number
3. **Extend Subscription** - Click "Extend" to add more days to an existing subscription
4. **View Status** - The dashboard shows real-time subscription status

## Project Structure

### Frontend (`src/index.html`)
- Modern CSS with gradient backgrounds
- Modal dialogs for user input
- Real-time status updates
- Activity log viewer

### Backend (`src-tauri/src/main.rs`)
- **get_mac_address**: Detects device MAC address
- **check_subscription**: Verifies subscription status via API
- **create_subscription**: Creates new subscription with account info
- **extend_subscription**: Extends existing subscription
- **get_account_info**: Retrieves stored account information

## Building for Distribution

### Windows
```bash
npm run tauri build
# Output: src-tauri/target/release/bundle/msi/*.msi
```

### macOS
```bash
npm run tauri build
# Output: src-tauri/target/release/bundle/dmg/*.dmg
```

### Linux
```bash
npm run tauri build
# Output: src-tauri/target/release/bundle/deb/*.deb or appimage/*.AppImage
```

## Troubleshooting

### Connection Errors
- Ensure the backend API server is running on port 5000
- Check firewall settings
- Verify the API URL in `main.rs`

### MAC Address Detection
- On Linux, ensure network interfaces are accessible
- On Windows, run as administrator if needed
- On macOS, grant necessary permissions

### Build Issues
- Update Rust: `rustup update`
- Clear build cache: `cargo clean`
- Reinstall dependencies: `rm -rf node_modules && npm install`

## License

MIT License

## Author

Your Name
