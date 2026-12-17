import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from data_prep import load_data, kpi_summary

def test_load_data():
    df = load_data()
    assert not df.empty
    assert "Total_Amount" in df.columns

def test_kpi_summary():
    df = load_data()
    kpis = kpi_summary(df)
    assert kpis["total_revenue"] > 0
    assert kpis["total_orders"] > 0