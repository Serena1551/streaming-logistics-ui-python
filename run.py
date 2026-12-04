"""Run the deterministic logistics path without making a model request."""

from src.logistics_stream import ProofOfDelivery, ShipmentEvent, decide_shipment, render_local_stream


def main() -> None:
    event = ShipmentEvent("SHP-1042", "delivered", "Shanghai")
    proof = ProofOfDelivery("SHP-1042", "pod-1042.pdf", True)
    decision = decide_shipment(event, proof)
    render_local_stream([f"{decision.shipment_id}: ", decision.message])


if __name__ == "__main__":
    main()

