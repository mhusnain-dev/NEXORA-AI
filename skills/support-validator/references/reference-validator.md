# Study book Cautions 1, no data behind the methods (verbatim)

**1. No data behind the methods.** No backtest, trade journal or win-rate data was supplied for any method. Treat every method as untested until you have recorded results yourself, ideally on a demo account or with very small size.

## Study book Cautions 17, swing trades (verbatim)

**17. Swing trades** have no stop and no time exit. A trade that does not reach 8–10% ties up capital for up to 100 days or more.

## docs/02 Architecture, final paragraph of confirmation rule (verbatim)

Some methods cannot be true together (for example RSI near 30 versus RSI crossing 55). Signals may be rare. The Validator counts how often the rule is met. The rule is never loosened without the owner's approval.

## docs/02 Architecture, Signal life (verbatim)

## Signal life

States: candidate, voting, confirmed, published, active, watching_dca, closed, withdrawn, expired, blocked_by_news. A signal closes by a take profit, the stop, expiry, withdrawal (a vote stopped being true before entry) or a news block. Every outcome is recorded for the Validator.

Entries 2 and 3 are `watch` entries. When price arrives, the Loss Guard re-runs the DCA checks and sends "buy now" or "skip".

## docs/01 Project brief, decision D21 (verbatim)

| D21 | Shadow mode first. Minimum evidence before trust (PROPOSED, awaiting approval): spot scalp 100 completed signals and 4 weeks, futures 100 and 4 weeks, spot swing 50 and 12 weeks. |

## docs/09 Acceptance tests AT-26 and AT-27 (verbatim)

| AT-26 | Given shadow mode, then no signal is published as live and every signal is followed to its outcome. |
| AT-27 | Given the evidence targets (100, 100, 50), then the Validator reports whether each is reached and does not mark a method reliable before. |
