"""The verification script copies a few payout settings from src.config instead of
importing them, so that it can run without the env vars src.config needs.
These tests fail if the two copies drift apart (see issue #630)."""

import pytest

from src.config import Network, PaymentConfig
from src.verification import compare_output_files as verify

DUMMY_SAFE = "0x0000000000000000000000000000000000000000"


@pytest.fixture(autouse=True)
def safe_env(monkeypatch):
    """PaymentConfig reads the payout safe addresses from the environment."""
    monkeypatch.setenv("PAYOUTS_SAFE_ADDRESS", DUMMY_SAFE)
    monkeypatch.setenv("PAYOUTS_SAFE_ADDRESS_MAINNET", DUMMY_SAFE)


def test_networks_match():
    assert set(verify.NETWORKS) == {network.value for network in Network}
    assert set(verify.WRAPPED_NATIVE_TOKEN_ADDRESSES) == set(verify.NETWORKS)


def test_cow_token_matches():
    # COW rewards are paid from the mainnet safe; other networks use a dummy address.
    config = PaymentConfig.from_network(Network.MAINNET)
    assert verify.COW_TOKEN_ADDRESS == str(config.cow_token_address).lower()


@pytest.mark.parametrize("network", [network.value for network in Network])
def test_payment_settings_match(network):
    config = PaymentConfig.from_network(Network(network))

    assert (
        verify.WRAPPED_NATIVE_TOKEN_ADDRESSES[network]
        == config.wrapped_native_token_address.lower()
    )
    # src.config keeps raw token units (18 decimals), the script keeps whole tokens.
    assert verify.MIN_COW_TRANSFER == config.min_cow_transfer / 10**18
    assert verify.MIN_NATIVE_TRANSFER == config.min_native_token_transfer / 10**18
