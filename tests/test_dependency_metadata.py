"""Regression tests for the published runtime dependency contract."""

from __future__ import annotations

import importlib.metadata
import tomllib
from pathlib import Path

import pytest
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name


ROOT = Path(__file__).resolve().parents[1]
EXPECTED_DEPENDENCIES = {
    "streamlit": "<2.0,>=1.66.1",
    "requests": "<3,>=2.31",
    "python-dotenv": "<2,>=1.0",
    "pillow": ">=13.0.0",
}


def _source_project() -> dict[str, object]:
    with (ROOT / "pyproject.toml").open("rb") as project_file:
        return tomllib.load(project_file)["project"]


def _requirement_map(requirements: list[str]) -> dict[str, Requirement]:
    parsed = [Requirement(requirement) for requirement in requirements]
    return {canonicalize_name(item.name): item for item in parsed}


def test_source_distribution_identity_python_and_runtime_dependencies() -> None:
    project = _source_project()

    assert project["name"] == "auth-firebase"
    assert project["version"] == "0.1.0"
    assert project["requires-python"] == ">=3.12"

    requirements = _requirement_map(project["dependencies"])
    assert set(requirements) == set(EXPECTED_DEPENDENCIES)
    assert {
        name: str(requirement.specifier)
        for name, requirement in requirements.items()
    } == EXPECTED_DEPENDENCIES


@pytest.mark.parametrize("version", ["1.66.1", "1.68.0"])
def test_streamlit_requirement_accepts_approved_candidate_versions(
    version: str,
) -> None:
    requirement = _requirement_map(_source_project()["dependencies"])["streamlit"]
    assert requirement.specifier.contains(version)


@pytest.mark.parametrize("version", ["1.56.0", "1.66.0", "2.0.0"])
def test_streamlit_requirement_rejects_unsupported_versions(version: str) -> None:
    requirement = _requirement_map(_source_project()["dependencies"])["streamlit"]
    assert not requirement.specifier.contains(version)


def test_pillow_requirement_accepts_security_floor() -> None:
    requirement = _requirement_map(_source_project()["dependencies"])["pillow"]
    assert requirement.specifier.contains("13.0.0")


def test_pillow_requirement_rejects_previously_affected_version() -> None:
    requirement = _requirement_map(_source_project()["dependencies"])["pillow"]
    assert not requirement.specifier.contains("12.3.0")


def test_pillow_requirement_has_no_unapproved_upper_bound() -> None:
    requirement = _requirement_map(_source_project()["dependencies"])["pillow"]
    assert all(spec.operator not in {"<", "<="} for spec in requirement.specifier)


def test_existing_requests_and_python_dotenv_constraints_are_unchanged() -> None:
    requirements = _requirement_map(_source_project()["dependencies"])
    assert str(requirements["requests"].specifier) == "<3,>=2.31"
    assert str(requirements["python-dotenv"].specifier) == "<2,>=1.0"


def test_installed_distribution_metadata_matches_source_contract() -> None:
    project = _source_project()
    distribution = importlib.metadata.distribution("auth-firebase")

    assert distribution.metadata["Name"] == project["name"]
    assert distribution.version == project["version"]
    assert distribution.metadata["Requires-Python"] == project["requires-python"]

    installed_runtime_requirements = [
        raw_requirement
        for raw_requirement in distribution.requires or []
        if Requirement(raw_requirement).marker is None
    ]
    installed_requirements = _requirement_map(installed_runtime_requirements)
    source_requirements = _requirement_map(project["dependencies"])
    assert set(installed_requirements) == set(source_requirements)
    assert {
        name: str(requirement.specifier)
        for name, requirement in installed_requirements.items()
    } == {
        name: str(requirement.specifier)
        for name, requirement in source_requirements.items()
    }
