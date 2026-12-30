from nexus.memory.summaries import summarize_messages


def test_summary_is_bounded_and_provenanced():
    value = summarize_messages(["hello", "follow-up"], maximum_chars=10)
    assert len(value["text"]) <= 10
    assert value["source_range"] == "0:2"
    assert value["content_hash"]
