# Text to QR Code Generator

A FastAPI-based web service for transferring text-based files between computers via QR codes. Upload a file on one computer, scan the QR code(s) from another device, and decode the content to retrieve the file.

## Features

- **File Transfer via QR Code**: Quick file sharing without network setup, USB drives, or cloud storage
- **Gzip Compression**: Reduces file size by 50-80% for code files
- **Multi-part QR Codes**: Large files automatically split into multiple scannable QR codes
- **Web UI**: Drag-and-drop file upload interface
- **Decoder Page**: Built-in decoder to reconstruct files from scanned QR content
- **RESTful API**: Programmatic access to all features

## Supported File Types

- `.md` - Markdown files
- `.json` - JSON files
- `.py` - Python files
- `.ts` - TypeScript files

## File Size Limits

- **Maximum file size**: 50KB
- **Compression**: Files are gzip compressed before encoding
- **Multi-part**: Large files are split into chunks (~1400 bytes each) with separate QR codes

## Prerequisites

- Python 3.10 or higher
- [uv](https://github.com/astral-sh/uv) package manager

## Setup Instructions

### 1. Install Dependencies

```bash
make install
```

Or manually with uv:

```bash
uv sync
```

### 2. Run the Application

#### Development Mode (with auto-reload)

```bash
make dev
```

#### Production Mode

```bash
make run
```

### 3. Custom Port

```bash
PORT=3000 make run
```

## Usage

### Web Interface

1. Open `http://localhost:8080` in your browser
2. Drag and drop a file or click to select
3. QR code(s) will be generated automatically
4. Scan the QR code(s) with your phone or another device
5. Use the decoder page to reconstruct the file

### Decoding Files

#### Option 1: Web Decoder (Recommended)

1. Navigate to `http://localhost:8080/decode`
2. Paste the scanned QR code content (JSON)
3. For multi-part files, add all parts
4. Click "Decode & Download"

#### Option 2: Command Line

For single-part files:
```bash
# Extract the "c" field from the scanned JSON and decode
echo "SCANNED_CONTENT" | base64 -d | gunzip > filename.ext
```

For multi-part files:
1. Scan all QR codes
2. Combine the "c" (content) fields in order
3. Decode and decompress:
```bash
echo "combined_base64" | base64 -d | gunzip > filename.ext
```

## QR Code Data Format

Each QR code contains JSON with these fields:

| Field | Description |
|-------|-------------|
| `f` | Original filename |
| `t` | File type (extension without dot) |
| `p` | Part number (1-based) |
| `n` | Total number of parts |
| `z` | Compression flag (1 = gzip) |
| `c` | Base64-encoded gzip-compressed content chunk |

Example:
```json
{
  "f": "example.py",
  "t": "py",
  "p": 1,
  "n": 2,
  "z": 1,
  "c": "H4sIAAAAAAAA..."
}
```

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | Main web interface |
| GET | `/decode` | Decoder page for reconstructing files |
| GET | `/health` | Health check endpoint |
| POST | `/upload` | Upload file and generate QR code(s) |
| GET | `/docs` | OpenAPI documentation |
| GET | `/redoc` | ReDoc documentation |

### POST /upload

**Request**: Multipart form with file

```bash
curl -X POST -F "file=@myfile.py" http://localhost:8080/upload
```

**Response**:
```json
{
  "filename": "myfile.py",
  "original_size": 1024,
  "compressed_size": 512,
  "total_parts": 1,
  "qr_codes": ["data:image/png;base64,..."]
}
```

### GET /health

```bash
curl http://localhost:8080/health
```

**Response**:
```json
{
  "status": "healthy",
  "service": "text-to-qr"
}
```

## Available Make Commands

| Command | Description |
|---------|-------------|
| `make install` | Install dependencies using uv sync |
| `make run` | Run in production mode |
| `make dev` | Run in development mode with auto-reload |
| `make clean` | Remove virtual environment and cache files |
| `make help` | Display available commands |

## Environment Variables

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | 8080 | Server port |

## Project Structure

```
text-to-qr/
├── src/
│   └── text_to_qr/
│       ├── __init__.py
│       ├── main.py
│       └── templates/
│           ├── index.html
│           └── decode.html
├── docs-claude/
│   ├── plan.md
│   ├── backend-routes.md
│   └── webui-templates-index.md
├── pyproject.toml
├── Makefile
├── render.yaml
└── README.md
```

## Deployment

This project is configured for deployment on Render.com using the `render.yaml` blueprint file.

The service will automatically deploy when pushed to the main branch.

## How It Works

1. **Upload**: User selects a text-based file
2. **Compress**: File content is compressed with gzip (50-80% reduction)
3. **Encode**: Compressed data is base64 encoded
4. **Chunk**: If data exceeds ~1400 bytes, it's split into chunks
5. **Generate**: QR codes are created for each chunk with metadata
6. **Scan**: User scans QR code(s) from another device
7. **Decode**: Content is combined, base64 decoded, and decompressed

## Limitations

- **File types**: Only .md, .json, .py, .ts files supported
- **File size**: Maximum 50KB
- **Binary files**: Not supported (text-based files only)
- **QR scanning**: Requires a QR scanner that can capture full JSON content

## License

MIT
