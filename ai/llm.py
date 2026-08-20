"""
ai/llm.py

Provider-agnostic LLM abstraction. NOT active in Phase 1 — this is a
placeholder so the architecture is ready for Phase 4, when the parser
gets an LLM-backed alternative that still outputs the same Intent shape
and still goes through core/router.py's validation before anything
executes. The LLM will never call tools directly.
"""

from __future__ import annotations

from abc import ABC, abstractmethod


class LLMProvider(ABC):
    """Base interface every AI provider must implement.

    Concrete providers (OpenAI, Anthropic, etc.) will subclass this in a
    later phase. Keeping the interface abstract now means we don't lock
    the project into one provider before the user has chosen one.
    """

    @abstractmethod
    def generate_response(self, prompt: str) -> str:
        """Return a text completion for the given prompt."""
        raise NotImplementedError
