"""Test the core campus event helper functions."""
import unittest

from hw4 import (
    EVENTS,
    analyze_collaborations,
    app,
    average_attendance,
    filter_events_by_category,
    get_event_by_id,
    map_categories,
    reduce_categories,
)


class TestEvents(unittest.TestCase):
    """Check event lookup, category filtering, and attendance averages."""

    def test_valid_event_id(self):
        """An existing ID returns the complete matching event."""
        expected = {
            "id": 1,
            "title": "Python Study Jam",
            "category": "Academic",
            "organizer": "Data Club",
            "attendance": 45,
        }
        self.assertEqual(get_event_by_id(1), expected)

    def test_missing_event_id(self):
        """An unknown ID returns None."""
        self.assertIsNone(get_event_by_id(999))

    def test_category_ignores_capitalization(self):
        """Lowercase, uppercase, and mixed case return the same matches."""
        for category in ("academic", "ACADEMIC", "AcAdEmIc"):
            with self.subTest(category=category):
                events = filter_events_by_category(category)
                self.assertCountEqual([event["id"] for event in events], [1, 2, 7])
                for event in events:
                    self.assertEqual(event["category"], "Academic")

    def test_category_with_no_matches(self):
        """An unknown category returns an empty list."""
        self.assertEqual(filter_events_by_category("Sports"), [])

    def test_average_attendance(self):
        """The provided eight events have an average attendance of 58.125."""
        self.assertAlmostEqual(average_attendance(), 58.125)

    def test_last_event_id(self):
        """Lookup reaches the last event in the list."""
        expected = {
            "id": 8,
            "title": "Resume Workshop",
            "category": "Career",
            "organizer": "AI Club",
            "attendance": 50,
        }
        self.assertEqual(get_event_by_id(8), expected)


class TestAnalytics(unittest.TestCase):
    """Check category aggregation and organizer collaboration analysis."""

    def test_map_and_reduce(self):
        """Map emits event pairs and Reduce combines repeated categories."""
        pairs = map_categories(EVENTS)
        self.assertEqual(pairs, [
            ("Academic", 1), ("Academic", 1), ("Service", 1),
            ("Technology", 1), ("Service", 1), ("Career", 1),
            ("Academic", 1), ("Career", 1),
        ])
        self.assertEqual(reduce_categories(pairs), {
            "Academic": 3, "Service": 2, "Technology": 1, "Career": 2,
        })

    def test_empty_aggregation(self):
        """No events produce no category pairs or counts."""
        self.assertEqual(map_categories([]), [])
        self.assertEqual(reduce_categories([]), {})

    def test_collaboration_centrality(self):
        """All organizers have expected centralities, including a top tie."""
        centralities, highest = analyze_collaborations()
        self.assertEqual(centralities, {
            "Data Club": 0.75,
            "AI Club": 0.5,
            "Computing Society": 0.75,
            "Green Team": 0.5,
            "Community Club": 0.5,
        })
        self.assertCountEqual(highest, ["Data Club", "Computing Society"])


class TestAPI(unittest.TestCase):
    """Check JSON responses and HTTP behavior through Flask's test client."""

    def setUp(self):
        """Create a client without starting a network server."""
        self.client = app.test_client()

    def test_index_and_all_events(self):
        """The index lists endpoints and the events route returns all data."""
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.is_json)
        self.assertEqual(response.get_json()["endpoints"], [
            "/", "/events", "/events/<event_id>",
            "/events/category/<category>", "/analytics/categories",
        ])
        response = self.client.get("/events")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), EVENTS)

    def test_event_detail_and_missing_id(self):
        """An existing event returns 200 and a missing event returns JSON 404."""
        response = self.client.get("/events/2")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), EVENTS[1])
        response = self.client.get("/events/999")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json(), {"error": "Event not found"})

    def test_category_filter(self):
        """Category URLs support mixed case and categories without matches."""
        response = self.client.get("/events/category/AcAdEmIc")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), [EVENTS[0], EVENTS[1], EVENTS[6]])
        response = self.client.get("/events/category/Sports")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), [])

    def test_category_analytics(self):
        """The analytics route returns the expected category counts."""
        response = self.client.get("/analytics/categories")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json(), {
            "Academic": 3, "Service": 2, "Technology": 1, "Career": 2,
        })

    def test_write_methods_are_rejected(self):
        """Event endpoints reject create, update, and delete requests."""
        for method in ("POST", "PUT", "PATCH", "DELETE"):
            with self.subTest(method=method):
                response = self.client.open("/events", method=method)
                self.assertEqual(response.status_code, 405)


if __name__ == "__main__":
    unittest.main()
