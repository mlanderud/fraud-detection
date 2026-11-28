from risk_rules import label_risk, score_transaction


def test_label_risk_thresholds():
    assert label_risk(10) == "low"
    assert label_risk(35) == "medium"
    assert label_risk(75) == "high"


def test_large_amount_adds_risk():
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 1200,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    assert score_transaction(tx) >= 25


def _baseline_tx(**overrides):
    """A low-risk domestic transaction; override one field to test a single rule."""
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 50,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    tx.update(overrides)
    return tx


def test_high_risk_device_adds_risk():
    assert score_transaction(_baseline_tx(device_risk_score=85)) == 25
    assert score_transaction(_baseline_tx(device_risk_score=65)) == 25
    assert score_transaction(_baseline_tx(device_risk_score=64)) == 10
    assert score_transaction(_baseline_tx(device_risk_score=50)) == 10


def test_international_adds_risk():
    assert score_transaction(_baseline_tx(is_international=1)) == 15


def test_high_velocity_adds_risk():
    assert score_transaction(_baseline_tx(velocity_24h=8)) == 20
    assert score_transaction(_baseline_tx(velocity_24h=4)) == 5


def test_prior_chargebacks_add_risk():
    assert score_transaction(_baseline_tx(prior_chargebacks=3)) == 20
    assert score_transaction(_baseline_tx(prior_chargebacks=1)) == 5


def test_all_red_flags_score_high():
    tx = _baseline_tx(
        device_risk_score=81,
        is_international=1,
        amount_usd=1250,
        velocity_24h=6,
        failed_logins_24h=5,
        prior_chargebacks=0,
    )
    assert label_risk(score_transaction(tx)) == "high"
