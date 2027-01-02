"""Local FastAPI interface for the FileTract OCR pipeline."""

from contextlib import asynccontextmanager
import logging
from pathlib import Path
from struct import error as StructError
from typing import Annotated, BinaryIO, Literal
from uuid import uuid4

from fastapi import FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.exception_handlers import http_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from PIL import Image
from pydantic import BaseModel
from starlette.exceptions import HTTPException as StarletteHTTPException

from filetract.fields import CandidateName, FieldName, InvoiceField, extract_invoice_fields
from filetract.pipeline import DEFAULT_CONFIG, Mode, OcrPipeline


MAX_UPLOAD_BYTES = 5 * 1024 * 1024
MAX_IMAGE_PIXELS = 4_000_000
MULTIPART_OVERHEAD_BYTES = 64 * 1024
PROCESS_PATH = "/api/v1/process"
WORKSPACE = Path(__file__).with_name("workspace")
SAMPLE = WORKSPACE.parents[1] / "artifacts/day2/validation/ledger-0006/ledger-0006-v1.png"
logger = logging.getLogger(__name__)

Box = tuple[int, int, int, int]
Route = Literal["direct", "classical", "always-restore", "bypass", "re-ocr"]
ImageFormat = Literal["PNG", "JPEG"]


class Word(BaseModel):
    text: str
    box: Box
    confidence: float


class OcrCandidate(BaseModel):
    text: str
    words: list[Word]
    mean_word_confidence: float | None
    width: int
    height: int
    engine: str
    language: str
    elapsed_ms: float


class ProcessResponse(BaseModel):
    document_id: str
    page_count: Literal[1]
    image_format: ImageFormat
    mode: Mode
    route: Route
    selected_candidate: CandidateName
    text: str
    words: list[Word]
    mean_word_confidence: float | None
    page_box: Box
    restoration_applied: bool
    candidates: dict[CandidateName, OcrCandidate]
    review_required: bool
    review_flags: list[str]
    elapsed_ms: float
    ocr_version: str
    model_version: str | None
    invoice_fields: dict[FieldName, InvoiceField]


def rejection(status: int, code: str, message: str) -> HTTPException:
    return HTTPException(status, detail={"code": code, "message": message})


def validate_image(stream: BinaryIO, max_pixels: int) -> ImageFormat:
    stream.seek(0)
    signature = stream.read(8)
    image_format: ImageFormat
    if not signature:
        raise rejection(422, "empty_file", "The uploaded file is empty.")
    if signature == b"\x89PNG\r\n\x1a\n":
        image_format = "PNG"
    elif signature.startswith(b"\xff\xd8\xff"):
        image_format = "JPEG"
    else:
        raise rejection(415, "unsupported_image", "Upload a PNG or JPEG image.")
    stream.seek(0)
    try:
        with Image.open(stream, formats=[image_format]) as image:
            if image.width * image.height > max_pixels:
                raise rejection(413, "pixel_limit", "The decoded image exceeds the pixel limit.")
            if image.format != image_format or getattr(image, "n_frames", 1) != 1:
                raise rejection(415, "unsupported_image", "Upload a single-frame PNG or JPEG.")
            image.verify()
        stream.seek(0)
        with Image.open(stream, formats=[image_format]) as image:
            image.load()
    except (Image.DecompressionBombError, Image.DecompressionBombWarning) as exc:
        raise rejection(413, "pixel_limit", "The decoded image exceeds the pixel limit.") from exc
    except (OSError, EOFError, SyntaxError, ValueError, StructError) as exc:
        raise rejection(422, "invalid_image", "The image is corrupt or incomplete.") from exc
    stream.seek(0)
    return image_format


def create_app(
    config_path: Path = DEFAULT_CONFIG,
    *,
    max_upload_bytes: int = MAX_UPLOAD_BYTES,
    max_image_pixels: int = MAX_IMAGE_PIXELS,
) -> FastAPI:
    if min(max_upload_bytes, max_image_pixels) < 1:
        raise ValueError("Upload byte and pixel limits must be positive")

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        pipeline = OcrPipeline(config_path)
        pipeline.prepare("adaptive")
        app.state.pipeline = pipeline
        try:
            yield
        finally:
            del app.state.pipeline

    app = FastAPI(
        title="FileTract",
        version="0.1.0",
        lifespan=lifespan,
        max_body_size=max_upload_bytes + MULTIPART_OVERHEAD_BYTES,
        form_limits={"max_files": 1, "max_fields": 1, "max_part_size": 32},
    )

    @app.exception_handler(RequestValidationError)
    async def invalid_form(request: Request, _exc: RequestValidationError):
        error = rejection(422, "invalid_form", "Provide a file and a supported OCR mode.")
        return await http_exception_handler(request, error)

    @app.exception_handler(StarletteHTTPException)
    async def invalid_multipart(request: Request, exc: StarletteHTTPException):
        if request.url.path == PROCESS_PATH and exc.status_code == 400:
            exc = rejection(400, "invalid_multipart", "Send one file and an optional mode as multipart form data.")
        return await http_exception_handler(request, exc)

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.mount("/workspace/assets", StaticFiles(directory=WORKSPACE), name="workspace-assets")

    @app.get("/", include_in_schema=False)
    def workspace() -> FileResponse:
        return FileResponse(WORKSPACE / "index.html")

    @app.get("/workspace/sample", include_in_schema=False)
    def workspace_sample() -> FileResponse:
        if not SAMPLE.is_file():
            raise rejection(404, "sample_unavailable", "Generate the included synthetic dataset to use the sample.")
        return FileResponse(SAMPLE, media_type="image/png")

    @app.post(
        PROCESS_PATH,
        response_model=ProcessResponse,
        responses={
            400: {"description": "Malformed multipart form"},
            413: {"description": "Request bytes, file bytes, or decoded pixels exceed the limit"},
            415: {"description": "Unsupported image format"},
            422: {"description": "Missing file, invalid mode, empty file, or corrupt image"},
            500: {"description": "OCR processing failed"},
        },
    )
    def process(
        request: Request,
        file: Annotated[UploadFile, File(description="One PNG or JPEG image")],
        mode: Annotated[Mode, Form(description="OCR pipeline mode")] = "adaptive",
    ) -> ProcessResponse:
        stream = file.file
        file_bytes = stream.seek(0, 2)
        if file_bytes > max_upload_bytes:
            raise rejection(413, "file_limit", "The uploaded file exceeds the byte limit.")
        image_format = validate_image(stream, max_image_pixels)
        try:
            result = request.app.state.pipeline.process(stream, mode)
            fields = extract_invoice_fields(
                result["candidates"], result["selected_candidate"], result["review_flags"],
            )
            return ProcessResponse(document_id=uuid4().hex, page_count=1,
                                   image_format=image_format, invoice_fields=fields, **result)
        except Exception as exc:
            logger.error("OCR processing failed (%s)", type(exc).__name__)
            raise rejection(500, "processing_failed", "OCR processing failed.") from None

    return app


app = create_app()
