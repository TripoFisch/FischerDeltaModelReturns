from fdmr_runner.forecast import extend


def test_missing_start_of_forecast_holds_current_release_not_future_peak():
    values, end = extend([100.0], [None, None, 200.0, 300.0, None], 0, 5, 0)
    assert values == [100.0, 100.0, 200.0, 300.0, 300.0]
    assert end == 3
