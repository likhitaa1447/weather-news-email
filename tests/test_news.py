import unittest
from unittest.mock import Mock, patch

from src.news import fetch_top_news


class NewsTests(unittest.TestCase):
    @patch("src.news.requests.get")
    def test_fetch_top_news_looks_up_original_article_urls(self, get):
        def response(payload):
            mock_response = Mock()
            mock_response.json.return_value = payload
            mock_response.raise_for_status.return_value = None
            return mock_response

        def get_response(url, **kwargs):
            if url.endswith("/details"):
                article_uuid = kwargs["params"]["uuid"]
                return response({
                    "data": {
                        "uuid": article_uuid,
                        "original_url": f"https://publisher.example/{article_uuid}",
                    }
                })

            if kwargs["params"].get("country") == "IN":
                return response({
                    "data": [{
                        "uuid": "india-story",
                        "title": "India headline",
                        "published_at": "2026-12-17T04:00:00Z",
                        "publisher": "Example India",
                    }]
                })

            return response({
                "data": [{
                    "uuid": "global-story",
                    "title": "Global headline",
                    "published_at": "2026-12-17T03:00:00Z",
                    "publisher": "Example Global",
                }]
            })

        get.side_effect = get_response

        news = fetch_top_news("test-key", count=1)

        self.assertEqual(
            news["international"][0]["url"],
            "https://publisher.example/global-story",
        )
        self.assertEqual(
            news["india"][0]["url"],
            "https://publisher.example/india-story",
        )
        self.assertEqual(
            sum(call.args[0].endswith("/details") for call in get.call_args_list),
            2,
        )


if __name__ == "__main__":
    unittest.main()
