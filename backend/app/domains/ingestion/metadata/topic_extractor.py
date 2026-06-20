from __future__ import annotations


class TopicExtractor:
    topic_keywords = {
        "maintenance_topics": ("clean", "replace", "service", "filter", "inspect", "lubricate"),
        "troubleshooting_topics": ("problem", "cause", "solution", "symptom", "reset", "failure"),
        "installation_topics": ("install", "mount", "connect", "wire", "assembly", "setup"),
        "warning_labels": ("warning", "danger", "caution", "notice", "do not"),
    }

    def extract(self, text: str) -> dict[str, list[str]]:
        lowered = text.lower()
        return {
            field: sorted({keyword for keyword in keywords if keyword in lowered})
            for field, keywords in self.topic_keywords.items()
        }

