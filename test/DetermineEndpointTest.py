import unittest

import Adyen
from Adyen.exceptions import AdyenEndpointInvalidFormat
from Adyen.services.posMobile import AdyenPosMobileApi

RECURRING_DETAILS = "/listRecurringDetails"

try:
    from BaseTest import BaseTest
except ImportError:
    from .BaseTest import BaseTest


class TestDetermineUrl(unittest.TestCase):
    adyen = Adyen.Adyen()

    client = adyen.client
    test = BaseTest(adyen)
    client.xapikey = "YourXapikey"
    checkout_url = adyen.checkout.payments_api.baseUrl
    checkout_version = checkout_url.split("/")[-1]
    payment_url = adyen.payment.payments_api.baseUrl
    payment_version = payment_url.split("/")[-1]
    binlookup_url = adyen.binlookup.bin_lookup_api.baseUrl
    management_url = adyen.management.account_merchant_level_api.baseUrl
    sessionauth_url = adyen.sessionAuthentication.session_authentication_api.baseUrl
    sessionauth_version = sessionauth_url.split("/")[-1]
    recurring_url = adyen.recurring.recurring_api.baseUrl
    recurring_version = recurring_url.split("/")[-1]
    capital_url = adyen.capital.grants_api.baseUrl
    capital_version = capital_url.split("/")[-1]

    def test_checkout_api_url_custom(self):
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        url = self.adyen.client._determine_api_url("live", self.checkout_url + "/payments")
        self.assertEqual(
            "https://1797a841fbb37ca7-AdyenDemo-checkout-"
            f"live.adyenpayments.com/checkout/{self.checkout_version}/payments",
            url,
        )

    def test_pos_mobile_api_url_live(self):
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        pos_mobile = AdyenPosMobileApi(self.client)
        pos_mobile_url = pos_mobile.pos_mobile_api.baseUrl
        pos_mobile_version = pos_mobile_url.split("/")[-1]
        url = self.adyen.client._determine_api_url("live", pos_mobile_url + "/sessions")
        self.assertEqual(
            "https://1797a841fbb37ca7-AdyenDemo-checkout-"
            f"live.adyenpayments.com/checkout/possdk/{pos_mobile_version}/sessions",
            url,
        )

    def test_checkout_api_url(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.checkout_url + "/payments/details")
        self.assertEqual(url, f"{self.checkout_url}/payments/details")

    def test_payments_invalid_platform(self):
        request = {
            "amount": {"value": "100000", "currency": "EUR"},
            "reference": "Your order number",
            "paymentMethod": {
                "type": "scheme",
                "number": "4111111111111111",
                "expiryMonth": "08",
                "expiryYear": "2018",
                "holderName": "John Smith",
                "cvc": "737",
            },
            "merchantAccount": "YourMerchantAccount",
            "returnUrl": "https://your-company.com/...",
        }

        self.client.platform = "live"
        self.client.live_endpoint_prefix = None

        try:
            self.adyen.checkout.payments_api.sessions(request)
        except AdyenEndpointInvalidFormat as error:
            self.assertIsNotNone(error)

    def test_pal_url_live_endpoint_prefix_live_platform(self):
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        url = self.adyen.client._determine_api_url("live", self.payment_url + "/payments")
        self.assertEqual(
            url,
            (
                "https://1797a841fbb37ca7-AdyenDemo-pal-"
                f"live.adyenpayments.com/pal/servlet/Payment/{self.payment_version}/payments"
            ),
        )

    def test_pal_url_live_endpoint_prefix_test_platform(self):
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        url = self.adyen.client._determine_api_url("test", self.payment_url + "/payments")
        self.assertEqual(url, f"{self.payment_url}/payments")

    def test_pal_url_no_live_endpoint_prefix_test_platform(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.payment_url + "/payments")
        self.assertEqual(url, f"{self.payment_url}/payments")

    def test_binlookup_url_no_live_endpoint_prefix_test_platform(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url(
            "test", self.binlookup_url + "/get3dsAvailability"
        )
        self.assertEqual(url, f"{self.binlookup_url}/get3dsAvailability")

    def test_checkout_api_url_orders(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.checkout_url + "/orders")
        self.assertEqual(url, f"{self.checkout_url}/orders")

    def test_checkout_api_url_order_cancel(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.checkout_url + "/orders/cancel")
        self.assertEqual(url, f"{self.checkout_url}/orders/cancel")

    def test_checkout_api_url_order_payment_methods_balance(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url(
            "test", self.checkout_url + "/paymentMethods/balance"
        )
        self.assertEqual(url, f"{self.checkout_url}/paymentMethods/balance")

    def test_checkout_api_url_sessions(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.checkout_url + "/sessions")
        self.assertEqual(url, f"{self.checkout_url}/sessions")

    def test_management_api_url_companies(self):
        companyId = "YOUR_COMPANY_ID"
        url = self.adyen.client._determine_api_url(
            "test", self.management_url + f"/companies/{companyId}/users"
        )
        self.assertEqual(url, f"{self.management_url}/companies/{companyId}/users")

    def test_secureauthentication_api_url(self):
        url = self.adyen.client._determine_api_url("test", self.sessionauth_url)
        self.assertEqual(url, self.sessionauth_url)

    def test_live_secureauthentication_api_url(self):
        url = self.adyen.client._determine_api_url("live", self.sessionauth_url + "/sessions")
        self.assertEqual(
            url, f"https://authe-live.adyen.com/authe/api/{self.sessionauth_version}/sessions"
        )

    def test_capital_api_url(self):
        url = self.adyen.client._determine_api_url("test", self.capital_url)
        self.assertEqual(url, self.capital_url)

    def test_live_capital_api_url(self):
        url = self.adyen.client._determine_api_url("live", self.capital_url)
        self.assertEqual(
            url, f"https://balanceplatform-api-live.adyen.com/capital/{self.capital_version}"
        )

    def test_recurring_api_base_url(self):
        self.assertTrue(
            self.recurring_url.startswith("https://pal-test.adyen.com/pal/servlet/Recurring/")
        )

    def test_recurring_api_url_test_platform(self):
        self.client.live_endpoint_prefix = None
        url = self.adyen.client._determine_api_url("test", self.recurring_url + RECURRING_DETAILS)
        self.assertEqual(url, f"{self.recurring_url}{RECURRING_DETAILS}")

    def test_recurring_api_url_live_with_prefix(self):
        self.client.live_endpoint_prefix = "1797a841fbb37ca7-AdyenDemo"
        url = self.adyen.client._determine_api_url("live", self.recurring_url + RECURRING_DETAILS)
        self.assertEqual(
            url,
            "https://1797a841fbb37ca7-AdyenDemo-pal-live.adyenpayments.com"
            f"/pal/servlet/Recurring/{self.recurring_version}{RECURRING_DETAILS}",
        )

    def test_recurring_api_url_live_no_prefix_raises(self):
        self.client.live_endpoint_prefix = None
        self.assertRaisesRegex(
            AdyenEndpointInvalidFormat,
            "Please set your live suffix",
            self.adyen.client._determine_api_url,
            "live",
            self.recurring_url + "RECURRING_DETAILS",
        )

    def test_set_url_version(self):
        self.client.api_payment_version = 99
        self.client.api_checkout_version = 88
        self.client.api_recurring_version = 77
        self.client.api_bin_lookup_version = 66
        try:
            payments_url = self.client._set_url_version("payments", self.payment_url)
            checkout_url = self.client._set_url_version("checkout", self.checkout_url)
            recurring_url = self.client._set_url_version("recurring", self.recurring_url)
            binlookup_url = self.client._set_url_version("binlookup", self.binlookup_url)

            self.assertTrue(payments_url.endswith("/v99"))
            self.assertTrue(checkout_url.endswith("/v88"))
            self.assertTrue(recurring_url.endswith("/v77"))
            self.assertTrue(binlookup_url.endswith("/v66"))
        finally:
            # Cleanup
            self.client.api_payment_version = None
            self.client.api_checkout_version = None
            self.client.api_recurring_version = None
            self.client.api_bin_lookup_version = None

    def test_set_url_version_none_does_not_modify_url(self):
        # Ensure version overrides are cleared
        self.client.api_payment_version = None
        self.client.api_checkout_version = None

        payments_url = self.client._set_url_version("payments", self.payment_url)
        checkout_url = self.client._set_url_version("checkout", self.checkout_url)

        # URL should remain unchanged when version override is None
        self.assertEqual(payments_url, self.payment_url)
        self.assertEqual(checkout_url, self.checkout_url)

    def test_set_url_version_edge_cases(self):
        self.client.api_payment_version = 99
        self.client.api_checkout_version = 88
        try:
            self.assertEqual(
                "https://checkout-test.adyen.com/v88/payments?foo=bar",
                self.client._set_url_version(
                    "checkout", "https://checkout-test.adyen.com/v71/payments?foo=bar"
                ),
            )
            self.assertEqual(
                "https://pal-test.adyen.com/pal/servlet/Payment/v99/",
                self.client._set_url_version(
                    "payments", "https://pal-test.adyen.com/pal/servlet/Payment/v68/"
                ),
            )
            self.assertEqual(
                "https://checkout-test.adyen.com/v71-beta/payments",
                self.client._set_url_version(
                    "checkout", "https://checkout-test.adyen.com/v71-beta/payments"
                ),
            )
            self.assertEqual(
                "https://v2.adyen.com/payments",
                self.client._set_url_version("payments", "https://v2.adyen.com/payments"),
            )
        finally:
            self.client.api_payment_version = None
            self.client.api_checkout_version = None
