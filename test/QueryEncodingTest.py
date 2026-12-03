import unittest
from unittest.mock import Mock
from urllib.parse import parse_qs, urlsplit

import Adyen
from Adyen.util import get_query


class TestQueryEncoding(unittest.TestCase):
    def test_reserved_characters_round_trip(self):
        parameters = {
            "reference": "Invoice A&B + 10% #café",
            "filter[key]&name": "x=y?z/1",
            "empty": "",
            "pageNumber": 0,
            "category": ["one two", "a+b"],
        }
        encoded = get_query(parameters)
        self.assertIn("reference=Invoice%20A%26B%20%2B%2010%25%20%23caf%C3%A9", encoded)
        self.assertIn("category=one%20two&category=a%2Bb", encoded)
        self.assertEqual(
            parse_qs(urlsplit("https://example.test/" + encoded).query, keep_blank_values=True),
            {
                "reference": ["Invoice A&B + 10% #café"],
                "filter[key]&name": ["x=y?z/1"],
                "empty": [""],
                "pageNumber": ["0"],
                "category": ["one two", "a+b"],
            },
        )
        self.assertEqual(urlsplit("https://example.test/" + encoded).fragment, "")

    def test_public_service_preserves_query_values(self):
        adyen = Adyen.Adyen()
        adyen.client.platform = "test"
        adyen.client.xapikey = "test-api-key"
        adyen.client._init_http_client()
        request = Mock(return_value=["{}", {}, 200, {}])
        adyen.client.http_client.request = request
        parameters = {"reference": "A&B + # café", "pageNumber": 3}
        adyen.checkout.payments_api.payment_methods(
            {"merchantAccount": "test-merchant"}, query_parameters=parameters
        )
        url = request.call_args.args[1]
        self.assertEqual(
            parse_qs(urlsplit(url).query),
            {"reference": ["A&B + # café"], "pageNumber": ["3"]},
        )
        self.assertEqual(parameters, {"reference": "A&B + # café", "pageNumber": 3})

    def test_empty_query_keeps_existing_output(self):
        self.assertEqual(get_query({}), "?")
