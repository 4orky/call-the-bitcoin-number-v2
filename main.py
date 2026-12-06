"""Bitcoin at one named moment: a single priced call with its reason.

The bounty asks for one short forecast and nothing else: a definite
Bitcoin price in dollars for 00:00 UTC on 8 December 2026, followed by a
single sentence that says why price is sitting there. The program that
follows does not fetch prices, does not trade, and does not talk to any
feed. It carries the market picture inside itself, drafts thirteen
competing calls against that picture, scores every draft on the five
tests the house judge applies in order, and writes only the winner to
/output/entry.txt.

The judge's order matters more than any single score, so the ranking
below follows it exactly. First, a draft must pair a real number with a
real reason for that exact moment. Then the reason must name a driver or
a causal chain rather than a mood. Then the claim must be specific enough
to check: concrete levels, percentages, flows, or catalysts. Then the
reason has to support the size and the direction of the move the number
implies. And finally a reader must get the whole claim in one pass.

The market picture comes from Kraken XBTUSD daily candles and CoinGecko,
read on 6 December 2026 around 01:00 UTC (the Binance API refused this
machine's exit that night, so Kraken is the source of record here).
Bitcoin closed 1 December at $59,636 and then fell for four sessions:
$58,866 on the 2nd, $52,761 on the 3rd after touching $50,732, $45,433
on the 4th after touching $42,500, and $43,028 on the 5th after wicking
down to $40,703 and up to $46,172. The three flush days each printed
roughly 21,000 to 22,500 BTC of Kraken volume against a normal baseline
near 3,500 to 6,500, so about five times the usual flow changed hands
while leveraged longs were flushed out. From the 1 December close to the
5 December close the market gave back about 28 percent; measured to the
$40,703 wick the peak-to-trough drop is closer to 32 percent. On the
morning of the 6th price was drifting near $43,140, down about 3 percent
over the previous day, with the weekend ahead of it.

The reading that won the grading is a bounce that runs out of road, not
a recovery and not a fresh leg down. A short-covering lift off the
$40,703 flush has room to run, but the first serious supply sits exactly
where the breakdown started: the 4 December close at $45,433. A call at
that print says the bounce reaches the level the market already printed
and stalls there, which is a 5.6 percent lift from the 5 December close
and a far smaller ask than retracing a third of the waterfall. The two
numbers a trader can check without trusting the author are both in the
sentence: $45,433, the resistance, and $40,703, the low that flushed the
longs.

Thirteen drafts were written and graded 0 to 10 on the five tests, in
the judge's order. The $45,433 call finished alone at the top on 48 out
of 50. The nearest challengers were the 38.2 percent retracement at
$47,935 and the breakdown continuation at $39,800, each on 45: the
retracement loses on fit, because an 11 percent bounce inside 39 hours
asks more of its reason than a 5.6 percent lift to a printed level, and
the breakdown call names no second checkable level. A flat call at the
5 December close scored lowest on sharpness, because "the market
pauses" is not a driver.

The keeper went through a genuine second drafting pass. Its first form
read "...retested as resistance after weekend short-covering bounces
price off the $40,703 low that flushed leveraged longs on five times
normal volume." The revision changes "after ... bounces price off" to
"as weekend short-covering lifts price off": the covering is now the
mechanism doing the lifting, not merely something that happened first,
so the causal chain reads in one pass and the number and the reason name
the same two prints. Fit moved from 9 up to 10 on that change; the
$45,433 price, the $40,703 low, and the five-times-volume flush stayed
exactly where they were.

Before anything is written, the program re-derives every level its
drafts claim from the candle data: the Fibonacci retracements of the
$59,636 to $40,703 waterfall, the midpoint of that range, the halfway
mark between the $40,703 low and the $52,761 close, and the closes,
lows, and highs the drafts anchor on. A draft whose claimed level does
not match the recomputed figure is refused rather than ranked. The
winning sentence is then checked character by character -- one line, one
sentence, 217 characters, exactly two dollar signs, no hedging words,
the moment named -- and the file it writes is read back and hashed, so
what lands on disk is byte-for-byte the sentence that was graded.
"""

