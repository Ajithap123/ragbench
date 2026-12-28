import pytest
from ragbench.chunkers import build_chunker
from ragbench.models import Document

SAMPLE_MD = """# Section One
First sentence of section one. Second sentence adds extra technical detail about Raft consensus.

## Subsection A
Third sentence covers LSM compaction and Bloom filters in RocksDB. Fourth sentence ends the paragraph.
"""


@pytest.mark.parametrize("strategy", ["fixed", "recursive", "sentence", "markdown"])
def test_all_chunkers_produce_non_empty_chunks(strategy):
    doc = Document(doc_id="doc1", title="Sample", content=SAMPLE_MD)
    chunker = build_chunker(strategy, chunk_size=20, chunk_overlap=4)
    chunks = chunker.chunk_document(doc)
    assert len(chunks) >= 2
    assert all(c.doc_id == "doc1" and c.text.strip() for c in chunks)
    assert all(c.token_count > 0 for c in chunks)


def test_markdown_chunker_preserves_heading_context():
    doc = Document(doc_id="doc1", title="Sample", content=SAMPLE_MD)
    chunker = build_chunker("markdown", chunk_size=40, chunk_overlap=5)
    chunks = chunker.chunk_document(doc)
    assert any("Section One > Subsection A" in c.text for c in chunks)


def test_invalid_overlap_raises():
    with pytest.raises(ValueError):
        build_chunker("fixed", chunk_size=20, chunk_overlap=20)
