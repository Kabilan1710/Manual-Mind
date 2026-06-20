from app.domains.ingestion.tables.table_serializer import TableSerializer


def test_table_serializer_preserves_troubleshooting_meaning():
    table = TableSerializer().serialize([["Code", "Cause", "Solution"], ["E-10", "Low power", "Charge battery"]], 2)
    assert "E-10" in table.text
    assert table.metadata["table_type"] == "troubleshooting_table"

