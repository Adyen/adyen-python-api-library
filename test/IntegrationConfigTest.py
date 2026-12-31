import json
import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from integration import config


class IntegrationConfigTest(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "test-config.json"
        self.values = {"apiKey": "test", "merchantAccount": "merchant", "pspReference": "ref"}
        for mock in (patch.object(config, "CONFIG_FILE", self.path), patch.dict(os.environ)):
            mock.start()
            self.addCleanup(mock.stop)
        os.environ.pop(config.CONFIG_ENV, None)

    def test_missing_or_blank_environment_reads_file(self):
        self.path.write_text(json.dumps(self.values), encoding="utf-8")
        self.assertEqual(config.load_config(), self.values)
        os.environ[config.CONFIG_ENV] = " \n"
        self.assertEqual(config.load_config(), self.values)

    def test_environment_takes_precedence_and_accepts_shared_fields(self):
        self.path.write_text("invalid", encoding="utf-8")
        os.environ[config.CONFIG_ENV] = json.dumps(
            dict(self.values, merchantAccount=" merchant ", company="extra")
        )
        self.assertEqual(config.load_config(), self.values)

    def test_invalid_environment_does_not_fall_back_or_show_values(self):
        self.path.write_text(json.dumps(self.values), encoding="utf-8")
        for raw in ('{"apiKey":"private"', "[]", '{"apiKey":"private","pspReference":42}'):
            os.environ[config.CONFIG_ENV] = raw
            with self.assertRaises(ValueError) as error:
                config.load_config()
            self.assertNotIn("private", str(error.exception))

    def test_missing_file_explains_setup(self):
        with self.assertRaisesRegex(ValueError, "test-config.example.json"):
            config.load_config()

    def test_missing_blank_and_non_string_fields_are_reported_together(self):
        os.environ[config.CONFIG_ENV] = '{"merchantAccount":"  ","pspReference":42}'
        with self.assertRaisesRegex(ValueError, "apiKey, merchantAccount, pspReference"):
            config.load_config()
