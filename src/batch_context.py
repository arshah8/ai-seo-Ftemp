"""
Context chain manager for multi-article batches (max 10).
"""

import re
from typing import Dict, List


class BatchContextManager:
    """Maintain summaries of completed articles to avoid repetition."""

    MAX_BATCH = 10

    def __init__(self):
        self.batch_summaries: List[dict] = []

    def add_completed_article(
        self, topic: str, content: str, entities: List[str]
    ) -> None:
        summary = {
            "topic": topic,
            "key_points": self._extract_key_points(content),
            "unique_angles": self._extract_unique_angles(content),
            "entities_used": entities[:15],
            "word_count": len(content.split()),
        }
        self.batch_summaries.append(summary)

    def get_context_prompt(self) -> str:
        if not self.batch_summaries:
            return ""
        context = "## Previously Written Articles in This Batch\n"
        context += "IMPORTANT: Do NOT repeat these points. Find NEW angles.\n\n"
        for i, s in enumerate(self.batch_summaries, 1):
            context += f"### Article {i}: {s['topic']}\n"
            kp = ", ".join(s["key_points"][:5]) if s["key_points"] else "N/A"
            ent = ", ".join(s["entities_used"][:10]) if s["entities_used"] else "N/A"
            context += f"- Key points covered: {kp}\n"
            context += f"- Entities used: {ent}\n\n"
        return context

    def _extract_key_points(self, content: str) -> List[str]:
        points = []
        for line in content.split("\n"):
            line = line.strip()
            if line.startswith("## ") and not line.startswith("### "):
                points.append(line[3:].strip())
            elif line.startswith("- ") and len(points) < 8:
                points.append(line[2:].strip()[:120])
        return points[:8]

    def _extract_unique_angles(self, content: str) -> List[str]:
        angles = []
        for m in re.finditer(r"^##\s+(.+)$", content, re.MULTILINE):
            angles.append(m.group(1).strip())
        return angles[:6]
