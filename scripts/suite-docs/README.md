# Builds Docs/ for DailyNotes, DailyDocuments, DailyCalendar and DailyMeetings

    python3 scripts/suite-docs/build.py notes documents calendar meetings     # cards 001 to 003 and the index
    python3 scripts/suite-docs/build45.py notes documents calendar meetings   # cards 004 and 005, added to the index

    python3 scripts/suite-docs/build6.py notes documents calendar meetings    # card 006, the comparison with Google and Microsoft

    python3 scripts/suite-docs/build78.py                                      # DailyNotes cards 007 and 008

Run them in that order. Each app has its own content file; suite.py is card 003 and integrations.py is cards 004 and 005, the same in every repo.
