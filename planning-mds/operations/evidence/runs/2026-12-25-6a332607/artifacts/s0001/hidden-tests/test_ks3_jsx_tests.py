"""Hidden acceptance test for KS-3. Run from the workspace root with PYTHONPATH=scripts/kg."""
import pytest

import routing


@pytest.mark.parametrize("path", ["web/src/Card.test.jsx", "web/src/Card.spec.jsx", "web/src/CARD.TEST.JSX",
                                  "web/src/card.test.js", "web/src/card.spec.tsx", "tests/helpers.jsx", "test_api.py"])
def test_test_files_are_recognized(path):
    assert routing.is_test_path(path)


@pytest.mark.parametrize("path", ["web/src/Card.jsx", "web/src/latest.jsx", "web/src/contest.jsx",
                                  "web/src/spec.jsx", "src/attest.py"])
def test_production_files_are_not(path):
    assert not routing.is_test_path(path)
