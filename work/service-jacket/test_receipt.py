import unittest,sqlite3,tempfile
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from receipt import ReceiptBook

class Handoff(unittest.TestCase):
    def setUp(self):
        self.book = ReceiptBook()
        self.addCleanup(self.book.close)
        self.r = 'RQ-421'
        self.a = 'TM-100'
        self.b = 'TM-101'
    def put(self):
        return self.book.accept(self.r,'trial',[self.a],10)
    def test_normal(self):
        self.assertEqual(self.put()[2],'pending')
        self.assertEqual(self.book.acknowledge(self.r,self.a,12)[2],'acknowledged')
        self.assertFalse(self.book.attention(1200))
    def test_retry(self):
        self.assertEqual(self.put(),self.book.accept(self.r,'trial',[self.b],13))
        self.assertEqual(self.book.db.execute('SELECT count(*) FROM queue').fetchone()[0],1)
    def test_conflict(self):
        self.put()
        with self.assertRaises(ValueError):self.book.accept(self.r,'guided_demo',[self.a],12)
    def test_no_owner(self):
        for i,ids in enumerate([[],None,[self.a,self.b]]):
            self.book.accept('RQ-20'+str(i),'proof_of_value',ids,i)
        self.assertEqual(len(self.book.attention(2)),3)
        with self.assertRaises(ValueError):self.book.acknowledge('RQ-201','review',25)
    def test_duplicate_owner(self):
        self.assertEqual(self.book.accept(self.r,'trial',[self.a,self.a],10)[1],self.a)
    def test_ack_without_receipt(self):
        with self.assertRaises(ValueError):self.book.acknowledge(self.r,self.a,22)
    def test_early_ack(self):
        self.put()
        with self.assertRaises(ValueError):self.book.acknowledge(self.r,self.a,5)
    def test_wrong_team(self):
        self.put()
        with self.assertRaises(ValueError):self.book.acknowledge(self.r,self.b,21)
        self.assertEqual(self.book.status(self.r)[2],'pending')
    def test_deadline(self):
        self.put()
        self.assertFalse(self.book.attention(189))
        self.assertEqual(self.book.attention(190),[(self.r,self.a)])
        self.book.acknowledge(self.r,self.a,190)
        self.assertIn(('trial','acknowledged','within_3_min'),self.book.db.execute('SELECT * FROM telemetry'))
    def test_late_duplicate(self):
        self.put()
        actual = self.book.acknowledge(self.r,self.a,191)
        self.assertEqual(actual,self.book.acknowledge(self.r,self.a,199))
        self.assertEqual(self.book.db.execute('SELECT * FROM telemetry').fetchall(),[
            ('trial','accepted','pending'),('trial','acknowledged','over_3_min')])
    def test_bad_inputs(self):
        for ticket,journey,team in [('name','trial',[self.a]),(self.r,'other',[]),(self.r,'trial',['example'])]:
            with self.assertRaises(ValueError):self.book.accept(ticket,journey,team,0)
        self.assertFalse(self.book.status(self.r))
    def test_atomic_rollback(self):
        self.book.db.execute("CREATE TRIGGER broken BEFORE INSERT ON queue BEGIN SELECT RAISE(ABORT,'pause'); END")
        with self.assertRaises(sqlite3.IntegrityError):self.put()
        self.assertFalse(self.book.status(self.r))
    def test_restart_and_concurrent_retries(self):
        with tempfile.TemporaryDirectory() as td:
            path=Path(td)/'outbox.db'
            ReceiptBook(path).close()
            def retry(i):
                book=ReceiptBook(path)
                try:return book.accept(self.r,'trial',[self.a],1)
                finally:book.close()
            with ThreadPoolExecutor(4) as threads:
                self.assertEqual(len(set(threads.map(retry,range(12)))),1)
            b=ReceiptBook(path)
            try:
                self.assertEqual(b.attention(181),[(self.r,self.a)])
                self.assertEqual(b.db.execute('SELECT count(*) FROM telemetry').fetchone()[0],1)
            finally:b.close()
if __name__ == '__main__':unittest.main()
