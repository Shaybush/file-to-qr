"""FastAPI application for text to QR code conversion."""

import base64
import gzip
import json
import math
import os
from io import BytesIO

import qrcode
from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

app = FastAPI(
    title="Text to QR Code Generator",
    description="A simple service to generate QR codes from text",
    version="0.1.0"
)

# Setup templates
templates = Jinja2Templates(directory="src/text_to_qr/templates")

# Configuration
ALLOWED_EXTENSIONS = {".md", ".json", ".py", ".ts"}
MAX_FILE_SIZE = 51200  # 50KB in bytes
CHUNK_SIZE = 1400  # Max bytes of compressed+base64 data per QR code


@app.get("/")
async def root(request: Request):
    """Root endpoint - serve the main UI."""
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/decode")
async def decode_page(request: Request):
    """Decoder page - paste QR content to reconstruct files."""
    return templates.TemplateResponse("decode.html", {"request": request})


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "service": "text-to-qr"}


def generate_qr_code_base64(data: str) -> str:
    """Generate a QR code and return as base64 data URI."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_L,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    img = qr.make_image(fill_color="black", back_color="white")

    buffer = BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    img_base64 = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{img_base64}"


@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    """
    Upload a file and generate QR code(s) containing the compressed file data.

    Accepts: .md, .json, .py, .ts files up to 50KB
    Returns: JSON with QR code(s) as base64 data URIs
    """
    # Validate filename exists
    if not file.filename:
        raise HTTPException(status_code=400, detail="No filename provided")

    # Extract and validate file extension
    filename = file.filename
    ext = os.path.splitext(filename)[1].lower()

    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type '{ext}'. Allowed types: {', '.join(sorted(ALLOWED_EXTENSIONS))}"
        )

    # Read file content
    content = await file.read()
    original_size = len(content)

    # Validate file is not empty
    if original_size == 0:
        raise HTTPException(status_code=400, detail="File is empty")

    # Validate file size
    if original_size > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size is {MAX_FILE_SIZE} bytes (50KB), got {original_size} bytes"
        )

    # Compress content with gzip
    compressed_content = gzip.compress(content)
    compressed_size = len(compressed_content)

    # Encode compressed content to base64
    compressed_base64 = base64.b64encode(compressed_content).decode("utf-8")

    # Calculate number of chunks needed
    total_parts = math.ceil(len(compressed_base64) / CHUNK_SIZE)

    # Generate QR codes for each chunk
    qr_codes = []
    file_type = ext[1:]  # Remove leading dot

    for part_num in range(1, total_parts + 1):
        # Extract chunk
        start_idx = (part_num - 1) * CHUNK_SIZE
        end_idx = start_idx + CHUNK_SIZE
        chunk = compressed_base64[start_idx:end_idx]

        # Create QR data structure with short keys
        qr_data = {
            "f": filename,
            "t": file_type,
            "p": part_num,
            "n": total_parts,
            "z": 1,
            "c": chunk
        }

        # Convert to compact JSON
        qr_json = json.dumps(qr_data, separators=(",", ":"))

        # Generate QR code as base64 data URI
        qr_base64 = generate_qr_code_base64(qr_json)
        qr_codes.append(qr_base64)

    # Return JSON response
    return JSONResponse(content={
        "filename": filename,
        "original_size": original_size,
        "compressed_size": compressed_size,
        "total_parts": total_parts,
        "qr_codes": qr_codes
    })


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", "8080"))
    uvicorn.run("text_to_qr.main:app", host="0.0.0.0", port=port, reload=True)
