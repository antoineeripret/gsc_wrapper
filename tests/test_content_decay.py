"""
Tests for Report.find_content_decay (no API call).
"""
import pandas as pd
from gscwrapper.query import Report


def build_report(rows, type='page'):
    """
    Returns a Report built from (element, date, clicks) rows, without any service.
    """
    df = pd.DataFrame(rows, columns=[type, 'date', 'clicks'])
    return Report(df, 'sc-domain:example.com')


def test_period_max_is_computed_per_element():
    """Test that period_max is the peak period of each element, not the one of the biggest element."""
    report = build_report([
        # /a peaks in January, /b peaks in February with a smaller volume
        ('/a', '2024-01-01', 1000), ('/a', '2024-02-01', 600), ('/a', '2024-03-31', 100),
        ('/b', '2024-01-01', 200), ('/b', '2024-02-01', 500), ('/b', '2024-03-31', 50),
    ])

    result = (
        report
        .find_content_decay(threshold_metric=100, threshold_decay=0.1, type='page', period='month')
        .set_index('page')
    )

    assert result['period_max'].to_dict() == {'/a': '2024-01', '/b': '2024-02'}
    assert result['metric_max'].to_dict() == {'/a': 1000, '/b': 500}


def test_period_max_per_element_with_weeks_and_queries():
    """Test the same behaviour with type='query' and period='week'."""
    report = build_report([
        # 2024-01-01 is a Monday and 2024-01-21 a Sunday: the data only covers complete weeks
        ('foo', '2024-01-01', 50), ('foo', '2024-01-08', 300), ('foo', '2024-01-21', 20),
        ('bar', '2024-01-01', 900), ('bar', '2024-01-08', 400), ('bar', '2024-01-21', 100),
    ], type='query')

    result = (
        report
        .find_content_decay(threshold_metric=100, threshold_decay=0.1, type='query', period='week')
        .set_index('query')
    )

    assert result['period_max'].to_dict() == {'foo': '2024-01', 'bar': '2024-00'}
    assert result['metric_max'].to_dict() == {'foo': 300, 'bar': 900}


def test_period_max_keeps_first_period_on_ties():
    """Test that the earliest period is kept when an element reaches its maximum several times."""
    report = build_report([
        ('/a', '2024-01-01', 500), ('/a', '2024-02-01', 500), ('/a', '2024-03-31', 100),
    ])

    result = report.find_content_decay(threshold_metric=100, threshold_decay=0.1, type='page', period='month')

    assert result['period_max'].tolist() == ['2024-01']
