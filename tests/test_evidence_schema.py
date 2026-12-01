
from datetime import date

import pytest
from pydantic import ValidationError

from app.schemas.evidence import (
    DataStatus,
    EvidenceRecord,
    ValidationStatus,
)


def test_valid_evidence_record():
    record = EvidenceRecord(
        module="groundwater",
        source_name="Sentinel-1",
        product_name="SLC",
        spatial_resolution_m=10,
        data_status=DataStatus.PLANNED,
    )

    assert record.module == "groundwater"
    assert record.source_name == "Sentinel-1"
    assert record.data_status == DataStatus.PLANNED
    assert record.validation_status == ValidationStatus.EXPLORATORY
    assert record.confidence_score is None


def test_confidence_score_must_be_between_zero_and_one():
    with pytest.raises(ValidationError):
        EvidenceRecord(
            module="groundwater",
            source_name="Sentinel-1",
            confidence_score=1.5,
        )


def test_spatial_resolution_must_be_positive():
    with pytest.raises(ValidationError):
        EvidenceRecord(
            module="groundwater",
            source_name="Sentinel-1",
            spatial_resolution_m=0,
        )


def test_unknown_fields_are_rejected():
    with pytest.raises(ValidationError):
        EvidenceRecord(
            module="groundwater",
            source_name="Sentinel-1",
            invented_field="not allowed",
        )


def test_default_lists_are_independent():
    first = EvidenceRecord(
        module="groundwater",
        source_name="Sentinel-1",
    )

    second = EvidenceRecord(
        module="agriculture",
        source_name="Sentinel-2",
    )

    first.limitations.append("Cloud contamination")

    assert second.limitations == []


def test_period_end_cannot_precede_period_start():
    with pytest.raises(ValidationError):
        EvidenceRecord(
            module="groundwater",
            source_name="Sentinel-1",
            period_start=date(2025, 6, 1),
            period_end=date(2025, 5, 1),
        )


def test_period_with_valid_dates_is_accepted():
    record = EvidenceRecord(
        module="groundwater",
        source_name="Sentinel-1",
        period_start=date(2025, 5, 1),
        period_end=date(2025, 6, 1),
    )

    assert record.period_start == date(2025, 5, 1)
    assert record.period_end == date(2025, 6, 1)


def test_confidence_requires_documented_basis():
    with pytest.raises(ValidationError):
        EvidenceRecord(
            module="groundwater",
            source_name="Sentinel-1",
            confidence_score=0.85,
        )


def test_confidence_basis_cannot_be_empty():
    with pytest.raises(ValidationError):
        EvidenceRecord(
            module="groundwater",
            source_name="Sentinel-1",
            confidence_score=0.85,
            confidence_basis="   ",
        )


def test_confidence_with_documented_basis_is_accepted():
    record = EvidenceRecord(
        module="groundwater",
        source_name="Sentinel-1",
        confidence_score=0.85,
        confidence_basis=(
            "Illustrative score based on documented "
            "input completeness and quality checks."
        ),
    )

    assert record.confidence_score == 0.85
    assert record.confidence_basis is not None
