import unittest
from src.email_sender import build_email

class EmailTests(unittest.TestCase):
    def test_email_contains_weather_and_news(self):
        weather = {
            "location": "Coimbatore, Tamil Nadu, India",
            "condition": "Cloudy",
            "temperature_c": 28,
        }
        news = {
            "international": [{
                "title": "Global headline",
                "publisher": "Example International",
                "published_at": "2026-12-17T04:00:00Z",
                "url": "https://example.com/world",
                "description": "A global report.",
            }],
            "india": [{
                "title": "India headline",
                "publisher": "Example India",
                "published_at": "2026-12-17T04:00:00Z",
                "url": "https://example.com/india",
                "description": "An India report.",
            }],
        }
        subject, html, plain = build_email(weather, news, "Asia/Kolkata")
        self.assertIn("Daily Weather", subject)
        self.assertIn("28", html)
        self.assertIn("Global headline", html)
        self.assertIn("India headline", html)
        self.assertIn("example.com/world", html)
        self.assertIn("India headline", plain)

if __name__ == "__main__":
    unittest.main()
