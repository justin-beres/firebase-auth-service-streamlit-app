import pytest

from consumer_config import ConsumerConfiguration, ConsumerConfigurationError, load_consumer_configuration


def valid_mapping(**overrides):
    values = {
        "FIREBASE_API_KEY": "synthetic-api-key",
        "AUTHORIZED_FIREBASE_UIDS": ["synthetic-uid"],
    }
    values.update(overrides)
    return values


def test_valid_configuration_is_accepted_and_timeout_defaults_to_900():
    config = load_consumer_configuration(valid_mapping())
    assert config == ConsumerConfiguration(
        firebase_api_key="synthetic-api-key",
        authorized_uids=frozenset({"synthetic-uid"}),
        session_timeout_seconds=900,
    )
    assert "synthetic-api-key" not in repr(config)


@pytest.mark.parametrize("api_key", [None, "", "  ", 42])
def test_missing_empty_or_invalid_api_key_is_rejected(api_key):
    with pytest.raises(ConsumerConfigurationError) as exc_info:
        load_consumer_configuration(valid_mapping(FIREBASE_API_KEY=api_key))
    assert "synthetic-api-key" not in str(exc_info.value)


@pytest.mark.parametrize(
    "allowlist",
    [None, [], (), "synthetic-uid", [""], [" uid"], ["uid "], [1], [["uid"]]],
)
def test_missing_empty_or_invalid_allowlist_is_rejected(allowlist):
    with pytest.raises(ConsumerConfigurationError):
        load_consumer_configuration(valid_mapping(AUTHORIZED_FIREBASE_UIDS=allowlist))


@pytest.mark.parametrize("timeout", [0, -1, 86401, True, False, 1.5, "900", None])
def test_invalid_timeout_is_rejected(timeout):
    with pytest.raises(ConsumerConfigurationError):
        load_consumer_configuration(valid_mapping(SESSION_TIMEOUT_SECONDS=timeout))


def test_positive_bounded_integer_timeout_is_accepted():
    assert load_consumer_configuration(valid_mapping(SESSION_TIMEOUT_SECONDS=15)).session_timeout_seconds == 15


def test_missing_required_consumer_settings_fail_closed():
    with pytest.raises(ConsumerConfigurationError):
        load_consumer_configuration({"FIREBASE_API_KEY": "synthetic-api-key"})


def test_missing_api_key_is_rejected():
    with pytest.raises(ConsumerConfigurationError):
        load_consumer_configuration({"AUTHORIZED_FIREBASE_UIDS": ["synthetic-uid"]})


def test_configuration_provider_errors_are_sanitized():
    class BrokenProvider(dict):
        def __getitem__(self, key):
            raise RuntimeError("synthetic-private-value")

    with pytest.raises(ConsumerConfigurationError) as exc_info:
        load_consumer_configuration(BrokenProvider())
    assert "synthetic-private-value" not in str(exc_info.value)
