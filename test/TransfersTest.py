import unittest

import Adyen
from Adyen import settings

try:
    from BaseTest import BaseTest
except ImportError:
    from .BaseTest import BaseTest


class TestManagement(unittest.TestCase):
    adyen = Adyen.Adyen()

    client = adyen.client
    test = BaseTest(adyen)
    client.xapikey = "YourXapikey"
    client.platform = "test"
    transfers_url = adyen.transfers.transfers_api.baseUrl

    def test_transfer_fund(self):
        request = {
            "amount": {"value": 110000, "currency": "EUR"},
            "balanceAccountId": "BAB8B2C3D4E5F6G7H8D9J6GD4",
            "category": "bank",
            "counterparty": {
                "bankAccount": {
                    "accountHolder": {
                        "fullName": "A. Klaassen",
                        "address": {
                            "city": "San Francisco",
                            "country": "US",
                            "postalCode": "94678",
                            "stateOrProvince": "CA",
                            "street": "Brannan Street",
                            "street2": "274",
                        },
                    }
                },
                "accountIdentification": {
                    "type": "numberAndBic",
                    "accountNumber": "123456789",
                    "bic": "BOFAUS3NXXX",
                },
            },
            "priority": "wire",
            "referenceForBeneficiary": "Your reference sent to the beneficiary",
            "reference": "Your internal reference for the transfer",
            "description": "Your description for the transfer",
        }
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/transfers/make-transfer-response.json"
        )
        result = self.adyen.transfers.transfers_api.transfer_funds(request)
        self.assertIsNotNone(result)

        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.transfers_url}/transfers",
            headers={
                "adyen-library-name": "adyen-python-api-library",
                "adyen-library-version": settings.LIB_VERSION,
                "User-Agent": "adyen-python-api-library/" + settings.LIB_VERSION,
            },
            json=request,
            xapikey="YourXapikey",
        )

    def test_get_all_transactions(self):
        self.adyen.client = self.test.create_client_from_file(
            200, None, "test/mocks/transfers/get-all-transactions.json"
        )

        result = self.adyen.transfers.transactions_api.get_all_transactions()
        self.assertIsNotNone(result)
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.transfers_url}/transactions",
            headers={
                "adyen-library-name": "adyen-python-api-library",
                "adyen-library-version": settings.LIB_VERSION,
                "User-Agent": "adyen-python-api-library/" + settings.LIB_VERSION,
            },
            json=None,
            xapikey="YourXapikey",
        )

    def test_get_transaction(self):
        transacion_id = "123"
        self.adyen.client = self.test.create_client_from_file(
            200, None, "test/mocks/transfers/get-transaction.json"
        )
        result = self.adyen.transfers.transactions_api.get_transaction(transacion_id)
        self.assertIsNotNone(result)
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.transfers_url}/transactions/{transacion_id}",
            headers={
                "adyen-library-name": "adyen-python-api-library",
                "adyen-library-version": settings.LIB_VERSION,
                "User-Agent": "adyen-python-api-library/" + settings.LIB_VERSION,
            },
            json=None,
            xapikey="YourXapikey",
        )

    def test_initiate_cashout(self):
        request = {
            "instructingBalanceAccountId": "BA00000000000000000000001",
            "amount": {"currency": "EUR", "value": 50000},
            "counterparty": {"transferInstrumentId": "SE00000000000000000000001"},
            "description": "Cashout to bank account",
            "referenceForBeneficiary": "CASHOUT-REF-001",
            "fee": {"amount": {"currency": "EUR", "value": 500}},
        }
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/transfers/initiate-cashout.json"
        )
        result = self.adyen.transfers.cash_out_api.initiate_cashout(request)
        self.assertIsNotNone(result)
        self.assertEqual("CO00000000000000000000001", result.message["id"])
        self.assertEqual(50000, result.message["amount"]["value"])
        self.assertEqual(
            ["cashoutRepayment", "cashoutFee"],
            [transfer["type"] for transfer in result.message["transfers"]],
        )

        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.transfers_url}/cashouts",
            headers={
                "adyen-library-name": "adyen-python-api-library",
                "adyen-library-version": settings.LIB_VERSION,
                "User-Agent": "adyen-python-api-library/" + settings.LIB_VERSION,
            },
            json=request,
            xapikey="YourXapikey",
        )

    def test_initiate_cashout_idempotency_key(self):
        request = {
            "instructingBalanceAccountId": "BA00000000000000000000001",
            "amount": {"currency": "EUR", "value": 50000},
            "counterparty": {"transferInstrumentId": "SE00000000000000000000001"},
        }
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/transfers/initiate-cashout.json"
        )
        self.adyen.transfers.cash_out_api.initiate_cashout(
            request, idempotency_key="test-idempotency-key-001"
        )

        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.transfers_url}/cashouts",
            headers={
                "adyen-library-name": "adyen-python-api-library",
                "adyen-library-version": settings.LIB_VERSION,
                "User-Agent": "adyen-python-api-library/" + settings.LIB_VERSION,
                "Idempotency-Key": "test-idempotency-key-001",
            },
            json=request,
            xapikey="YourXapikey",
        )

    def test_base_url_test_environment(self):
        url = self.adyen.client._determine_api_url("test", self.transfers_url)
        self.assertEqual(self.transfers_url, url)
        self.assertTrue(url.startswith("https://balanceplatform-api-test.adyen.com/btl/"))

    def test_base_url_live_environment(self):
        url = self.adyen.client._determine_api_url("live", self.transfers_url)
        expected = self.transfers_url.replace(
            "https://balanceplatform-api-test.adyen.com/btl/",
            "https://balanceplatform-api-live.adyen.com/btl/",
        )
        self.assertEqual(expected, url)
