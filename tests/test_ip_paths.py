import ipaddress
import unittest
from unittest.mock import patch
from urllib.parse import quote

from fastapi.testclient import TestClient

from main import app
from models.database import ModelDatabaseIPGeolocation


class IPPathTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)
        self.addCleanup(self.client.close)

    def test_scoped_ipv6_is_rejected_by_all_lookup_routes(self):
        with patch("main.crud.read_ip_geolocation") as lookup:
            for address in ("2408::1%ens18", "2408::1%1", "fe80::1%ens18"):
                for suffix in ("", "/country", "/isp"):
                    with self.subTest(address=address, suffix=suffix):
                        response = self.client.get(f"/{quote(address, safe='')}{suffix}")
                        self.assertEqual(response.status_code, 422)
                        self.assertEqual(response.json()["detail"][0]["loc"], ["path", "ip_address"])
            lookup.assert_not_called()

    def test_valid_addresses_reach_all_lookup_routes(self):
        info = ModelDatabaseIPGeolocation(country="CN", ISP="ISP")
        with patch("main.crud.read_ip_geolocation", return_value=info) as lookup:
            for address in ("8.8.8.8", "2408::1"):
                for suffix in ("", "/country", "/isp"):
                    with self.subTest(address=address, suffix=suffix):
                        response = self.client.get(f"/{quote(address, safe='')}{suffix}")
                        self.assertEqual(response.status_code, 200)
                        lookup.assert_called_with(ipaddress.ip_address(address))
                        if suffix == "/country":
                            self.assertEqual(response.text, "CN")
                        elif suffix == "/isp":
                            self.assertEqual(response.text, "ISP")
                        else:
                            self.assertEqual(response.json()["ip"], address)

    def test_invalid_ipv4_with_scope_is_rejected(self):
        with patch("main.crud.read_ip_geolocation") as lookup:
            response = self.client.get("/192.0.2.1%25ens18")
            self.assertEqual(response.status_code, 422)
            lookup.assert_not_called()


if __name__ == "__main__":
    unittest.main()
