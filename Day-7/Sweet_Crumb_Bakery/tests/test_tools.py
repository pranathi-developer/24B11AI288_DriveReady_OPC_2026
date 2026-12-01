import pytest
from tools import MENU, get_price, get_faq_context

def test_sample_menu_loaded():
    assert MENU["plum cake"] == 500
    assert MENU["chocolate cake"] == 650
    assert MENU["cupcake"] == 80

def test_get_price_multiplies_quantity():
    assert get_price("chocolate cake", 2) == 1300

def test_get_price_rejects_unknown_item():
    with pytest.raises(ValueError):
        get_price("cheesecake", 1)

def test_get_price_rejects_invalid_quantity():
    with pytest.raises(ValueError):
        get_price("cupcake", 0)

def test_faq_context_includes_sample_menu():
    assert "chocolate cake" in get_faq_context("What is the price?")
