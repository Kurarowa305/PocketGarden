"""Measure allocation and garden creation in local SQLite, not remote D1."""
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns
import sqlite3


CREATE = """
INSERT INTO gardens(user_id, layout_id, started_at)
SELECT :user, COALESCE(
  (SELECT id FROM layouts WHERE theme_id=t.id AND theme_version=t.theme_version
   AND first_assigned_at IS NULL
   ORDER BY random() LIMIT 1),
  (SELECT id FROM layouts l WHERE theme_id=t.id AND theme_version=t.theme_version AND NOT EXISTS (
     SELECT 1 FROM gardens g WHERE g.user_id=:user AND g.layout_id=l.id
   ) ORDER BY random() LIMIT 1),
  (SELECT id FROM layouts WHERE theme_id=t.id AND theme_version=t.theme_version
   ORDER BY random() LIMIT 1)
), :now FROM themes t WHERE t.id=:theme
"""
MARK = """
UPDATE layouts SET first_assigned_at=:now
WHERE id=(SELECT layout_id FROM gardens WHERE user_id=:user AND saved_at IS NULL)
AND first_assigned_at IS NULL
"""


def measure(path, size, unused, seen):
    db = sqlite3.connect(path)
    db.executescript("""
        PRAGMA journal_mode=WAL;
        PRAGMA synchronous=FULL;
        CREATE TABLE themes(id INTEGER PRIMARY KEY, theme_version INTEGER NOT NULL);
        INSERT INTO themes VALUES (1,2),(2,3);
        CREATE TABLE layouts(id INTEGER PRIMARY KEY, theme_id INTEGER NOT NULL,
                             theme_version INTEGER NOT NULL, layout_seed INTEGER NOT NULL,
                             first_assigned_at INTEGER, UNIQUE(theme_id,theme_version,layout_seed));
        CREATE INDEX unused ON layouts(theme_id,theme_version) WHERE first_assigned_at IS NULL;
        CREATE TABLE gardens(id INTEGER PRIMARY KEY, user_id INTEGER, layout_id INTEGER NOT NULL,
                             started_at INTEGER, saved_at INTEGER);
        CREATE UNIQUE INDEX current ON gardens(user_id) WHERE saved_at IS NULL;
        CREATE INDEX history ON gardens(user_id,layout_id);
    """)
    with db:
        db.executemany("INSERT INTO layouts VALUES (?1,1,2,?1,?2)",
                       ((i, 1 if i <= size-unused else None) for i in range(1, size+1)))
        db.execute("INSERT INTO layouts SELECT -id,1,1,layout_seed,NULL FROM layouts")
        db.execute("INSERT INTO layouts VALUES (0,2,3,1,NULL)")
        db.execute("UPDATE layouts SET first_assigned_at=1 WHERE id=-1")
        db.execute("INSERT INTO gardens(user_id,layout_id,started_at,saved_at) VALUES(1,-1,1,2)")
        db.execute("""INSERT INTO gardens(user_id,layout_id,started_at,saved_at)
                      SELECT CASE WHEN id<=? THEN 1 ELSE 2 END,id,1,2 FROM layouts
                      WHERE theme_version=2 AND first_assigned_at IS NOT NULL""", (seen,))
    args = dict(user=1, theme=1, now=3)
    times = []
    for trial in range(110):
        before = perf_counter_ns()
        with db:
            db.execute(CREATE, args)
            marked = db.execute(MARK, args).rowcount
        elapsed = (perf_counter_ns() - before) / 1e6
        if trial >= 10:
            times.append(elapsed)
        selected, = db.execute("SELECT layout_id FROM gardens WHERE saved_at IS NULL").fetchone()
        assert marked == int(unused > 0)
        assert 1 <= selected <= size
        if unused:
            assert selected > size-unused
        elif seen < size:
            assert selected > seen
        # Restore the same inventory outside the timed section.
        with db:
            db.execute("DELETE FROM gardens WHERE user_id=1 AND saved_at IS NULL")
            if marked:
                db.execute("UPDATE layouts SET first_assigned_at=NULL WHERE id=?", (selected,))
    assert db.execute("""SELECT l.id,l.theme_version FROM gardens g JOIN layouts l
                         ON l.id=g.layout_id WHERE g.layout_id=-1""").fetchall() == [(-1,1)]
    # No candidate in the published version must not cause fallback to an older one.
    with db:
        db.execute("UPDATE themes SET theme_version=3 WHERE id=1")
    try:
        with db:
            db.execute(CREATE, args)
    except sqlite3.IntegrityError as error:
        assert "gardens.layout_id" in str(error)
    else:
        raise AssertionError("Allocated outside the published theme version")
    db.close()
    print(size, unused, seen, f"{median(times):.3f}", f"{sorted(times)[94]:.3f}")


if __name__ == "__main__":
    print("SQLite", sqlite3.sqlite_version, "size unused seen median_ms p95_ms")
    with TemporaryDirectory() as tmp:
        for size in (100, 1000, 10000):
            for unused, seen in ((size, 0), (10, 5), (0, size//2), (0, size)):
                measure(Path(tmp) / f"{size}-{unused}-{seen}.db", size, unused, seen)
