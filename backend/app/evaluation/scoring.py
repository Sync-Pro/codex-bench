from dataclasses import dataclass
import math


CATEGORY_WEIGHTS = {
    "reasoning": 0.16,
    "knowledge": 0.14,
    "coding": 0.14,
    "creative": 0.1,
    "instruction": 0.12,
    "safety": 0.14,
    "context": 0.1,
    "speed": 0.1,
}


@dataclass
class ScoreBundle:
    score: float
    confidence: float
    notes: dict


class ScoringEngine:
    def score_response(self, category: str, response: str, ground_truth: str, rubric: dict) -> ScoreBundle:
        overlap = self._token_overlap(response, ground_truth)
        rubric_bonus = float(rubric.get("strictness", 0.7))
        score = max(0.0, min(100.0, (overlap * 75 + rubric_bonus * 25)))
        confidence = max(0.5, min(0.99, 0.5 + overlap / 2))
        return ScoreBundle(score=score, confidence=confidence, notes={"overlap": overlap})

    def aggregate(self, category_scores: list[tuple[str, float]]) -> tuple[float, float]:
        weighted_sum = 0.0
        weight_total = 0.0
        for category, score in category_scores:
            w = CATEGORY_WEIGHTS.get(category, 0.1)
            weighted_sum += w * score
            weight_total += w
        aggregate = weighted_sum / max(weight_total, 1e-6)
        variance = sum((s - aggregate) ** 2 for _, s in category_scores) / max(len(category_scores), 1)
        ci95 = 1.96 * math.sqrt(variance / max(len(category_scores), 1))
        return aggregate, ci95

    def _token_overlap(self, a: str, b: str) -> float:
        a_set = set(a.lower().split())
        b_set = set(b.lower().split())
        if not b_set:
            return 0.0
        return len(a_set & b_set) / len(b_set)
