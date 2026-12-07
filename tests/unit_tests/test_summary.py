"""Tests for the summary that's generated."""

import pytest

from gh_profiler.utils import summary_utils
from gh_profiler.utils.profile_data import profile_data as pdata
from reference_files import reference_summaries


def test_summary():
    """Test the overall summary output.

    DEV: Consider processing the profile data, instead of setting it?
         Maybe that's an integration test?
         Maybe unit test the processing function?
    """
    summary = summary_utils._get_summary()
    assert summary.strip() == reference_summaries.full_summary


def test_summary_empty_profile(empty_profile_info):
    """Test summary for user with an empty profile."""
    summary = summary_utils._get_summary()

    assert "🔴 Significant concerns found with user's profile." in summary
    assert "🔴 No profile information provided." in summary


def test_no_issue_activity():
    """Test output when there's no recent issue activity."""
    pdata.new_issue_count = 0
    summary = summary_utils._get_summary()

    assert "🟢 No new issues opened in the last 21 days." in summary
    assert "issues closed as NOT_PLANNED." not in summary
    assert "issues opened with the same title:" not in summary


@pytest.mark.parametrize(("count", "noun"), [(1, "issue"), (2, "issues")])
def test_issue_summary_inflects_counted_issues(monkeypatch, count, noun):
    monkeypatch.setattr(pdata, "new_issue_count", count)
    monkeypatch.setattr(pdata, "issues_not_planned", count)

    summary = summary_utils._get_summary()

    assert f"{count} new {noun} opened in the last 21 days." in summary
    assert f"{count} external {noun} closed as NOT_PLANNED." in summary


def test_pr_summary_uses_singular_for_one_external_pr(monkeypatch):
    monkeypatch.setattr(pdata, "opened_count", 2)
    monkeypatch.setattr(pdata, "opened_count_external", 1)
    monkeypatch.setattr(pdata, "merged_count_external", 0)
    monkeypatch.setattr(pdata, "closed_count_external", 1)

    summary = summary_utils._get_summary()

    assert "2 PRs opened in the last 21 days." in summary
    assert "1 of 1 external PR closed without merging in the last 21 days." in summary


def test_summary_orgs():
    """Test that a user's orgs shows up in the summary."""
    pdata.orgs = ["org_1", "org_2", "org_3"]
    summary = summary_utils._get_summary()

    assert "Orgs: org_1, org_2, org_3" in summary


def test_redact():
    """Test output when pdata.redact is True."""
    pdata.redact = True
    summary = summary_utils._get_summary()

    assert "ehmatthes" not in summary
    assert summary.count("<redacted") == 6

def test_full_concise_header_lines():
    """The full summary should include the same header lines as concise."""
    summary_full = summary_utils._get_summary()
    assert "No concerns found with user's profile." in summary_full
    assert "No concerns found with recent PR activity." in summary_full
    assert "No concerns found with recent issue activity." in summary_full

    pdata.concise = True
    summary_concise = summary_utils._get_summary()
    assert "No concerns found with user's profile." in summary_concise
    assert "No concerns found with recent PR activity." in summary_concise
    assert "No concerns found with recent issue activity." in summary_concise

def test_concise():
    """Test output with pdata.concise set to True."""
    pdata.concise = True
    summary = summary_utils._get_summary()

    assert "No concerns found with user's profile." in summary
    assert "Account age:" not in summary
