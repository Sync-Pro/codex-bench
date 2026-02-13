from backend.app.evaluation.scoring import ScoringEngine


def test_scoring_bounds():
    s = ScoringEngine()
    b = s.score_response('reasoning', 'the answer is 4', 'answer is 4', {'strictness': 0.8})
    assert 0 <= b.score <= 100
    assert 0.5 <= b.confidence <= 0.99


def test_aggregate():
    s = ScoringEngine()
    score, ci = s.aggregate([('reasoning', 80), ('knowledge', 70)])
    assert score > 0
    assert ci >= 0
