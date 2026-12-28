"""Pluggable document chunking strategies for RAG evaluation."""

from __future__ import annotations

import re
from abc import ABC, abstractmethod

from ragbench.models import Chunk, Document


def estimate_tokens(text: str) -> int:
    """Fast whitespace + punctuation tokenizer approximation (~0.75 words/token)."""
    words = re.findall(r"\w+|[^\w\s]", text)
    return max(1, len(words)) if text.strip() else 0


class BaseChunker(ABC):
    name: str = "base"

    def __init__(self, chunk_size: int = 256, chunk_overlap: int = 32) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if chunk_overlap < 0 or chunk_overlap >= chunk_size:
            raise ValueError("chunk_overlap must be >= 0 and < chunk_size")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    @abstractmethod
    def chunk_document(self, doc: Document) -> list[Chunk]:
        raise NotImplementedError

    def chunk_corpus(self, docs: list[Document]) -> list[Chunk]:
        all_chunks: list[Chunk] = []
        for doc in docs:
            all_chunks.extend(self.chunk_document(doc))
        return all_chunks


class FixedWordChunker(BaseChunker):
    """Sliding-window chunking over word tokens."""

    name = "fixed"

    def chunk_document(self, doc: Document) -> list[Chunk]:
        tokens = list(re.finditer(r"\S+", doc.content))
        if not tokens:
            return []

        chunks: list[Chunk] = []
        step = max(1, self.chunk_size - self.chunk_overlap)
        idx = 0
        for start_i in range(0, len(tokens), step):
            window = tokens[start_i : start_i + self.chunk_size]
            if not window:
                break
            start_char = window[0].start()
            end_char = window[-1].end()
            text = doc.content[start_char:end_char].strip()
            if text:
                chunks.append(
                    Chunk(
                        chunk_id=f"{doc.doc_id}::fixed_{idx}",
                        doc_id=doc.doc_id,
                        text=text,
                        index=idx,
                        start_char=start_char,
                        end_char=end_char,
                        token_count=estimate_tokens(text),
                        metadata={"title": doc.title, "strategy": self.name},
                    )
                )
                idx += 1
            if start_i + self.chunk_size >= len(tokens):
                break
        return chunks


class RecursiveCharacterChunker(BaseChunker):
    """Hierarchical splitter honoring paragraph, newline, sentence, and space boundaries."""

    name = "recursive"
    SEPARATORS = ("\n\n", "\n", ". ", " ")

    def _split_recursive(self, text: str, separators: tuple[str, ...]) -> list[str]:
        if estimate_tokens(text) <= self.chunk_size or not separators:
            return [text] if text.strip() else []

        sep = separators[0]
        parts = text.split(sep)
        if len(parts) == 1:
            return self._split_recursive(text, separators[1:])

        merged: list[str] = []
        current = ""
        for part in parts:
            candidate = f"{current}{sep}{part}" if current else part
            if estimate_tokens(candidate) <= self.chunk_size:
                current = candidate
            else:
                if current:
                    merged.append(current)
                if estimate_tokens(part) > self.chunk_size:
                    merged.extend(self._split_recursive(part, separators[1:]))
                    current = ""
                else:
                    current = part
        if current:
            merged.append(current)
        return [m.strip() for m in merged if m.strip()]

    def _apply_overlap(self, pieces: list[str]) -> list[str]:
        if self.chunk_overlap == 0 or len(pieces) <= 1:
            return pieces
        overlapped = [pieces[0]]
        for i in range(1, len(pieces)):
            prev_words = pieces[i - 1].split()
            prefix = " ".join(prev_words[-self.chunk_overlap :]) if prev_words else ""
            combined = f"{prefix} {pieces[i]}".strip() if prefix else pieces[i]
            overlapped.append(combined)
        return overlapped

    def chunk_document(self, doc: Document) -> list[Chunk]:
        pieces = self._split_recursive(doc.content, self.SEPARATORS)
        pieces = self._apply_overlap(pieces)
        chunks: list[Chunk] = []
        cursor = 0
        for idx, text in enumerate(pieces):
            pos = doc.content.find(text[:30], max(0, cursor - 200))
            start_char = pos if pos != -1 else cursor
            end_char = min(len(doc.content), start_char + len(text))
            cursor = end_char
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.doc_id}::rec_{idx}",
                    doc_id=doc.doc_id,
                    text=text,
                    index=idx,
                    start_char=start_char,
                    end_char=end_char,
                    token_count=estimate_tokens(text),
                    metadata={"title": doc.title, "strategy": self.name},
                )
            )
        return chunks


