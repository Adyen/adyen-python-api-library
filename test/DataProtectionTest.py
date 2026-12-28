import unittest

import Adyen
from Adyen import settings

try:
    from BaseTest import BaseTest
except ImportError:
    from .BaseTest import BaseTest


class TestCheckout(unittest.TestCase):
    adyen = Adyen.Adyen()

    client = adyen.client
    test = BaseTest(adyen)
    client.xapikey = "YourXapikey"
    client.platform = "test"
    data_protection_url = adyen.dataProtection.data_protection_api.baseUrl
    lib_version = settings.LIB_VERSION

    def test_data_erasure(self):
        request = {
            "merchantAccount": "YOUR_MERCHANT_ACCOUNT",
            "pspReference": "9915520502347613",
            "forceErasure": True,
        }
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/dataProtection/erasure-response.json"
        )
        result = self.adyen.dataProtection.data_protection_api.request_subject_erasure(request)
        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.data_protection_url}/requestSubjectErasure",
            headers={
                "adyen-library-name": "adyen-python-api-library",
                "adyen-library-version": settings.LIB_VERSION,
                "User-Agent": "adyen-python-api-library/" + settings.LIB_VERSION,
            },
            xapikey="YourXapikey",
            json=request,
        )
        self.assertEqual("SUCCESS", result.message["result"])

    def test_base_url_test_environment(self):
        url = self.adyen.client._determine_api_url("test", self.data_protection_url)
        self.assertEqual(self.data_protection_url, url)
        self.assertTrue(
            url.startswith("https://ca-test.adyen.com/ca/services/DataProtectionService/")
        )

    def test_base_url_live_environment(self):
        url = self.adyen.client._determine_api_url("live", self.data_protection_url)
        expected = self.data_protection_url.replace(
            "https://ca-test.adyen.com/ca/services/DataProtectionService/",
            "https://ca-live.adyen.com/ca/services/DataProtectionService/",
        )
        self.assertEqual(expected, url)
