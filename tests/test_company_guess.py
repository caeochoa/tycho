"""Tests for reading a company name from a description."""

import pytest

from tycho.collector.company_guess import guess_company


@pytest.mark.parametrize(
    "text,name",
    [
        ("### **About Tattvam AI**\n\nTattvam AI is a frontier lab building autonomous systems.", "Tattvam AI"),
        ("**Who are Benifex?**\nWe are a fast-moving technology company.", "Benifex"),
        ("**Join Proton and build a better internet where privacy is the default**", "Proton"),
        ("Muck Rack is trusted by thousands of organizations around the world to understand their brands.", "Muck Rack"),
        ("Artificial Societies helps organisations understand how real-world audiences think, feel, and respond.", "Artificial Societies"),
        ("About the Role\nThamesbay Marketing Ltd is a growing hospitality company with ambitious UK plans.", "Thamesbay Marketing Ltd"),
        ("**About the role**\n------------------\nWe're looking for Forward Deployed Engineers to own delivery.", ""),
        ("**Job Overview**\nAs an AI Developer you will build and improve AI-powered tools for customers.", ""),
        ("They are a fast-growing scale-up looking for an engineer to join their platform team.", ""),
        ("", ""),
    ],
)
def test_guess_company(text, name):
    assert guess_company(text) == name
