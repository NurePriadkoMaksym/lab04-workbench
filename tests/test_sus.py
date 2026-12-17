"""Формула SUS для підсумків юзабіліті-оцінювання."""

import pytest

from scripts.sus import sus_score


def test_sus_formula():
    assert sus_score([5, 1] * 5) == 100
    assert sus_score([1, 5] * 5) == 0
    assert sus_score([3] * 10) == 50
    with pytest.raises(ValueError):
        sus_score([3] * 9)
