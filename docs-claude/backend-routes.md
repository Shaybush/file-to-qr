# Backend Routes - Text to QR Code Service

## Base URL
- Local: `http://localhost:8080`

## Endpoints

### GET /
Root endpoint, returns HTML upload form page.
- Response: `text/html`

### GET /decode
Decoder page for reconstructing files from QR code content.
- Response: `text/html`
- Features: Multi-part support, JSON parsing, base64 decoding, gzip decompression (via pako.js)

### GET /health
Health check endpoint.
- Response: `{"status": "healthy", "service": "text-to-qr"}`

### POST /upload
Upload a file and generate QR code(s) with gzip-compressed content. Large files are split into multiple QR codes.

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (required) - The file to encode

**Constraints:**
- Allowed extensions: `.md`, `.json`, `.py`, `.ts`
- Max file size: 51200 bytes (50KB)
- File must not be empty
- Chunk size: 1400 bytes per QR code

**Success Response:**
- Status: 200
- Content-Type: `application/json`
- Body:
```json
{
  "filename": "example.py",
  "original_size": 5000,
  "compressed_size": 1200,
  "total_parts": 1,
  "qr_codes": ["data:image/png;base64,..."]
}
```

**QR Code Content Format (per chunk):**
```json
{"f":"filename.py","t":"py","p":1,"n":3,"z":1,"c":"<base64-gzip-chunk>"}
```
- f = filename
- t = type/extension
- p = part number (1-indexed)
- n = total parts
- z = 1 (indicates gzip compressed)
- c = content chunk (base64 of gzip data)

**Error Responses:**
- 400: Invalid file type
- 400: File too large (>50KB)
- 400: Empty file
- 400: No filename provided
