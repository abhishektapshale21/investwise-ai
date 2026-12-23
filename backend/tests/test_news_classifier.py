# pyrefly: ignore [missing-import]
import pytest
from app.services.market_intelligence.news_classifier import (
    classify_category,
    classify_sector,
    extract_related_instruments,
    calculate_importance_score,
    CATEGORIES,
    SECTORS,
)


def test_categories_and_sectors_defined():
    assert "RBI" in CATEGORIES
    assert "Inflation" in CATEGORIES
    assert "Banking" in SECTORS
    assert "IT" in SECTORS
    assert "Pharma" in SECTORS


def test_classify_category():
    assert classify_category("RBI MPC Keeps Repo Rate Unchanged", "Monetary policy committee meeting held") == "RBI"
    assert classify_category("CPI Inflation Drops to 4.8%", "Consumer price index eases") == "Inflation"
    assert classify_category("SEBI Issues New Disclosure Norms", "Securities regulator circular") == "Regulatory"
    assert classify_category("Gold Rallies Past 71000", "Yellow metal bullion price surges") == "Commodities"
    assert classify_category("10-Year Benchmark Bond Yield Softens", "Sovereign debt yield falls") == "Bonds"
    assert classify_category("SIP Monthly Inflows Hit Record High", "Mutual fund asset managers report inflows") == "Mutual Funds"
    assert classify_category("Nifty 50 Closes Near Record Highs", "Equities rally across Dalal Street") == "Market"


def test_classify_sector():
    assert classify_sector("Banking Sector Net NPAs Fall", "HDFC and ICICI report credit growth") == "Banking"
    assert classify_sector("IT Sector Deals Pick Up Pace", "TCS and Infosys sign cloud migration contracts") == "IT"
    assert classify_sector("Pharma Exports Surge on USFDA Clearances", "Sun Pharma and Dr Reddy drug sales rise") == "Pharma"
    assert classify_sector("Auto Manufacturers Report SUV Demand", "Maruti and Tata Motors dispatch numbers") == "Auto"
    assert classify_sector("Power Grid Renewable Capex Accelerates", "Solar and green energy projects expand") == "Energy"


def test_extract_related_instruments():
    instruments = extract_related_instruments("Bank Nifty Rallies While Gold Hits Peak", "Investors buy gold etf and banking stocks")
    assert "Bank Nifty" in instruments or "Gold" in instruments


def test_calculate_importance_score():
    score_rbi, level_rbi = calculate_importance_score(
        headline="RBI MPC Keeps Repo Rate Unchanged at 6.50%",
        summary="Governor announced key interest rate decision affecting all banks and borrowers",
        source="Reserve Bank of India",
        category="RBI",
        related_instruments=["10Y G-Sec", "Bank Nifty", "Nifty 50"],
    )
    assert score_rbi >= 61
    assert level_rbi in ("High", "Critical")

    score_minor, level_minor = calculate_importance_score(
        headline="Local bakery opens new retail franchise outlet",
        summary="Minor commercial expansion in south suburb",
        source="Local Community Blog",
        category="Company",
        related_instruments=[],
    )
    assert score_minor <= 60
