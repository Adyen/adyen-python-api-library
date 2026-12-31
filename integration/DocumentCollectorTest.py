import unittest
from pathlib import Path
from uuid import uuid4

from Adyen import Adyen
from integration.config import load_config


class DocumentCollectorTest(unittest.TestCase):
    def test_upload_cross_border_invoice(self):
        config = load_config()
        adyen = Adyen(platform="test", xapikey=config["apiKey"], http_timeout=60)
        filename = f"{config['pspReference']}.pdf"
        with (Path(__file__).parent / "fixtures" / "invoice.pdf").open("rb") as invoice:
            result = adyen.documentCollector.documents_api.upload_cross_border_invoice(
                {
                    "context": "paCbInvoice",
                    "file": (filename, invoice, "application/pdf"),
                    "merchantAccount": config["merchantAccount"],
                },
                idempotency_key=uuid4().hex,
            )

        self.assertEqual(result.status_code, 201)
        self.assertEqual(result.message["context"], "paCbInvoice")
        self.assertEqual(result.message["fileName"], filename)
        self.assertEqual(result.message["merchantAccount"], config["merchantAccount"])
        self.assertEqual(result.message["pspReference"], config["pspReference"])
