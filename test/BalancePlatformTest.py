import unittest

import Adyen
from Adyen import settings

try:
    from BaseTest import BaseTest
except ImportError:
    from .BaseTest import BaseTest


class TestBalancePlatform(unittest.TestCase):
    adyen = Adyen.Adyen()

    client = adyen.client
    test = BaseTest(adyen)
    client.xapikey = "YourXapikey"
    client.platform = "test"
    balance_platform_url = adyen.balancePlatform.platform_api.baseUrl
    expected_headers = {
        "adyen-library-name": "adyen-python-api-library",
        "adyen-library-version": settings.LIB_VERSION,
        "User-Agent": "adyen-python-api-library/" + settings.LIB_VERSION,
    }

    def test_creating_balance_account(self):
        request = {
            "accountHolderId": "AH32272223222B59K6ZKBBFNQ",
            "description": "S.Hopper - Main balance account",
        }
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/balance-account-created.json"
        )
        result = self.adyen.balancePlatform.balance_accounts_api.create_balance_account(request)
        self.assertEqual("AH32272223222B59K6ZKBBFNQ", result.message["accountHolderId"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.balance_platform_url}/balanceAccounts",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_creating_account_holder(self):
        request = {
            "description": "Liable account holder used for international payments and payouts",
            "reference": "S.Eller-001",
            "legalEntityId": "LE322JV223222D5GG42KN6869",
        }
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/account-holder-created.json"
        )
        result = self.adyen.balancePlatform.account_holders_api.create_account_holder(request)
        self.assertEqual("LE322JV223222D5GG42KN6869", result.message["legalEntityId"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.balance_platform_url}/accountHolders",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_get_balance_platform(self):
        platform_id = "YOUR_BALANCE_PLATFORM"
        self.adyen.client = self.test.create_client_from_file(
            200, None, "test/mocks/configuration/balance-platform-retrieved.json"
        )
        result = self.adyen.balancePlatform.platform_api.get_balance_platform(platform_id)
        self.assertEqual(platform_id, result.message["id"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.balance_platform_url}/balancePlatforms/{platform_id}",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_creating_payment_instrument(self):
        request = {
            "type": "bankAccount",
            "description": "YOUR_DESCRIPTION",
            "balanceAccountId": "BA3227C223222B5CTBLR8BWJB",
            "issuingCountryCode": "NL",
        }
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/business-account-created.json"
        )
        result = self.adyen.balancePlatform.payment_instruments_api.create_payment_instrument(
            request
        )
        self.assertEqual("BA3227C223222B5CTBLR8BWJB", result.message["balanceAccountId"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.balance_platform_url}/paymentInstruments",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_get_balance_account(self):
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        self.adyen.client = self.test.create_client_from_file(
            200, None, "test/mocks/configuration/balance-account-retrieved.json"
        )
        result = self.adyen.balancePlatform.balance_accounts_api.get_balance_account(
            balance_account_id
        )
        self.assertEqual(balance_account_id, result.message["id"])
        self.assertEqual("active", result.message["status"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.balance_platform_url}/balanceAccounts/{balance_account_id}",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_update_balance_account(self):
        request = {
            "description": "S.Hopper - Updated balance account",
        }
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/balance-account-updated.json"
        )
        result = self.adyen.balancePlatform.balance_accounts_api.update_balance_account(
            request, balance_account_id
        )
        self.assertEqual(balance_account_id, result.message["id"])
        self.assertEqual("S.Hopper - Updated balance account", result.message["description"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "PATCH",
            f"{self.balance_platform_url}/balanceAccounts/{balance_account_id}",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_create_sweep(self):
        request = {
            "counterparty": {
                "balanceAccountId": "BA32272223222B5FTD2KR6TJD",
            },
            "currency": "EUR",
            "schedule": {"type": "daily"},
            "triggerAmount": {"currency": "EUR", "value": 50000},
            "type": "push",
        }
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/sweep-created.json"
        )
        result = self.adyen.balancePlatform.custom_payout_schedules_sweeps_api.create_sweep(
            request, balance_account_id
        )
        self.assertEqual("SWPC4227C224555B5FTD2NT2JV4WN5", result.message["id"])
        self.assertEqual("active", result.message["status"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.balance_platform_url}/balanceAccounts/{balance_account_id}/sweeps",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_get_sweep(self):
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        sweep_id = "SWPC4227C224555B5FTD2NT2JV4WN5"
        self.adyen.client = self.test.create_client_from_file(
            200, None, "test/mocks/configuration/sweep-created.json"
        )
        result = self.adyen.balancePlatform.custom_payout_schedules_sweeps_api.get_sweep(
            balance_account_id, sweep_id
        )
        self.assertEqual(sweep_id, result.message["id"])
        self.assertEqual("push", result.message["type"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.balance_platform_url}/balanceAccounts/{balance_account_id}/sweeps/{sweep_id}",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_update_sweep(self):
        request = {
            "schedule": {"type": "weekly"},
            "triggerAmount": {"currency": "EUR", "value": 75000},
        }
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        sweep_id = "SWPC4227C224555B5FTD2NT2JV4WN5"
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/sweep-updated.json"
        )
        result = self.adyen.balancePlatform.custom_payout_schedules_sweeps_api.update_sweep(
            request, balance_account_id, sweep_id
        )
        self.assertEqual(sweep_id, result.message["id"])
        self.assertEqual("weekly", result.message["schedule"]["type"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "PATCH",
            f"{self.balance_platform_url}/balanceAccounts/{balance_account_id}/sweeps/{sweep_id}",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_delete_sweep(self):
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        sweep_id = "SWPC4227C224555B5FTD2NT2JV4WN5"
        self.adyen.client = self.test.create_client_from_file(204, None)
        result = self.adyen.balancePlatform.custom_payout_schedules_sweeps_api.delete_sweep(
            balance_account_id, sweep_id
        )
        self.assertEqual(204, result.status_code)
        self.adyen.client.http_client.request.assert_called_once_with(
            "DELETE",
            f"{self.balance_platform_url}/balanceAccounts/{balance_account_id}/sweeps/{sweep_id}",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_get_all_sweeps_for_balance_account(self):
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        self.adyen.client = self.test.create_client_from_file(
            200, None, "test/mocks/configuration/sweeps-list.json"
        )
        result = self.adyen.balancePlatform.custom_payout_schedules_sweeps_api.get_all_sweeps_for_balance_account(
            balance_account_id
        )
        self.assertEqual(1, len(result.message["sweeps"]))
        self.assertEqual("SWPC4227C224555B5FTD2NT2JV4WN5", result.message["sweeps"][0]["id"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.balance_platform_url}/balanceAccounts/{balance_account_id}/sweeps",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_get_all_transaction_rules_for_balance_account(self):
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        self.adyen.client = self.test.create_client_from_file(
            200, None, "test/mocks/configuration/transaction-rules-list.json"
        )
        result = self.adyen.balancePlatform.balance_accounts_api.get_all_transaction_rules_for_balance_account(
            balance_account_id
        )
        self.assertEqual(1, len(result.message["transactionRules"]))
        self.assertEqual("TR32272223222B5CMD3V73HXG", result.message["transactionRules"][0]["id"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.balance_platform_url}/balanceAccounts/{balance_account_id}/transactionRules",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_get_payment_instruments_linked_to_balance_account(self):
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        self.adyen.client = self.test.create_client_from_file(
            200, None, "test/mocks/configuration/payment-instruments-list.json"
        )
        result = self.adyen.balancePlatform.balance_accounts_api.get_payment_instruments_linked_to_balance_account(
            balance_account_id
        )
        self.assertEqual(1, len(result.message["paymentInstruments"]))
        self.assertEqual("PI32272223222B59M5TM658DT", result.message["paymentInstruments"][0]["id"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.balance_platform_url}/balanceAccounts/{balance_account_id}/paymentInstruments",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_creating_transfer_limit(self):
        request = {
            "amount": {"currency": "EUR", "value": 10000},
            "reference": "Your reference for the transfer limit",
            "scaInformation": {"scaOnApproval": True},
            "scope": "perTransaction",
            "startsAt": "2025-08-15T06:36:20+01:00",
            "endsAt": "2026-08-14T00:00:00+01:00",
            "transferType": "all",
        }

        balance_platform_id = "YOUR_BALANCE_PLATFORM_ID"

        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/transfer-limit-created.json"
        )
        result = self.adyen.balancePlatform.transfer_limits_balance_platform_level_api.create_transfer_limit(
            request, balance_platform_id
        )
        self.assertEqual("TRLI00000000000000000000000001", result.message["id"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.balance_platform_url}/balancePlatforms/{balance_platform_id}/transferLimits",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_creating_webhook(self):
        request = {
            "type": "balance",
            "target": {"type": "balanceAccount", "id": "BA00000000000000000LIABLE"},
            "currency": "USD",
            "status": "active",
            "conditions": [
                {"balanceType": "available", "conditionType": "lessThan", "value": 500000}
            ],
        }

        balance_platform_id = "YOUR_BALANCE_PLATFORM_ID"
        webhook_id = "YOUR_WEBHOOK_ID"

        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/webhook-setting-created.json"
        )
        result = self.adyen.balancePlatform.balances_api.create_webhook_setting(
            request, balance_platform_id, webhook_id
        )
        self.assertEqual("active", result.message["status"])
        self.assertEqual("BWHS00000000000000000000000001", result.message["id"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.balance_platform_url}/balancePlatforms/{balance_platform_id}/webhooks/{webhook_id}/settings",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_creating_payment_instrument_group(self):
        request = {"balancePlatform": "YOUR_BALANCE_PLATFORM", "txVariant": "mc"}
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/payment-instrument-group-created.json"
        )
        result = self.adyen.balancePlatform.payment_instrument_groups_api.create_payment_instrument_group(
            request
        )
        self.assertEqual("YOUR_BALANCE_PLATFORM", result.message["balancePlatform"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.balance_platform_url}/paymentInstrumentGroups",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_get_transaction_rule(self):
        transactionRuleId = "TR32272223222B5CMD3V73HXG"
        self.adyen.client = self.test.create_client_from_file(
            200, {}, "test/mocks/configuration/transaction-rule-retrieved.json"
        )
        result = self.adyen.balancePlatform.transaction_rules_api.get_transaction_rule(
            transactionRuleId
        )
        self.assertEqual(transactionRuleId, result.message["transactionRule"]["id"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.balance_platform_url}/transactionRules/{transactionRuleId}",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_update_network_token(self):
        request = {"status": "closed"}
        self.adyen.client = self.test.create_client_from_file(202, request)

        result = self.adyen.balancePlatform.network_tokens_api.update_network_token(
            request, "TK123ABC"
        )

        self.assertEqual(202, result.status_code)
        self.assertEqual({}, result.message)
        self.assertEqual("", result.raw_response)
        self.adyen.client.http_client.request.assert_called_once_with(
            "PATCH",
            f"{self.balance_platform_url}/networkTokens/TK123ABC",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_get_list_of_mandates(self):
        request = {}
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/get-mandates-success.json"
        )
        result = self.adyen.balancePlatform.direct_debit_mandates_api.get_list_of_mandates()
        self.assertEqual(1, len(result.message["mandates"]))
        self.assertEqual("MNDT7QXPLKT9R333640TX334709E", result.message["mandates"][0]["id"])
        self.assertEqual("approved", result.message["mandates"][0]["status"])
        self.assertEqual("bacs", result.message["mandates"][0]["type"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.balance_platform_url}/mandates",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_get_mandate_by_id(self):
        request = {}
        mandate_id = "MNDT7QXPLKT9R333640TX334709E"
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/get-mandate-success.json"
        )
        result = self.adyen.balancePlatform.direct_debit_mandates_api.get_mandate_by_id(mandate_id)
        self.assertEqual(mandate_id, result.message["id"])
        self.assertEqual("bacs", result.message["type"])
        self.assertEqual("approved", result.message["status"])
        self.assertEqual("BA43EKD334339T6N8X655DW77", result.message["balanceAccountId"])
        self.assertEqual("PI43EKK334339T6N8X65688CS", result.message["paymentInstrumentId"])
        self.assertEqual(
            "Example Merchant Ltd",
            result.message["counterparty"]["accountHolder"]["fullName"],
        )
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.balance_platform_url}/mandates/{mandate_id}",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_cancel_mandate(self):
        mandate_id = "MNDT7QXPLKT9R333640TX334709E"
        self.adyen.client = self.test.create_client_from_file(202, None)
        result = self.adyen.balancePlatform.direct_debit_mandates_api.cancel_mandate(mandate_id)

        self.assertEqual(202, result.status_code)
        self.assertEqual({}, result.message)
        self.assertEqual("", result.raw_response)
        self.adyen.client.http_client.request.assert_called_once_with(
            "POST",
            f"{self.balance_platform_url}/mandates/{mandate_id}/cancel",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_update_mandate(self):
        request = {"status": "approved"}
        mandate_id = "MNDT7QXPLKT9R333640TX334709E"
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/update-mandate-success.json"
        )
        result = self.adyen.balancePlatform.direct_debit_mandates_api.update_mandate(
            request, mandate_id
        )
        self.assertEqual(mandate_id, result.message["id"])
        self.assertEqual("approved", result.message["status"])
        self.assertEqual("bacs", result.message["type"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "PATCH",
            f"{self.balance_platform_url}/mandates/{mandate_id}",
            headers=self.expected_headers,
            json=request,
            xapikey="YourXapikey",
        )

    def test_get_tax_form_summary(self):
        request = {}
        account_holder_id = "AH00000000000000000000001"
        self.adyen.client = self.test.create_client_from_file(
            200, request, "test/mocks/configuration/get-tax-form-summary-success.json"
        )
        result = self.adyen.balancePlatform.account_holders_api.get_tax_form_summary(
            account_holder_id
        )
        self.assertEqual("available", result.message["taxForms"][0]["status"])
        self.adyen.client.http_client.request.assert_called_once_with(
            "GET",
            f"{self.balance_platform_url}/accountHolders/{account_holder_id}/taxFormSummary",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_managed_payout_schedules(self):
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        balance_platform_id = "YOUR_BALANCE_PLATFORM"
        schedule_id = "MPS00000000000000000000000001"
        request = {"schedule": {"type": "daily"}}
        api = self.adyen.balancePlatform.managed_payout_schedules_api
        test_cases = [
            (
                "apply managed schedule",
                api.apply_managed_schedule,
                (request, balance_account_id),
                "POST",
                f"/balanceAccounts/{balance_account_id}/payoutSchedules",
                request,
            ),
            (
                "delete balance account managed schedule",
                api.delete_balance_account_managed_schedule,
                (balance_account_id, schedule_id),
                "DELETE",
                f"/balanceAccounts/{balance_account_id}/payoutSchedules/{schedule_id}",
                None,
            ),
            (
                "get balance account managed schedule",
                api.get_balance_account_managed_schedule_by_id,
                (balance_account_id, schedule_id),
                "GET",
                f"/balanceAccounts/{balance_account_id}/payoutSchedules/{schedule_id}",
                None,
            ),
            (
                "get balance account managed schedules",
                api.get_balance_account_managed_schedules,
                (balance_account_id,),
                "GET",
                f"/balanceAccounts/{balance_account_id}/payoutSchedules",
                None,
            ),
            (
                "get balance platform managed schedule",
                api.get_balance_platform_managed_schedule_by_id,
                (balance_platform_id, schedule_id),
                "GET",
                f"/balancePlatforms/{balance_platform_id}/payoutSchedules/{schedule_id}",
                None,
            ),
            (
                "get balance platform managed schedules",
                api.get_balance_platform_managed_schedules,
                (balance_platform_id,),
                "GET",
                f"/balancePlatforms/{balance_platform_id}/payoutSchedules",
                None,
            ),
            (
                "get payout schedule executions",
                api.get_payout_schedule_executions,
                (balance_account_id, schedule_id),
                "GET",
                f"/balanceAccounts/{balance_account_id}/payoutSchedules/{schedule_id}/executions",
                None,
            ),
            (
                "update balance account managed schedule",
                api.update_balance_account_managed_schedule,
                (request, balance_account_id, schedule_id),
                "PATCH",
                f"/balanceAccounts/{balance_account_id}/payoutSchedules/{schedule_id}",
                request,
            ),
        ]

        for name, method, arguments, http_method, path, payload in test_cases:
            with self.subTest(name=name):
                self.adyen.client = self.test.create_client_from_file(200, payload)
                method(*arguments)
                self.adyen.client.http_client.request.assert_called_once_with(
                    http_method,
                    f"{self.balance_platform_url}{path}",
                    headers=self.expected_headers,
                    json=payload,
                    xapikey="YourXapikey",
                )

    def test_recurring_top_ups(self):
        balance_account_id = "BA32272223222B59CZ3T52DKZ"
        top_up_id = "RTU00000000000000000000000001"
        request = {
            "amount": {"currency": "EUR", "value": 1000},
            "frequency": "monthly",
        }
        api = self.adyen.balancePlatform.recurring_top_ups_api
        test_cases = [
            (
                "create recurring top up",
                api.create_recurring_top_up,
                (request, balance_account_id),
                "POST",
                f"/balanceAccounts/{balance_account_id}/recurringTopUps",
                request,
            ),
            (
                "delete recurring top up",
                api.delete_recurring_top_up,
                (balance_account_id, top_up_id),
                "DELETE",
                f"/balanceAccounts/{balance_account_id}/recurringTopUps/{top_up_id}",
                None,
            ),
            (
                "get recurring top ups",
                api.get_recurring_top_ups,
                (balance_account_id,),
                "GET",
                f"/balanceAccounts/{balance_account_id}/recurringTopUps",
                None,
            ),
            (
                "update recurring top up",
                api.update_recurring_top_ups,
                (request, balance_account_id, top_up_id),
                "PATCH",
                f"/balanceAccounts/{balance_account_id}/recurringTopUps/{top_up_id}",
                request,
            ),
        ]

        for name, method, arguments, http_method, path, payload in test_cases:
            with self.subTest(name=name):
                self.adyen.client = self.test.create_client_from_file(200, payload)
                method(*arguments)
                self.adyen.client.http_client.request.assert_called_once_with(
                    http_method,
                    f"{self.balance_platform_url}{path}",
                    headers=self.expected_headers,
                    json=payload,
                    xapikey="YourXapikey",
                )

    def test_delete_sca_device(self):
        device_id = "SCA00000000000000000000000001"
        self.adyen.client = self.test.create_client_from_file(204, None)

        result = self.adyen.balancePlatform.sca_device_management_api.delete_sca_device(device_id)

        self.assertEqual(204, result.status_code)
        self.adyen.client.http_client.request.assert_called_once_with(
            "DELETE",
            f"{self.balance_platform_url}/scaDevices/{device_id}",
            headers=self.expected_headers,
            json=None,
            xapikey="YourXapikey",
        )

    def test_base_url_test_environment(self):
        url = self.adyen.client._determine_api_url("test", self.balance_platform_url)
        self.assertEqual(self.balance_platform_url, url)
        self.assertTrue(url.startswith("https://balanceplatform-api-test.adyen.com/"))

    def test_base_url_live_environment(self):
        url = self.adyen.client._determine_api_url("live", self.balance_platform_url)
        expected = self.balance_platform_url.replace(
            "https://balanceplatform-api-test.adyen.com/",
            "https://balanceplatform-api-live.adyen.com/",
        )
        self.assertEqual(expected, url)
