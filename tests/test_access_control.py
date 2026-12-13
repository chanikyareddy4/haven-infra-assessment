"""
Write tests here proving:
  1. A PropertyManager scoped to la-001 (pm-001) is DENIED access to la-002's tenant's
     screening report (rep-002).
  2. The same PropertyManager (pm-001) IS allowed access to their own account's screening
     report (rep-001).

Use the `property_managers`, `properties`, `tenants`, and `screening_reports` fixtures from
conftest.py — don't re-invent the seed data here.
"""
from app.access_control import can_access_screening_report
from app.models import ScreeningReport


def _by_id(items, item_id):
    return next(item for item in items if item.id == item_id)


def test_property_manager_denied_other_landlord_report(
    property_managers, properties, tenants, screening_reports
):
    pm_001 = _by_id(property_managers, "pm-001")
    rep_002 = _by_id(screening_reports, "rep-002")

    assert (
        can_access_screening_report(
            pm_001, rep_002, properties=properties, tenants=tenants
        )
        is False
    )


def test_property_manager_allowed_own_landlord_reports(
    property_managers, properties, tenants, screening_reports
):
    pm_001 = _by_id(property_managers, "pm-001")
    rep_001 = _by_id(screening_reports, "rep-001")
    rep_003 = _by_id(screening_reports, "rep-003")

    assert (
        can_access_screening_report(
            pm_001, rep_001, properties=properties, tenants=tenants
        )
        is True
    )
    assert (
        can_access_screening_report(
            pm_001, rep_003, properties=properties, tenants=tenants
        )
        is True
    )


def test_fails_closed_when_tenant_or_property_missing(
    property_managers, properties, tenants
):
    pm_001 = _by_id(property_managers, "pm-001")
    orphan_report = ScreeningReport(
        id="rep-999", tenant_id="ten-missing", ssn_last4="0000", credit_score=700
    )

    assert (
        can_access_screening_report(
            pm_001, orphan_report, properties=properties, tenants=tenants
        )
        is False
    )
    assert (
        can_access_screening_report(
            pm_001, orphan_report, properties=[], tenants=tenants
        )
        is False
    )
