from app import score_category, score_from_ndvi
def test_normalization_and_clamping():
    assert score_from_ndvi(-1) == 0 and score_from_ndvi(1) == 100 and score_from_ndvi(0) == 50
    assert score_from_ndvi(3) == 100 and score_from_ndvi(-3) == 0
def test_score_categories():
    assert score_category(20)["key"] == "bare"
    assert score_category(21)["key"] == "early"
    assert score_category(45)["key"] == "early"
    assert score_category(46)["key"] == "healthy"