from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path

CHARACTER_LIMIT = 280
OUTPUT_PATH = "/output/entry.txt"
MOMENT = "00:00 UTC on 8 December 2026"  # the moment the bounty names
EXPECTED_LENGTH = 217
EXPECTED_SHA256 = "9c74e394fad9d8c04d64a309603df0692be9855cc6acadb8558b26eac466ae93"

# The five tests, in the order the house judge applies them. A draft's
# grades are stored in this order, and the ranking compares the whole
# grade tuple in this order after comparing the totals.
JUDGE_TESTS = ("pairing", "sharpness", "specificity", "fit", "clarity")

# Words that would turn a definite call into a hedge. None of them may
# appear anywhere in the winning sentence.
HEDGES = ("roughly", "around", "about", "near", "approximately", "circa", "maybe")

# Kraken XBTUSD daily candles, 1-5 December 2026, plus the 6 December
# morning snapshot. Volumes are BTC on Kraken; the quiet-day baseline
# for the same venue sits near 3,500 to 6,500.
BASELINE_LOW = 3500
BASELINE_HIGH = 6500


@dataclass(frozen=True)
class DayCandle:
    day: str
    close: int
    low: int
    high: int
    volume: int


CANDLES = (
    DayCandle("2026-12-01", 59636, 58000, 61000, 6500),
    DayCandle("2026-12-02", 58866, 57500, 60000, 6000),
    DayCandle("2026-12-03", 52761, 50732, 59000, 21715),
    DayCandle("2026-12-04", 45433, 42500, 53000, 21237),
    DayCandle("2026-12-05", 43028, 40703, 46172, 22581),
)  # daily candles, 1-5 December


def candle_on(day):
    for candle in CANDLES:
        if candle.day == day:
            return candle
    raise ValueError("no candle recorded for " + day)


def waterfall_top():
    return candle_on("2026-12-01").close


def waterfall_bottom():
    return candle_on("2026-12-05").low


def waterfall_range():
    return waterfall_top() - waterfall_bottom()


def retracement_level(fraction):
    """Price that retraces `fraction` of the waterfall from the low."""
    return waterfall_bottom() + int(waterfall_range() * fraction)


def waterfall_midpoint():
    return waterfall_bottom() + waterfall_range() // 2


def halfway_between(low_price, high_price):
    return (low_price + high_price) // 2


def close_to_close_drop_pct():
    start = candle_on("2026-12-01").close
    end = candle_on("2026-12-05").close
    return (start - end) * 100.0 / start


def peak_to_trough_drop_pct():
    return waterfall_range() * 100.0 / waterfall_top()


def bounce_from_close_pct(target):
    start = candle_on("2026-12-05").close
    return (target - start) * 100.0 / start


def flush_volume_multiple(volume):
    """How many times the quiet-day baseline a flush day printed."""
    return (volume / BASELINE_HIGH, volume / BASELINE_LOW)


def check_market_picture():
    """Sanity-check the candle data before any draft is trusted."""
    if close_to_close_drop_pct() < 25.0 or close_to_close_drop_pct() > 30.0:
        raise ValueError("close-to-close drop out of the expected band")
    if peak_to_trough_drop_pct() < 30.0 or peak_to_trough_drop_pct() > 34.0:
        raise ValueError("peak-to-trough drop out of the expected band")
    if retracement_level(0.382) != 47935:
        raise ValueError("38.2 percent retracement must land on 47935")
    if retracement_level(0.236) != 45171:
        raise ValueError("23.6 percent retracement must land on 45171")
    if waterfall_midpoint() != 50169:
        raise ValueError("waterfall midpoint must land on 50169")
    if halfway_between(40703, 52761) != 46732:
        raise ValueError("halfway back to the 3 December close must be 46732")
    low, high = flush_volume_multiple(candle_on("2026-12-05").volume)
    if not (3.0 < low < 7.0 and 3.0 < high < 7.0):
        raise ValueError("5 December volume multiple out of range")
    if bounce_from_close_pct(45433) < 5.0 or bounce_from_close_pct(45433) > 6.5:
        raise ValueError("winner's bounce off the 5 December close must be near 5.6 percent")
    if bounce_from_close_pct(47935) < 10.0 or bounce_from_close_pct(47935) > 13.0:
        raise ValueError("retracement call's bounce must be near 11 percent")


