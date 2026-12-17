import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src.weather import fetch_weather


class WeatherTests(unittest.TestCase):
    @patch("src.weather.Groq")
    def test_fetch_weather_requires_groq_browser_search(self, groq_client):
        response = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(
                        content='{"location":"Coimbatore","condition":"Clear"}'
                    )
                )
            ]
        )
        groq_client.return_value.chat.completions.create.return_value = response

        weather = fetch_weather(
            "test-key", "Coimbatore", model="openai/gpt-oss-120b"
        )

        self.assertEqual(weather["condition"], "Clear")
        request = groq_client.return_value.chat.completions.create.call_args.kwargs
        self.assertEqual(request["tools"], [{"type": "browser_search"}])
        self.assertEqual(request["tool_choice"], "required")


if __name__ == "__main__":
    unittest.main()
