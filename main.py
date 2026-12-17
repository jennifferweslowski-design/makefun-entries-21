"""Confirmed-momentum paper bot for the pump.fun 6h replay.

Idea: only buy after a coin has already moved up on real volume,
keep each ticket small, and leave fast. A round trip on at least
20 distinct coins is a guardrail, so fresh mints get a scoring
bonus and the entry bar relaxes if the distinct count lags.
Deterministic: no clock, no randomness, sorted candidates.
"""

import os
import sys
from collections import deque

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bot

SOL = makefun_bot.LAMPORTS_PER_SOL
TICKET = SOL // 25            # 0.04 SOL target size
MIN_TICKET = SOL // 80        # 0.0125 SOL, above the 0.01 round-trip floor
TAKE_PROFIT = 1.16
STOP_LOSS = 0.93
MAX_HOLD_SLOTS = 700
COOLDOWN_SLOTS = 1500


class MomentumBot:
    def __init__(self):
        self.history = {}      # mint -> deque of (slot, price, real_quote, trades)
        self.entries = {}      # mint -> (slot, price) of our buy decision
        self.exiting = set()   # mints with a sell already sent
        self.traded = set()    # mints we have bought at least once
        self.cooldown = {}     # mint -> slot before which we will not rebuy
        self.first_slot = None

    @staticmethod
    def price_of(curve):
        if curve.virtual_token_reserves <= 0:
            return None
        return curve.virtual_quote_reserves / curve.virtual_token_reserves

    def observe(self, state, batch):
        touched = set()
        for event in batch.get("events", []):
            touched.add(event["mint"])
        for mark in batch.get("marks", []):
            touched.add(mark["mint"])
        for mint in touched:
            curve = state.curves.get(mint)
            if curve is None:
                continue
            price = self.price_of(curve)
            if price is None or price <= 0:
                continue
            trail = self.history.setdefault(mint, deque(maxlen=240))
            if trail and trail[-1][0] == state.slot:
                trail[-1] = (state.slot, price, curve.real_quote_reserves, curve.trades)
            else:
                trail.append((state.slot, price, curve.real_quote_reserves, curve.trades))

    def momentum(self, mint, slot):
        """Price change and trade flow over the recent window."""
        trail = self.history.get(mint)
        if not trail or len(trail) < 4:
            return None
        now_slot, now_price, now_quote, now_trades = trail[-1]
        if slot - now_slot > 60:
            return None
        past = None
        for point in trail:
            if now_slot - point[0] >= 45:
                past = point
            else:
                break
        if past is None or past[1] <= 0:
            return None
        span = now_slot - past[0]
        if span > 900:
            return None
        change = now_price / past[1]
        flow = now_trades - past[3]
        quote_growth = now_quote - past[2]
        return change, flow, quote_growth, span

    def exits(self, state):
        orders = []
        for mint in sorted(state.positions):
            if mint in self.exiting:
                continue
            curve = state.curves.get(mint)
            entry = self.entries.get(mint)
            if curve is None or entry is None:
                continue
            price = self.price_of(curve)
            if price is None:
                continue
            ratio = price / entry[1]
            held = state.slot - entry[0]
            fading = False
            signal = self.momentum(mint, state.slot)
            if signal is not None and held > 180 and signal[0] < 0.97:
                fading = True
            if ratio >= TAKE_PROFIT or ratio <= STOP_LOSS or held >= MAX_HOLD_SLOTS or fading or curve.complete:
                holding = state.positions[mint]
                if holding.token_amount > 0:
                    orders.append({
                        "side": "sell",
                        "mint": mint,
                        "token_amount": holding.token_amount,
                        "max_slippage_bps": 1200,
                    })
                    self.exiting.add(mint)
                    self.cooldown[mint] = state.slot + COOLDOWN_SLOTS
        return orders

    def entries_to_open(self, state, slots_free):
        if slots_free <= 0:
            return []
        elapsed = state.slot - (self.first_slot or state.slot)
        # relax the bar when the 20-coin guardrail is at risk
        behind = len(self.traded) < 24 and elapsed > 9000
        need_change = 1.03 if behind else 1.13
        need_flow = 3 if behind else 10
        candidates = []
        for mint, curve in state.curves.items():
            if curve.complete or mint in state.positions or mint in self.entries:
                continue
            if state.slot < self.cooldown.get(mint, -1):
                continue
            if curve.real_quote_reserves < 6 * SOL:
                continue
            if mint not in self.traded and len(self.traded) >= 36 and not behind:
                continue
            signal = self.momentum(mint, state.slot)
            if signal is None:
                continue
            change, flow, quote_growth, _span = signal
            if change < need_change or change > 1.45:
                continue
            if flow < need_flow or quote_growth <= 0:
                continue
            cap = state.max_buy_lamports(mint)
            if cap < MIN_TICKET:
                continue
            fresh = 0.35 if mint not in self.traded else 0.0
            score = (change - 1.0) * 4.0 + min(flow, 60) / 120.0 + fresh
            candidates.append((-score, mint, cap))
        candidates.sort()
        orders = []
        cash = state.free_cash_lamports()
        for _neg_score, mint, cap in candidates[:slots_free]:
            size = min(TICKET, cap * 9 // 10, max(cash // 12, 0))
            if size < MIN_TICKET:
                continue
            curve = state.curves[mint]
            price = self.price_of(curve)
            if price is None:
                continue
            orders.append({
                "side": "buy",
                "mint": mint,
                "quote_lamports": size,
                "max_slippage_bps": 900,
            })
            self.entries[mint] = (state.slot, price)
            self.traded.add(mint)
            cash -= size + state.tx_fee_lamports()
        return orders

    def on_batch(self, state, batch):
        if self.first_slot is None:
            self.first_slot = state.slot
        self.observe(state, batch)
        # forget buys that never became positions and are no longer pending
        pending_mints = {p.order["mint"] for p in state.pending.values()}
        for mint in list(self.entries):
            if mint not in state.positions and mint not in pending_mints:
                if state.slot - self.entries[mint][0] > 80:
                    del self.entries[mint]
                    self.exiting.discard(mint)
        for mint in list(self.exiting):
            if mint not in state.positions and mint not in pending_mints:
                self.exiting.discard(mint)
                self.entries.pop(mint, None)
        orders = self.exits(state)
        max_positions = state.hello["caps"]["max_open_positions"]
        committed = state.committed_position_count()
        selling = len([o for o in orders if o["side"] == "sell"])
        slots_free = max_positions - committed + selling
        orders += self.entries_to_open(state, slots_free)
        limit = state.hello["caps"]["max_orders_per_batch"]
        return orders[:limit]


def main():
    bot = MomentumBot()
    makefun_bot.run(bot.on_batch)


if __name__ == "__main__":
    main()
