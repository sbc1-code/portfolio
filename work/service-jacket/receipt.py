"""Small, local reference adapter for qualified website requests. Python 3.10+.
Assume an authenticated form service and a trusted owner directory, both external.
No personal data or network calls in this example. The IDs in tests are invented.
The browser must never be allowed to claim acceptance or set an owner.
"""
from pathlib import Path
import sqlite3
import re

PATHS = ('guided_demo', 'trial', 'proof_of_value')
KEY = re.compile(r'[A-Z]{2}-[0-9]{3,6}')
SCHEMA = """
CREATE TABLE IF NOT EXISTS receipt(
    id TEXT PRIMARY KEY, journey TEXT NOT NULL, team TEXT NOT NULL,
    stage TEXT NOT NULL, accepted INTEGER NOT NULL, acknowledged INTEGER
);
CREATE TABLE IF NOT EXISTS queue(
    id TEXT PRIMARY KEY REFERENCES receipt(id),
    target TEXT NOT NULL, state TEXT NOT NULL, opened INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS telemetry(
    journey TEXT NOT NULL, event TEXT NOT NULL, bucket TEXT NOT NULL
);
"""
class ReceiptBook:
    """Record server acceptance and its next durable action atomically."""
    def __init__(self, db=':memory:'):
        self.db = sqlite3.connect(db, timeout=3)
        self.db.execute('PRAGMA foreign_keys=ON')
        self.db.executescript(SCHEMA)

    def close(self):
        self.db.close()

    def status(self, ticket):
        return self.db.execute(
            'SELECT journey,team,stage,accepted,acknowledged FROM receipt WHERE id=?',
            (ticket,)).fetchone()

    def accept(self, ticket, journey, candidates, now):
        """Only after the underlying form server accepts the request.
        candidates is a list of opaque, confirmed team IDs from an owner lookup.
        An empty list, multiple teams or a timed-out lookup (None) goes to review.
        """
        if not isinstance(ticket, str) or not KEY.fullmatch(ticket) or journey not in PATHS:
            raise ValueError('Unknown ticket or journey')
        if type(now) is not int or now < 0:
            raise ValueError('Invalid time')
        if candidates is not None and (not isinstance(candidates, list) or any(
                not isinstance(t, str) or not KEY.fullmatch(t) for t in candidates)):
            raise ValueError('Only synthetic team references are supported')
        with self.db as db:
            db.execute('BEGIN IMMEDIATE')
            prior = self.status(ticket)
            if prior:
                if prior[0] != journey:
                    raise ValueError('Request ID reused for a different journey')
                return prior  # do not reassign an accepted request on retry
            teams = set(candidates or [])
            target = next(iter(teams)) if len(teams) == 1 else 'review'
            state = 'pending' if target != 'review' else 'needs_review'
            db.execute('INSERT INTO receipt VALUES(?,?,?,?,?,NULL)',
                       (ticket, journey, target, state, now))
            db.execute('INSERT INTO queue VALUES(?,?,?,?)', (ticket, target, 'open', now))
            db.execute('INSERT INTO telemetry VALUES(?,?,?)', (journey, 'accepted', state))
            return self.status(ticket)

    def acknowledge(self, ticket, team, now):
        """Process a verified CRM owner acknowledgement, never just a page view."""
        with self.db as db:
            db.execute('BEGIN IMMEDIATE')
            prior = self.status(ticket)
            if not prior or team != prior[1] or team == 'review':
                raise ValueError('No matching assignment')
            if type(now) is not int or now < prior[3]:
                raise ValueError('Invalid acknowledgement time')
            if prior[2] == 'acknowledged':
                return prior
            db.execute("UPDATE receipt SET stage='acknowledged',acknowledged=? WHERE id=?",
                       (now, ticket))
            db.execute("UPDATE queue SET state='closed' WHERE id=?", (ticket,))
            bucket = 'within_3_min' if now - prior[3] <= 180 else 'over_3_min'
            db.execute('INSERT INTO telemetry VALUES(?,?,?)', (prior[0], 'acknowledged', bucket))
            return self.status(ticket)

    def attention(self, now):
        """Illustrative operations view. Queue access stays on the server."""
        return self.db.execute(
            "SELECT id,target FROM queue WHERE state='open' "
            "AND (target='review' OR opened<=?) ORDER BY opened,id", (now - 180,)).fetchall()

if __name__ == '__main__':
    book = ReceiptBook()
    for ticket, owners in [('RQ-201',['TM-312']),('RQ-202',None),('RQ-203',['TM-423'])]:
        print(ticket, book.accept(ticket, 'proof_of_value', owners, 0))
    book.acknowledge('RQ-201', 'TM-312', 42)
    print('Needs attention at three minutes:', book.attention(180))
    print('Analytics:', book.db.execute('SELECT * FROM telemetry').fetchall())
    book.close()
