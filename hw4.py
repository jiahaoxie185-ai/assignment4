"""Provide a read-only campus events API, analytics, and network analysis."""

import networkx as nx
from flask import Flask, jsonify

app = Flask(__name__)

EVENTS = [
    {
        "id": 1,
        "title": "Python Study Jam",
        "category": "Academic",
        "organizer": "Data Club",
        "attendance": 45,
    },
    {
        "id": 2,
        "title": "AI Ethics Panel",
        "category": "Academic",
        "organizer": "AI Club",
        "attendance": 80,
    },
    {
        "id": 3,
        "title": "Campus Cleanup",
        "category": "Service",
        "organizer": "Green Team",
        "attendance": 30,
    },
    {
        "id": 4,
        "title": "Hack Night",
        "category": "Technology",
        "organizer": "Computing Society",
        "attendance": 65,
    },
    {
        "id": 5,
        "title": "Food Drive",
        "category": "Service",
        "organizer": "Community Club",
        "attendance": 55,
    },
    {
        "id": 6,
        "title": "Career Mixer",
        "category": "Career",
        "organizer": "Data Club",
        "attendance": 100,
    },
    {
        "id": 7,
        "title": "Intro to Networks",
        "category": "Academic",
        "organizer": "Computing Society",
        "attendance": 40,
    },
    {
        "id": 8,
        "title": "Resume Workshop",
        "category": "Career",
        "organizer": "AI Club",
        "attendance": 50,
    },
]

COLLABORATIONS = [
    ("Data Club", "AI Club"),
    ("Data Club", "Computing Society"),
    ("AI Club", "Computing Society"),
    ("Green Team", "Community Club"),
    ("Community Club", "Data Club"),
    ("Computing Society", "Green Team"),
]


def get_event_by_id(event_id):
    """Return the matching event, or None if the ID does not exist."""
    for event in EVENTS:
        if event["id"] == event_id:
            return event
    return None


def filter_events_by_category(category):
    """Return events matching the category, ignoring capitalization."""
    res = []
    for event in EVENTS:
        if category.lower() == event["category"].lower():
            res.append(event)

    return res


def average_attendance():
    """Return the average attendance across all events."""
    total = 0
    for event in EVENTS:
        total += event["attendance"]

    return total / len(EVENTS)


def map_categories(events):
    """Emit one category and count pair for each event."""
    return [(event["category"], 1) for event in events]


def reduce_categories(mapped_pairs):
    """Group counts by category, then reduce each group to its total."""
    grouped_counts = {}
    for category, count in mapped_pairs:
        grouped_counts.setdefault(category, []).append(count)

    category_counts = {}
    for category, counts in grouped_counts.items():
        category_counts[category] = sum(counts)
    return category_counts


def analyze_collaborations():
    """Return organizer degree centralities and all organizers tied for highest."""
    graph = nx.Graph()
    graph.add_nodes_from(event["organizer"] for event in EVENTS)
    graph.add_edges_from(COLLABORATIONS)
    centralities = nx.degree_centrality(graph)
    highest_value = max(centralities.values())
    highest_organizers = [
        organizer
        for organizer, value in centralities.items()
        if value == highest_value
    ]
    return centralities, highest_organizers


@app.route("/", methods=["GET"])
def index():
    """Identify the API and list its available endpoints."""
    return jsonify({
        "name": "Campus Events API",
        "endpoints": [
            "/",
            "/events",
            "/events/<event_id>",
            "/events/category/<category>",
            "/analytics/categories",
        ],
    })


@app.route("/events", methods=["GET"])
def list_events():
    """Return all campus events as JSON."""
    return jsonify(EVENTS)


@app.route("/events/<int:event_id>", methods=["GET"])
def event_detail(event_id):
    """Return one event, or a JSON error with status code 404."""
    event = get_event_by_id(event_id)
    if event is None:
        return jsonify({"error": "Event not found"}), 404
    return jsonify(event)


@app.route("/events/category/<category>", methods=["GET"])
def events_by_category(category):
    """Return events in the requested category, ignoring capitalization."""
    return jsonify(filter_events_by_category(category))


@app.route("/analytics/categories", methods=["GET"])
def category_analytics():
    """Return event counts using the MapReduce category helpers."""
    return jsonify(reduce_categories(map_categories(EVENTS)))


if __name__ == "__main__":
    organizer_centralities, top_organizers = analyze_collaborations()
    print("Organizer degree centrality:")
    for organizer_name, centrality in organizer_centralities.items():
        print(f"{organizer_name}: {centrality:.2f}")
    print("Highest degree centrality: " + ", ".join(top_organizers))
    app.run()
