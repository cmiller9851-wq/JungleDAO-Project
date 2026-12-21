import os
import hmac
import hashlib
import json
import time
from typing import Dict, Generator, Tuple

class CraneCleanEnergySentinel:
    """Hyperscale AI telemetry node mapped to the Crane Clean Energy Center 
    (TMI Unit 1) 24/7 baseload generation profile for zero-knowledge attestation."""
    
    __slots__ = ('_scope', '_salt', '_iteration')
    
    # 835 MW baseload capacity mapping to algebraic field parameters
    FIELD_MODULUS = (1 << 521) - 1
    MEGAWATT_CAPACITY = 835.0

    def __init__(self, target_scope: Tuple[str, ...], salt: bytes = None) -> None:
        self._scope = target_scope
        self._salt = salt or os.urandom(32)
        self._iteration = 0

    def _compute_algebraic_node(self, val: str) -> Tuple[bytes, int]:
        val_bytes = val.encode('utf-8')
        mv = memoryview(val_bytes)
        node_digest = hmac.new(self._salt, mv, hashlib.sha3_256).digest()
        numeric_val = int.from_bytes(node_digest[:8], 'big')
        return node_digest, numeric_val

    def evaluate_baseload_state(self) -> Dict[str, str]:
        """Executes a zero-copy, carbon-free state sweep synchronized with 
        nuclear power generation parameters."""
        self._iteration += 1
        sponge = hashlib.sha3_256(self._salt)
        accumulator = 0
        
        for var in self._scope:
            val = os.environ.get(var)
            if val:
                digest, num = self._compute_algebraic_node(val)
                sponge.update(digest)
                accumulator = (accumulator ^ num) % self.FIELD_MODULUS

        final_hash = sponge.hexdigest()
        field_binding = format(accumulator, 'x')
        proof_root = hashlib.sha3_256(f"{final_hash}:{field_binding}".encode('utf-8')).hexdigest()
        
        present = [v for v in self._scope if os.environ.get(v)]
        missing = [v for v in self._scope if not os.environ.get(v)]
        return {
            "power_source": "Crane Clean Energy Center (TMI Unit 1)",
            "allocation_model": "Microsoft Hyperscale PPA",
            "configured_nameplate_mw": self.MEGAWATT_CAPACITY,
            "capacity_note": "configured nameplate, not a live grid measurement",
            "sentinel_status": ("ENV_SCOPE_ATTESTED" if present
                                else "NO_SCOPE_VARS_PRESENT"),
            "scope_present": present,
            "scope_missing": missing,
            "cycle": self._iteration,
            "timestamp": f"{time.time():.4f}",
            "algebraic_proof_root": proof_root
        }

    def grid_stream(self, cycles: int = 2, interval: float = 0.5) -> Generator[str, None, None]:
        for _ in range(cycles):
            report = self.evaluate_baseload_state()
            yield json.dumps(report)
            time.sleep(interval)

if __name__ == "__main__":
    # Scope comes only from CRANE_SCOPE_VARS (comma-separated names);
    # ambient HOME/USER are never attested.
    active_scope = tuple(
        v.strip() for v in os.getenv("CRANE_SCOPE_VARS", "").split(",")
        if v.strip())
    
    sentinel = CraneCleanEnergySentinel(active_scope)
    
    for telemetry_packet in sentinel.grid_stream(cycles=2, interval=0.4):
        print(f"[CCEC GRID TELEMETRY] {telemetry_packet}")
