from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.logistics_stream import ProofOfDelivery, ShipmentEvent, decide_shipment, render_local_stream


def test_verified_proof_marks_delivery_complete_and_renders_it() -> None:
    event = ShipmentEvent("SHP-1042", "delivered", "Shanghai")
    proof = ProofOfDelivery("SHP-1042", "pod-1042.pdf", True)

    decision = decide_shipment(event, proof)

    assert decision.state == "complete"
    assert render_local_stream([decision.message]) == "Delivered in Shanghai; POD verified."
