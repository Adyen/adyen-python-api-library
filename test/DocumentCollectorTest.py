import unittest
from collections import UserDict
from email import policy
from email.parser import BytesParser
from http.server import BaseHTTPRequestHandler, HTTPServer
from io import BytesIO, StringIO
from threading import Thread
from unittest.mock import patch

from Adyen import Adyen
from Adyen.httpclient import encode_multipart, pycurl, requests


class UploadHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.upload = self.path, self.headers, body
        self.send_response(201)
        self.end_headers()
        self.wfile.write(b'{"pspReference":"TEST123"}')

    def log_message(self, *args):
        pass


class DocumentCollectorTest(unittest.TestCase):
    def test_upload_invoice(self):
        for backend in ("urllib", "requests", "pycurl"):
            with self.subTest(backend=backend):
                if (backend == "requests" and not requests) or (backend == "pycurl" and not pycurl):
                    self.skipTest(f"{backend} not installed")
                client = Adyen(xapikey="test-key", http_force=backend, http_timeout=5)
                api = client.documentCollector.documents_api
                self.assertEqual(api.baseUrl, "https://document-collector-test.adyen.com/v1")
                pdf = b"%PDF-1.4\r\n\x00\xff\r\n"
                with HTTPServer(("127.0.0.1", 0), UploadHandler) as server:
                    api.baseUrl = f"http://127.0.0.1:{server.server_port}/v1"
                    server.timeout = 5
                    worker = Thread(target=server.handle_request)
                    worker.start()
                    result = api.upload_cross_border_invoice(
                        {
                            "context": "paCbInvoice",
                            "merchantAccount": "Merchant",
                            "file": ("TEST123.pdf", BytesIO(pdf), "application/pdf"),
                        },
                        idempotency_key="test-id",
                    )
                    worker.join()

                self.assertEqual(result.status_code, 201)
                self.assertEqual(result.psp, "TEST123")
                path, headers, body = server.upload
                self.assertEqual(path, "/v1/crossBorderInvoices")
                self.assertEqual(headers["X-API-Key"], "test-key")
                self.assertEqual(headers["Idempotency-Key"], "test-id")
                self.assertEqual(headers.get_content_type(), "multipart/form-data")
                message = BytesParser(policy=policy.default).parsebytes(
                    f"Content-Type: {headers['Content-Type']}\r\n\r\n".encode() + body
                )
                parts = {
                    part.get_param("name", header="content-disposition"): part
                    for part in message.iter_parts()
                }
                self.assertEqual(parts["context"].get_content(), "paCbInvoice")
                self.assertEqual(parts["merchantAccount"].get_content(), "Merchant")
                self.assertEqual(parts["file"].get_filename(), "TEST123.pdf")
                self.assertEqual(parts["file"].get_content_type(), "application/pdf")
                self.assertEqual(parts["file"].get_payload(decode=True), pdf)

    def test_request_must_be_a_mapping(self):
        api = Adyen(xapikey="test-key").documentCollector.documents_api
        for request in (None, []):
            with self.subTest(request=request), self.assertRaisesRegex(TypeError, "dictionary"):
                api.upload_cross_border_invoice(request)

        request = UserDict(
            context="paCbInvoice", merchantAccount="Merchant", file=("x.pdf", BytesIO(), None)
        )
        with patch.object(api.client, "call_adyen_api") as call:
            api.upload_cross_border_invoice(request)
            call.assert_called_once()

    def test_invalid_file_parts(self):
        for file, error, message in (
            ((1, BytesIO(), None), ValueError, "filename"),
            (("x.pdf", "not a stream", None), ValueError, "binary stream"),
            ("abc", ValueError, "binary stream"),
            (("x.pdf", StringIO("text"), None), TypeError, "binary mode"),
        ):
            with self.subTest(file=file), self.assertRaisesRegex(error, message):
                encode_multipart({}, {"file": file})

    def test_invalid_file(self):
        api = Adyen(xapikey="test-key").documentCollector.documents_api
        for file in (None, (" ", BytesIO(), None), ("file.pdf", BytesIO(), "a/b\r\nX: y")):
            with self.subTest(file=file), self.assertRaises(ValueError):
                api.upload_cross_border_invoice(
                    {"context": "paCbInvoice", "merchantAccount": "Merchant", "file": file}
                )

    def test_file_must_be_three_item_tuple(self):
        api = Adyen(xapikey="test-key").documentCollector.documents_api
        for file in (("file.pdf", BytesIO()), b"%PDF"):
            with self.subTest(file=file), self.assertRaisesRegex(ValueError, "binary stream"):
                api.upload_cross_border_invoice(
                    {"context": "paCbInvoice", "merchantAccount": "Merchant", "file": file}
                )

    def test_non_string_fields_are_json_encoded(self):
        values = {"text": "a b", "flag": True, "count": 5, "items": ["a", "b"], "obj": {"k": 1}}
        body, content_type = encode_multipart(values, {})
        message = BytesParser(policy=policy.default).parsebytes(
            f"Content-Type: {content_type}\r\n\r\n".encode() + body
        )
        parts = {
            part.get_param("name", header="content-disposition"): part.get_content()
            for part in message.iter_parts()
        }
        self.assertEqual(
            parts,
            {"text": "a b", "flag": "true", "count": "5", "items": '["a", "b"]', "obj": '{"k": 1}'},
        )