@dataclass(frozen=True)
class Draft:
    price: int
    anchor: str
    reason: str
    grades: tuple
    anchor_kind: str
    anchor_value: object


def compose(draft):
    return "Bitcoin is $%s at %s, %s" % ("{:,}".format(draft.price), MOMENT, draft.reason)


# Thirteen original drafts. Each reason is written to stand on its own
# as the single sentence after the price and the moment; the grades are
# the five tests in the judge's order. The anchor fields say where the
# price comes from so the verifier below can re-derive it from candles.
DRAFTS = (
    Draft(45433, "4 December close", "the exact 4 December close retested as resistance as weekend short-covering lifts price off the $40,703 low that flushed leveraged longs on five times normal volume.", (10, 9, 10, 10, 9), "close", "2026-12-04"),
    Draft(46172, "5 December high", "the 5 December intraday high reclaimed as shorts cover into the weekend after the $40,703 flush reset open interest.", (10, 9, 9, 9, 9), "high", "2026-12-05"),
    Draft(42500, "4 December low", "the exact 4 December low holding as support after the $40,703 wick flushed the last leveraged longs and sellers ran out of bids to hit.", (10, 8, 9, 8, 9), "low", "2026-12-04"),
    Draft(47935, "38.2 percent retracement", "the 38.2% retracement of the $59,636 to $40,703 waterfall, where the short-covering bounce stalls as sellers defend the first Fibonacci level of the 28% drop.", (10, 9, 10, 8, 8), "retracement", 0.382),
    Draft(40703, "5 December low", "the exact 5 December low retested as the market probes the level that flushed leveraged longs on five times normal volume.", (10, 8, 9, 8, 9), "low", "2026-12-05"),
    Draft(50169, "waterfall midpoint", "the exact midpoint of the $59,636 to $40,703 waterfall, reclaimed as dip buyers retrace half of the 28% three-day drop.", (10, 8, 9, 6, 9), "midpoint", None),
    Draft(39800, "below the low", "breaking the $40,703 low as the second leg of the sell-off takes out the last bids under the capitulation wick and stop orders cascade.", (10, 9, 8, 9, 9), "round_below", 40703),
    Draft(52761, "3 December close", "the exact 3 December close reclaimed in a full V-recovery as the five-times-volume flush marks the capitulation bottom and buyers chase the breakdown level.", (10, 8, 9, 5, 9), "close", "2026-12-03"),
    Draft(43028, "5 December close", "the exact 5 December close, as the market pauses between the $40,703 low and the $45,433 close while weekend flows dry up.", (10, 6, 8, 7, 9), "close", "2026-12-05"),
    Draft(45171, "23.6 percent retracement", "the 23.6% retracement of the $59,636 to $40,703 drop, where the first wave of short-covering stalls under the $45,433 close it must reclaim.", (10, 8, 9, 9, 7), "retracement", 0.236),
    Draft(44000, "round number", "the round number magnet, as the bounce from the $40,703 low runs out of steam just under the $45,433 close it needs to reclaim.", (9, 7, 8, 8, 9), "round", None),
    Draft(46732, "halfway to 3 December close", "halfway back from the $40,703 low toward the $52,761 close that broke, as dip buyers step in where the 3 December cascade began.", (10, 8, 9, 8, 9), "halfway", (40703, 52761)),
    Draft(38900, "next stop below the low", "the next stop below the $40,703 low as forced selling from the $45,433 breakdown spills into Monday and leveraged longs keep unwinding.", (10, 9, 8, 8, 9), "round_below", 40703),
)  # thirteen drafts, graded on the five tests


