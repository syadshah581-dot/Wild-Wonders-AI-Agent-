import json
import urllib.parse
import urllib.request
from datetime import datetime, timezone

PROJECT_NAME = "Wild Wonders AI Agent"

TOPICS = [
    "deep sea animals",
    "rare wild animals",
    "ocean mysteries",
    "strange animal abilities",
    "unusual marine creatures"
]

def search_wikipedia(topic):
    query = urllib.parse.quote(topic)
    url = (
        "https://en.wikipedia.org/w/api.php"
        "?action=query&generator=search"
        "&gsrsearch=" + query +
        "&gsrlimit=3&prop=extracts"
        "&exintro=1&explaintext=1"
        "&format=json"
    )

    request = urllib.request.Request(
        url,
        headers={"User-Agent": "WildWondersAI/1.0"}
    )

    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))

def main():
    topic = TOPICS[0]
    data = search_wikipedia(topic)

    pages = data.get("query", {}).get("pages", {})
    report = [
        f"# {PROJECT_NAME}",
        f"Date: {datetime.now(timezone.utc).date()}",
        f"Research topic: {topic}",
        "",
        "## Research findings",
        ""
    ]

    for page in pages.values():
        report.append("### " + page.get("title", "Untitled"))
        report.append(page.get("extract", "No information found."))
        report.append("")

    with open("research_report.md", "w", encoding="utf-8") as file:
        file.write("\n".join(report))

    print("Research report created successfully!")

if __name__ == "__main__":
    main()
