"""Upload validation, resource cleanup, and real OCR integration checks."""

import asyncio
from io import BytesIO
from pathlib import Path
from tempfile import SpooledTemporaryFile
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient
from PIL import Image
from starlette.formparsers import MultiPartParser

from filetract.api import MULTIPART_OVERHEAD_BYTES, PROCESS_PATH, create_app
from filetract.pipeline import DEFAULT_CONFIG


def image_bytes(image_format: str = "PNG", size: tuple[int, int] = (16, 16)) -> bytes:
    output = BytesIO()
    Image.new("RGB", size, "white").save(output, format=image_format)
    return output.getvalue()


def example_result() -> dict:
    candidate = {
        "text": "", "words": [], "mean_word_confidence": None, "width": 16, "height": 16,
        "engine": "tesseract 5.5.4", "language": "eng", "elapsed_ms": 1,
    }
    return {
        "mode": "direct", "route": "direct", "selected_candidate": "direct",
        "text": "", "words": [], "mean_word_confidence": None, "page_box": [0, 0, 16, 16],
        "restoration_applied": False, "candidates": {"direct": candidate},
        "review_required": True, "review_flags": ["empty_ocr"], "elapsed_ms": 1,
        "ocr_version": "tesseract 5.5.4", "model_version": None,
    }


class UploadValidationTests(unittest.TestCase):
    def setUp(self):
        pipeline_class = self.enterContext(patch("filetract.api.OcrPipeline"))
        self.pipeline = pipeline_class.return_value
        self.pipeline.process.return_value = example_result()
        self.app = create_app(max_upload_bytes=1024, max_image_pixels=400)
        self.client = self.enterContext(TestClient(self.app))

    def upload(self, content: bytes, name: str = "sample.png", mode: str = "direct"):
        return self.client.post(
            PROCESS_PATH,
            files={"file": (name, content, "application/octet-stream")},
            data={"mode": mode},
        )

    def track_spool_files(self):
        files = []

        def track(*args, **kwargs):
            file = SpooledTemporaryFile(*args, **kwargs)
            files.append(file)
            return file

        self.enterContext(patch("starlette.formparsers.SpooledTemporaryFile", side_effect=track))
        self.enterContext(patch.object(MultiPartParser, "spool_max_size", 32))
        return files

    def test_format_uses_contents_and_empty_corrupt_unsupported_uploads_are_rejected(self):
        accepted = self.upload(image_bytes("JPEG"), name="misleading.png")
        self.assertEqual(accepted.status_code, 200)
        self.assertEqual(accepted.json()["image_format"], "JPEG")
        for content, status, code in (
            (b"", 422, "empty_file"),
            (image_bytes()[:-22], 422, "invalid_image"),
            (image_bytes("JPEG")[:100], 422, "invalid_image"),
            (image_bytes("GIF"), 415, "unsupported_image"),
        ):
            with self.subTest(code=code):
                response = self.upload(content)
                self.assertEqual(response.status_code, status)
                self.assertEqual(response.json()["detail"]["code"], code)
        self.pipeline.process.assert_called_once()

    def test_file_byte_and_pixel_limits(self):
        source = image_bytes()
        at_limit = source.ljust(1024, b"\x00")
        self.assertEqual(self.upload(at_limit).status_code, 200)
        oversized = self.upload(at_limit + b"\x00")
        self.assertEqual(oversized.status_code, 413)
        self.assertEqual(oversized.json()["detail"]["code"], "file_limit")
        too_many_pixels = self.upload(image_bytes(size=(21, 20)))
        self.assertEqual(too_many_pixels.status_code, 413)
        self.assertEqual(too_many_pixels.json()["detail"]["code"], "pixel_limit")
        self.pipeline.process.assert_called_once()

    def test_request_body_limit_with_and_without_content_length(self):
        boundary = "filetract-test"
        header = (
            f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\";"
            " filename=\"sample.png\"\r\nContent-Type: image/png\r\n\r\n"
        ).encode()
        body_chunks = (header + image_bytes().ljust(1024, b"\x00"),
                       b"x" * MULTIPART_OVERHEAD_BYTES, f"\r\n--{boundary}--\r\n".encode())
        headers = {"Content-Type": f"multipart/form-data; boundary={boundary}"}
        self.assertEqual(self.client.post(
            PROCESS_PATH, content=b"".join(body_chunks), headers=headers,
        ).status_code, 413)
        files = self.track_spool_files()
        # Send separate receive messages. TestClient can combine iterable chunks.
        messages = []
        chunks = iter(enumerate(body_chunks))

        async def receive():
            index, body = next(chunks)
            return {"type": "http.request", "body": body, "more_body": index < len(body_chunks) - 1}

        async def send(message):
            messages.append(message)

        scope = {
            "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
            "method": "POST", "scheme": "http", "path": PROCESS_PATH,
            "root_path": "", "query_string": b"",
            "headers": [(b"content-type", headers["Content-Type"].encode()),
                        (b"transfer-encoding", b"chunked")],
        }
        asyncio.run(self.app(scope, receive, send))
        self.assertEqual(messages[0]["status"], 413)
        self.assertTrue(files)
        self.assertTrue(all(file._rolled and file.closed for file in files))
        self.pipeline.process.assert_not_called()

    def test_invalid_forms_and_duplicate_files(self):
        invalid_mode = self.upload(image_bytes(), mode="unknown")
        self.assertEqual(invalid_mode.status_code, 422)
        self.assertEqual(invalid_mode.json()["detail"]["code"], "invalid_form")
        missing = self.client.post(PROCESS_PATH)
        self.assertEqual(missing.status_code, 422)
        duplicate = self.client.post(PROCESS_PATH, files=[
            ("file", ("one.png", image_bytes(), "image/png")),
            ("file", ("two.png", image_bytes(), "image/png")),
        ])
        self.assertEqual(duplicate.status_code, 400)
        self.assertEqual(duplicate.json()["detail"]["code"], "invalid_multipart")
        self.pipeline.process.assert_not_called()

    def test_spools_close_on_success_validation_error_and_processing_error(self):
        files = self.track_spool_files()
        self.assertEqual(self.upload(image_bytes()).status_code, 200)
        self.assertEqual(self.upload(image_bytes()[:-22]).status_code, 422)
        self.pipeline.process.side_effect = RuntimeError("synthetic sensitive document text")
        with self.assertLogs("filetract.api", "ERROR") as logged:
            response = self.upload(image_bytes())
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.json()["detail"]["code"], "processing_failed")
        self.assertNotIn("synthetic sensitive document text", response.text + str(logged.output))
        self.assertEqual(len(files), 3)
        self.assertTrue(all(file._rolled and file.closed for file in files))


class RealOcrApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        root = DEFAULT_CONFIG.parent.parent
        cls.validation = root / "artifacts/day2/validation"
        required = (root / "artifacts/day5/selected.pt", root / ".tessdata/eng.traineddata",
                    cls.validation / "ledger-0006/ledger-0006-v1.png",
                    cls.validation / "ledger-0002/ledger-0002-v1.png")
        if not all(path.is_file() for path in required):
            raise unittest.SkipTest("Day 2 validation images and Day 5 weights are required")
        cls.client = cls.enterClassContext(TestClient(create_app()))

    def test_health_and_openapi_multipart_contract(self):
        self.assertEqual(self.client.get("/health").json(), {"status": "ok"})
        self.assertEqual(self.client.get("/docs").status_code, 200)
        route = self.client.get("/openapi.json").json()["paths"][PROCESS_PATH]["post"]
        self.assertIn("multipart/form-data", route["requestBody"]["content"])
        self.assertIn("application/json", route["responses"]["200"]["content"])

    def test_workspace_serves_frontend_and_synthetic_sample(self):
        page = self.client.get("/")
        self.assertEqual(page.status_code, 200)
        self.assertIn("Invoice workspace", page.text)
        for filename in ("workspace.css", "workspace.js"):
            self.assertEqual(self.client.get(f"/workspace/assets/{filename}").status_code, 200)
        sample = self.client.get("/workspace/sample")
        self.assertEqual(sample.headers["content-type"], "image/png")
        self.assertEqual(sample.content, (self.validation / "ledger-0006/ledger-0006-v1.png").read_bytes())

    def test_png_adaptive_re_ocr_retains_candidates_and_source_geometry(self):
        source = self.validation / "ledger-0006/ledger-0006-v1.png"
        response = self.client.post(PROCESS_PATH, files={"file": (source.name, source.read_bytes())})
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["route"], "re-ocr")
        self.assertEqual(result["image_format"], "PNG")
        self.assertEqual(result["page_box"], [0, 0, 960, 840])
        self.assertEqual(result["page_count"], 1)
        self.assertEqual(set(result["candidates"]), {"direct", "restored"})
        self.assertEqual(result["selected_candidate"], "restored")
        self.assertEqual(result["review_flags"], ["ocr_disagreement"])
        self.assertTrue(result["review_required"])
        self.assertTrue(result["restoration_applied"])
        self.assertTrue(result["model_version"])
        self.assertTrue(result["words"])

    def test_jpeg_adaptive_bypass(self):
        source = self.validation / "ledger-0002/ledger-0002-v1.png"
        output = BytesIO()
        with Image.open(source) as image:
            image.save(output, format="JPEG", quality=95)
        response = self.client.post(PROCESS_PATH, files={"file": ("invoice.jpg", output.getvalue())},
                                    data={"mode": "adaptive"})
        self.assertEqual(response.status_code, 200)
        result = response.json()
        self.assertEqual(result["route"], "bypass")
        self.assertEqual(result["image_format"], "JPEG")
        self.assertEqual(result["selected_candidate"], "direct")
        self.assertEqual(set(result["candidates"]), {"direct"})
        self.assertFalse(result["restoration_applied"])
        self.assertIsNone(result["model_version"])
        self.assertIn("INV-LEDGER-0002", result["text"])
        fields = result["invoice_fields"]
        self.assertEqual(fields["invoice_number"]["value"], "INV-LEDGER-0002")
        self.assertEqual(fields["invoice_date"]["value"], "2026-04-26")
        self.assertEqual(fields["total"]["value"], "1201.75")
        self.assertEqual(fields["total"]["currency"], "INR")
        for field in fields.values():
            self.assertEqual(field["evidence"][0]["candidate"], "direct")
            left, top, right, bottom = field["evidence"][0]["box"]
            self.assertTrue(0 <= left < right <= 960 and 0 <= top < bottom <= 840)

    def test_other_pipeline_modes_use_the_response_schema(self):
        source = self.validation / "ledger-0002/ledger-0002-v1.png"
        upload = {"file": (source.name, source.read_bytes())}
        for mode, candidate_name in (("direct", "direct"), ("classical", "classical"),
                                     ("always-restore", "restored")):
            with self.subTest(mode=mode):
                response = self.client.post(PROCESS_PATH, files=upload, data={"mode": mode})
                self.assertEqual(response.status_code, 200)
                result = response.json()
                self.assertEqual(result["route"], mode)
                self.assertEqual(result["selected_candidate"], candidate_name)
                self.assertEqual(set(result["candidates"]), {candidate_name})
