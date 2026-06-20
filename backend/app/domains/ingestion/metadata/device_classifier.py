from __future__ import annotations

import re


class DeviceClassifier:
    categories = {
        "printer": ("printer", "toner", "cartridge", "paper tray"),
        "hvac": ("thermostat", "compressor", "air conditioner", "heat pump"),
        "medical_device": ("patient", "sterile", "diagnostic", "clinical"),
        "industrial": ("motor", "valve", "plc", "pump", "torque"),
        "consumer_electronics": ("remote", "battery", "bluetooth", "display"),
    }

    def classify_category(self, text: str) -> str:
        lowered = text.lower()
        scores = {
            category: sum(1 for keyword in keywords if keyword in lowered)
            for category, keywords in self.categories.items()
        }
        best = max(scores, key=scores.get)
        return best if scores[best] > 0 else "general_device"

    def extract_model(self, text: str) -> str | None:
        match = re.search(r"\b(?:model|type)\s*[:#]?\s*([A-Z0-9][A-Z0-9._-]{2,30})\b", text, re.I)
        return match.group(1) if match else None

    def extract_brand(self, metadata: dict, text: str) -> str | None:
        title = str(metadata.get("title") or "")
        candidates = [title, text[:500]]
        for candidate in candidates:
            match = re.search(r"\b(?:brand|manufacturer)\s*[:#]?\s*([A-Z][A-Za-z0-9 &.-]{2,40})", candidate, re.I)
            if match:
                return match.group(1).strip()
        return None

