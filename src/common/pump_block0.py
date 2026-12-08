from dataclasses import dataclass
from solders.pubkey import Pubkey

@dataclass(frozen=True)
class PumpBlock0Fee:
    """Caller-maintained Global rate and intended execution slot; no hot-path RPC.

    Also supply the curve creation slot and immutable exempt creator. Missing
    context or a zero creation slot retains legacy zero tax, not proof of exemption.
    """
    block0_tax_bps: int
    current_slot: int

    def __post_init__(self):
        if any(type(n) is not int or not 0 <= n < 2**64 for n in (self.block0_tax_bps, self.current_slot)):
            raise ValueError("Expected u64")

    @classmethod
    def from_global_account_data(cls, data: bytes, current_slot: int):
        if len(data) < 1096 or 1096 < len(data) < 1104 or data[:8] != bytes([167,232,232,177,200,108,114,127]):
            raise ValueError("Invalid Pump Global")
        return cls(int.from_bytes(data[1096:1104], "little") if len(data) >= 1104 else 0, current_slot)

    def effective_bps(self, created_at_slot: int, tax_exempt_creator: Pubkey, user: Pubkey) -> int:
        return self.block0_tax_bps if created_at_slot != 0 and self.current_slot <= created_at_slot and user != tax_exempt_creator else 0
