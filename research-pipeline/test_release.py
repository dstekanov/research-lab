import unittest
from unittest.mock import patch

import release


class History(unittest.TestCase):
    def screen(self, line, ext='py'):
        def fixture(command, *args):
            return {'rev-list': b'commit', 'ls-tree': b'100644 blob abc\tx.' + ext.encode(),
                    'cat-file': line.encode()}[command]
        with patch.object(release, 'git', fixture):
            release.history()

    def test_products(self):
        for expr in ['expected-=left' + '@' + 'binom.pmf(k,n,.5)', 'x = vector' + '@' + 'dist.pmf(1)']:
            self.screen(expr)

    def test_addresses(self):
        for addr in ['a.b-9' + '@' + 'mail.invalid', 'name' + '@' + 'test.pmf']:
            for ext in ['md', 'py']:
                for line in [addr, addr + '(contact)', 'x="' + addr + '()"', '# ' + addr + '()']:
                    with self.assertRaisesRegex(ValueError, 'sensitive'):
                        self.screen(line, ext)
