"""Typed shipment decisions with an OpenAI-compatible streaming adapter."""

from dataclasses import dataclass
import os
from typing import Iterable, Iterator, Protocol

from openai import OpenAI


@dataclass(frozen=True)
class ShipmentEvent:
    shipment_id: str
    status: str
    location: str


@dataclass(frozen=True)
class ProofOfDelivery:
    shipment_id: str
    filename: str
    verified: bool


@dataclass(frozen=True)
class ShipmentDecision:
    shipment_id: str
    state: str
    message: str


def decide_shipment(event: ShipmentEvent, proof: ProofOfDelivery | None) -> ShipmentDecision:
    """Turn observed delivery facts into the state shown by the logistics UI."""
    if event.status == "delivered" and proof is not None and proof.verified:
        return ShipmentDecision(event.shipment_id, "complete", f"Delivered in {event.location}; POD verified.")
    if event.status == "delivered":
        return ShipmentDecision(event.shipment_id, "exception", "Delivery reported without verified proof.")
    return ShipmentDecision(event.shipment_id, "in_transit", f"Shipment is {event.status} near {event.location}.")


class TextChunk(Protocol):
    text: str | None


def stream_agent_summary(event: ShipmentEvent, decision: ShipmentDecision) -> Iterator[str]:
    """Yield model text for a UI; the caller can render each piece immediately."""
    client = OpenAI(
        base_url="https://api.infrai.cc/v1",
        api_key=os.environ["INFRAI_API_KEY"],
    )
    stream = client.chat.completions.create(
        model="auto",
        messages=[
            {"role": "system", "content": "Summarize one logistics shipment for an operations UI."},
            {"role": "user", "content": f"Shipment {event.shipment_id}: {decision.state}. {decision.message}"},
        ],
        stream=True,
    )
    for chunk in stream:
        if not chunk.choices:
            continue
        text = chunk.choices[0].delta.content
        if text:
            yield text


def render_local_stream(chunks: Iterable[str]) -> str:
    """Small UI sink used by the runnable example and the focused test."""
    rendered = "".join(chunks)
    print(rendered)
    return rendered
