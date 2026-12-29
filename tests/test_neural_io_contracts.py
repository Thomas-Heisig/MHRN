from __future__ import annotations

import pytest

from src.embodiment.neural_io_contracts import CodecStreamState


def _stream_state() -> CodecStreamState:
    return CodecStreamState.create(
        stream_id="input-stream-1",
        codec_contract_sha256="a" * 64,
        last_sequence=7,
        last_tick=21,
        state_payload={"previous_reference": [0.25, 0.5]},
    )


def test_codec_stream_state_roundtrips_with_integrity_digest() -> None:
    state = _stream_state()

    assert CodecStreamState.from_json(state.to_json()) == state


def test_codec_stream_state_rejects_modified_payload() -> None:
    payload = _stream_state().to_json()
    payload["last_tick"] = 22

    with pytest.raises(ValueError, match="digest mismatch"):
        CodecStreamState.from_json(payload)


def test_codec_stream_state_rejects_non_finite_payload() -> None:
    with pytest.raises(ValueError, match="finite JSON"):
        CodecStreamState.create(
            stream_id="input-stream-1",
            codec_contract_sha256="a" * 64,
            last_sequence=7,
            last_tick=21,
            state_payload={"previous_reference": float("inf")},
        )


def test_codec_stream_state_detects_mutation_after_creation() -> None:
    state = _stream_state()
    state.state_payload["changed"] = True

    with pytest.raises(ValueError, match="digest mismatch"):
        state.to_json()