class SentenceChunker(BaseChunker):
    """Groups complete sentences up to chunk_size with trailing sentence overlap."""

    name = "sentence"

    def chunk_document(self, doc: Document) -> list[Chunk]:
        sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", doc.content.strip()) if s.strip()]
        if not sentences:
            return []

        chunks: list[Chunk] = []
        current: list[str] = []
        current_tokens = 0
        idx = 0

        for sent in sentences:
            s_toks = estimate_tokens(sent)
            if current and current_tokens + s_toks > self.chunk_size:
                text = " ".join(current)
                chunks.append(
                    Chunk(
                        chunk_id=f"{doc.doc_id}::sent_{idx}",
                        doc_id=doc.doc_id,
                        text=text,
                        index=idx,
                        start_char=0,
                        end_char=len(text),
                        token_count=estimate_tokens(text),
                        metadata={"title": doc.title, "strategy": self.name},
                    )
                )
                idx += 1
                # Retain trailing sentences fitting within chunk_overlap
                overlap_sents: list[str] = []
                overlap_toks = 0
                for prev_s in reversed(current):
                    pt = estimate_tokens(prev_s)
                    if overlap_toks + pt <= self.chunk_overlap:
                        overlap_sents.insert(0, prev_s)
                        overlap_toks += pt
                    else:
                        break
                current = overlap_sents
                current_tokens = overlap_toks

            current.append(sent)
            current_tokens += s_toks

        if current:
            text = " ".join(current)
            chunks.append(
                Chunk(
                    chunk_id=f"{doc.doc_id}::sent_{idx}",
                    doc_id=doc.doc_id,
                    text=text,
                    index=idx,
                    start_char=0,
                    end_char=len(text),
                    token_count=estimate_tokens(text),
                    metadata={"title": doc.title, "strategy": self.name},
                )
            )
        return chunks


class MarkdownHeaderChunker(BaseChunker):
    """Splits Markdown by heading sections and preserves header hierarchy context."""

    name = "markdown"

    def chunk_document(self, doc: Document) -> list[Chunk]:
        lines = doc.content.splitlines()
        sections: list[tuple[str, str]] = []
        header_stack: list[tuple[int, str]] = []
        buffer: list[str] = []

        def flush() -> None:
            if buffer:
                prefix = " > ".join(h for _, h in header_stack)
                body = "\n".join(buffer).strip()
                if body:
                    sections.append((prefix, body))
                buffer.clear()

        for line in lines:
            m = re.match(r"^(#{1,6})\s+(.*)$", line.strip())
            if m:
                flush()
                level = len(m.group(1))
                title = m.group(2).strip()
                header_stack = [(lvl, h) for lvl, h in header_stack if lvl < level]
                header_stack.append((level, title))
            else:
                buffer.append(line)
        flush()

        if not sections:
            return RecursiveCharacterChunker(self.chunk_size, self.chunk_overlap).chunk_document(doc)

        fallback = RecursiveCharacterChunker(self.chunk_size, self.chunk_overlap)
        chunks: list[Chunk] = []
        idx = 0
        for header_path, body in sections:
            full_text = f"[{header_path}]\n{body}" if header_path else body
            if estimate_tokens(full_text) <= self.chunk_size:
                chunks.append(
                    Chunk(
                        chunk_id=f"{doc.doc_id}::md_{idx}",
                        doc_id=doc.doc_id,
                        text=full_text,
                        index=idx,
                        start_char=0,
                        end_char=len(full_text),
                        token_count=estimate_tokens(full_text),
                        metadata={"title": doc.title, "header": header_path, "strategy": self.name},
                    )
                )
                idx += 1
            else:
                sub_doc = Document(doc_id=doc.doc_id, title=doc.title, content=body)
                for sub in fallback.chunk_document(sub_doc):
                    prefixed = f"[{header_path}]\n{sub.text}" if header_path else sub.text
                    chunks.append(
                        Chunk(
                            chunk_id=f"{doc.doc_id}::md_{idx}",
                            doc_id=doc.doc_id,
                            text=prefixed,
                            index=idx,
                            start_char=sub.start_char,
                            end_char=sub.end_char,
                            token_count=estimate_tokens(prefixed),
                            metadata={"title": doc.title, "header": header_path, "strategy": self.name},
                        )
                    )
                    idx += 1
        return chunks


CHUNKER_REGISTRY: dict[str, type[BaseChunker]] = {
    "fixed": FixedWordChunker,
    "recursive": RecursiveCharacterChunker,
    "sentence": SentenceChunker,
    "markdown": MarkdownHeaderChunker,
}


def build_chunker(name: str, chunk_size: int, chunk_overlap: int) -> BaseChunker:
    if name not in CHUNKER_REGISTRY:
        raise ValueError(f"Unknown chunker '{name}'. Choose from: {sorted(CHUNKER_REGISTRY)}")
    return CHUNKER_REGISTRY[name](chunk_size=chunk_size, chunk_overlap=chunk_overlap)
