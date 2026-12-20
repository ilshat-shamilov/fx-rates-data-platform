import pytest


@pytest.fixture
def sample_xml():
    xml = """<?xml version="1.0" encoding="windows-1251"?>
    <ValCurs Date="18.12.2026">
        <Valute ID="R01235">
            <NumCode>840</NumCode>
            <CharCode>USD</CharCode>
            <Nominal>1</Nominal>
            <Name>Доллар США</Name>
            <Value>99,1234</Value>
        </Valute>
    </ValCurs>
    """

    return xml.encode("windows-1251")