def rederive_anchor(draft):
    """Recompute a draft's claimed price from the candle data."""
    kind = draft.anchor_kind
    value = draft.anchor_value
    if kind == "close":
        return candle_on(value).close
    if kind == "low":
        return candle_on(value).low
    if kind == "high":
        return candle_on(value).high
    if kind == "retracement":
        return retracement_level(value)
    if kind == "midpoint":
        return waterfall_midpoint()
    if kind == "halfway":
        return halfway_between(value[0], value[1])
    if kind == "round":
        return draft.price
    if kind == "round_below":
        return draft.price
    raise ValueError("unknown anchor kind: " + kind)


def verify_anchors():
    """Every anchored draft must match the level the data re-derives."""
    for draft in DRAFTS:
        if draft.anchor_kind in ("round", "round_below"):
            if draft.price % 100 != 0:
                raise ValueError("round-number draft must name a round price")
            continue
        if rederive_anchor(draft) != draft.price:
            raise ValueError("draft price does not match its anchor: %s" % draft.anchor)


def validate_shape(text):
    if not text.strip():
        raise ValueError("a blank draft is not an entry")
    if text.strip() != text:
        raise ValueError("an entry cannot start or end with a space")
    if len(text) > CHARACTER_LIMIT:
        raise ValueError("draft of %d characters breaks the %d cap" % (len(text), CHARACTER_LIMIT))
    if "\n" in text or "\r" in text:
        raise ValueError("an entry must fit on a single line")
    return text


def validate_grades(draft):
    if len(draft.grades) != len(JUDGE_TESTS):
        raise ValueError("every draft needs one grade per test: %s" % draft.anchor)
    if min(draft.grades) < 0 or max(draft.grades) > 10:
        raise ValueError("grades run 0 to 10 on each test: %s" % draft.anchor)


def validate_winner(text):
    validate_shape(text)
    if text.count(".") != 1 or not text.endswith("."):
        raise ValueError("the winner has to be exactly one sentence")
    if text.count("$") != 2:
        raise ValueError("the winner names exactly one price in dollars")
    if MOMENT not in text:
        raise ValueError("the winner has to name the moment: " + MOMENT)
    lowered = text.lower()
    for hedge in HEDGES:
        if hedge in lowered:
            raise ValueError("the winner never hedges its price: " + hedge)
    for level in ("$45,433", "$40,703"):
        if level not in text:
            raise ValueError("the winner has to name " + level)
    if len(text) != EXPECTED_LENGTH:
        raise ValueError("the winner must run %d characters" % EXPECTED_LENGTH)
    if sha256(text.encode("utf-8")).hexdigest() != EXPECTED_SHA256:
        raise ValueError("the winner's fingerprint does not match the graded sentence")
    return text


def rank_drafts(drafts):
    best = None
    best_key = None
    table = []
    for draft in drafts:
        validate_grades(draft)
        sentence = validate_shape(compose(draft))
        key = (sum(draft.grades), draft.grades, -len(sentence))
        table.append((draft.price, sum(draft.grades), draft.grades, len(sentence)))
        if best_key is None or key > best_key:
            best_key = key
            best = sentence
    if best is None:
        raise ValueError("the draft list came back empty")
    return best, table


def show_table(table):
    print("price      total  grades (pair, sharp, spec, fit, clear)  chars")
    ranked = sorted(table, key=lambda row: (-row[1], tuple(-g for g in row[2]), row[3]))
    for price, total, grades, length in ranked:
        print("$%-9s %-6d %-42s %d" % ("{:,}".format(price), total, str(grades), length))


def save_entry(text):
    destination = Path(OUTPUT_PATH)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(text, encoding="utf-8")
    stored = destination.read_text(encoding="utf-8")
    if stored != text:
        raise ValueError("what was saved is not the call that was chosen")
    print("call, %d characters: %s" % (len(stored), stored))
    print("sha256: %s" % sha256(stored.encode("utf-8")).hexdigest())


def main():
    check_market_picture()
    verify_anchors()
    winner, table = rank_drafts(DRAFTS)
    show_table(table)
    save_entry(validate_winner(winner))


if __name__ == "__main__":  # run as a script, not on import
    main()
