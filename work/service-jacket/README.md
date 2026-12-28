# The service jacket

Independent application sample by Sebastian Becerra, built with Codex. All records, policies and times in the exercise are fictional.

## Code map

- [Open the buyer exercise](https://sbc1-code.github.io/portfolio/work/service-jacket/) or [go straight to the invoice comparison](https://sbc1-code.github.io/portfolio/work/service-jacket/#review).
- [Read the browser implementation](./index.html). Look for the match function, then the five source variations. The ZIP data in the download link is self-contained.
- [Read the assignment adapter](./receipt.py) and [the 13 executable tests](./test_receipt.py). The last test opens separate connections against one temporary database and delivers the same receipt twelve times.

The web exercise does not run the Python example or send any input to a server.

## For a buyer

[Open the example and download the full project](https://sbc1-code.github.io/portfolio/work/service-jacket/). The ZIP includes both blocks.html files and a standalone index.html. Open the downloaded page with no sign-in, build or dependencies. The same customer can have more than one receiving location. Compare two invoices with a service slip. A name and shared switchboard alone cannot authorize a shipment. The fictional rule requires a confirmed bill-to key for the original order and a unique match on the request serial. A different key on the comparison order means no consolidation. Leave unresolved links in review. Always retain both sites and service histories. The downloaded record is a training example with no deliverable address.

## For a WordPress editor

Each blocks.html file is a complete serialized core group. Paste one into a WordPress code editor in a sandbox. Return to visual editing, change the heading, preview and check the button. Customer links to the incoming request. Steward links to the open source comparison using #review. The pattern uses only core heading, paragraph, buttons, button and group. No script in the post. The production team can choose the approved host and replace both destinations. The block files intentionally point to this independent example.

Rollback starts with the prior post revision. Keep the existing demo and trial links visible if the exercise is disabled. Confirm that a switch off removes only the extra group. Do not treat exercise completion as form submission.

## For an engineer

Run with Python 3.10+ in this folder. No external libraries, network calls or accounts are needed.

    python3 -B receipt.py
    python3 -B -m unittest -v

Use the local database only for demonstration. Input must come from an authenticated, validated form service with a stable, opaque submission ID. Matching happens in the trusted CRM adapter. Supply only resulting team IDs to this example. Keep source records in the system of record. Browser clicks never write these tables. SQLite commits an accepted request and a single queued action together. If the process fails before commit, the sender must retry. On retry after commit return the original decision. A timeout or ambiguous owner creates an immediate review item. Inspect open assignments after three minutes. Duplicate acknowledgements do not count twice.

Illustrative output at second 180
- RQ-201 received a verified owner acknowledgement at 42 seconds.
- RQ-202 has been in review since the lookup timed out.
- RQ-203 has a team and no acknowledgment yet. Check delivery.

Identity, signatures, production queue delivery, reassignment, privacy review, retries with a real provider and alerting are intentionally outside this local adapter. A production worker must also guarantee idempotent downstream writes. Treat the timing target as a proposed pilot threshold.

## Test design

Offer the extra group to half of eligible manufacturing accounts behind a reversible feature flag. Agree on attribution, account matching, sample size and duration first. Count a qualified request only after the existing form accepts it and a valid owner confirms receipt. Report acknowledged accounts per exposed account. Distinguish an anonymous session where no known account can be measured. Check time to acknowledgment, unmatched queue age, accessibility and existing trial volume. Do not optimize for demo clicks alone.

Under appropriate consent, allow only an experiment variant, a page type, a controlled event and a destination category into the browser analytics layer. Keep all serials, names, request IDs, owner IDs, free text, form answers and URLs out. The local demonstration has no telemetry, cookies or submissions. Its outbound links are ordinary links to public Semarchy resources.

Sources
- https://semarchy.com/domain/customer-360/
- https://docs.semarchy.com/saas/guides/design/certification/match-merge/match-rules
- https://semarchy.com/demos/
- https://semarchy.com/free-trial/
- https://semarchy.com/pov/
