"""Explicit network tests. Excluded from default unittest discovery."""

import os
import unittest

from .live import DOI, candidates, request, verify


@unittest.skipUnless(os.environ.get("NOVELTY_LIVE") == "1", "public network opt-in required")
class Crossref(unittest.TestCase):
    def test_reference(self):
        self.assertTrue(verify(request("/works/" + DOI)))

    def test_search(self):
        result = candidates("Nassar Bruckner Frank surprise oddball")
        self.assertTrue(result["catalog"])
        self.assertTrue(result["families"])
