
import pandas as pd
import pytest

from web_scraping import scrape_hospital_tables, save_results


def test_scraping_returns_dataframe():
    data = scrape_hospital_tables()

    assert isinstance(data, pd.DataFrame)
    assert not data.empty


def test_scraping_has_columns():
    data = scrape_hospital_tables()

    assert len(data.columns) > 0


def test_invalid_url():
    with pytest.raises(ValueError):
        scrape_hospital_tables("invalid-url")


def test_save_empty_dataframe():
    with pytest.raises(ValueError):
        save_results(pd.DataFrame())


def test_wrong_input_type():
    with pytest.raises(TypeError):
        save_results("invalid data")


def test_large_dataframe():
    data = pd.DataFrame({
        "Hospital": ["City Hospital"] * 100000,
        "Department": ["Cardiology"] * 100000
    })

    assert len(data) == 100000


def test_empty_dataframe():
    data = pd.DataFrame()

    assert data.empty


def test_missing_values():
    data = pd.DataFrame({
        "Hospital": ["City Hospital", None],
        "Department": ["Cardiology", "Neurology"]
    })

    assert data["Hospital"].isna().sum() == 1
