"""Distributed tracing utilities."""

import functools
from typing import Any, Callable, TypeVar, ParamSpec

from opentelemetry import trace
from opentelemetry.trace import Status, StatusCode

P = ParamSpec("P")
R = TypeVar("R")


def trace_operation(
    operation_name: str | None = None,
    attributes: dict[str, Any] | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Decorator to trace an operation.

    Args:
        operation_name: Name of the operation (defaults to function name)
        attributes: Additional attributes to add to the span

    Returns:
        Decorated function
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            tracer = trace.get_tracer(__name__)
            span_name = operation_name or func.__name__

            with tracer.start_as_current_span(span_name) as span:
                # Add attributes
                if attributes:
                    for key, value in attributes.items():
                        span.set_attribute(key, value)

                # Add function info
                span.set_attribute("code.function", func.__name__)
                span.set_attribute("code.filepath", func.__code__.co_filename)

                try:
                    result = func(*args, **kwargs)
                    span.set_status(Status(StatusCode.OK))
                    return result
                except Exception as e:
                    span.set_status(Status(StatusCode.ERROR, str(e)))
                    span.record_exception(e)
                    raise

        return wrapper

    return decorator


async def trace_async_operation(
    operation_name: str | None = None,
    attributes: dict[str, Any] | None = None,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """
    Decorator to trace an async operation.

    Args:
        operation_name: Name of the operation (defaults to function name)
        attributes: Additional attributes to add to the span

    Returns:
        Decorated async function
    """

    def decorator(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            tracer = trace.get_tracer(__name__)
            span_name = operation_name or func.__name__

            with tracer.start_as_current_span(span_name) as span:
                # Add attributes
                if attributes:
                    for key, value in attributes.items():
                        span.set_attribute(key, value)

                # Add function info
                span.set_attribute("code.function", func.__name__)
                span.set_attribute("code.filepath", func.__code__.co_filename)

                try:
                    result = await func(*args, **kwargs)
                    span.set_status(Status(StatusCode.OK))
                    return result
                except Exception as e:
                    span.set_status(Status(StatusCode.ERROR, str(e)))
                    span.record_exception(e)
                    raise

        return wrapper

    return decorator


class TracingContext:
    """Context manager for manual span creation."""

    def __init__(self, operation_name: str, **attributes: Any) -> None:
        """
        Initialize tracing context.

        Args:
            operation_name: Name of the operation
            **attributes: Span attributes
        """
        self.operation_name = operation_name
        self.attributes = attributes
        self.tracer = trace.get_tracer(__name__)
        self.span: trace.Span | None = None

    def __enter__(self) -> trace.Span:
        """Enter context and start span."""
        self.span = self.tracer.start_span(self.operation_name)

        # Set attributes
        for key, value in self.attributes.items():
            self.span.set_attribute(key, value)

        return self.span

    def __exit__(self, exc_type: Any, exc_val: Any, exc_tb: Any) -> None:
        """Exit context and end span."""
        if self.span:
            if exc_type is not None:
                self.span.set_status(Status(StatusCode.ERROR, str(exc_val)))
                self.span.record_exception(exc_val)
            else:
                self.span.set_status(Status(StatusCode.OK))

            self.span.end()


def add_span_attributes(**attributes: Any) -> None:
    """
    Add attributes to the current span.

    Args:
        **attributes: Attributes to add
    """
    current_span = trace.get_current_span()
    for key, value in attributes.items():
        current_span.set_attribute(key, value)


def add_span_event(name: str, attributes: dict[str, Any] | None = None) -> None:
    """
    Add an event to the current span.

    Args:
        name: Event name
        attributes: Event attributes
    """
    current_span = trace.get_current_span()
    current_span.add_event(name, attributes=attributes or {})


# Common span attribute names
class SpanAttributes:
    """Standard span attribute names."""

    # Document attributes
    DOCUMENT_ID = "document.id"
    DOCUMENT_TYPE = "document.type"
    DOCUMENT_NAME = "document.name"
    DOCUMENT_SIZE = "document.size_bytes"
    DOCUMENT_PAGE_COUNT = "document.page_count"

    # Tenant attributes
    TENANT_ID = "tenant.id"

    # Extraction attributes
    EXTRACTION_ID = "extraction.id"
    EXTRACTION_METHOD = "extraction.method"
    EXTRACTION_CONFIDENCE = "extraction.confidence"
    FIELDS_EXTRACTED = "extraction.fields_count"

    # AI attributes
    AI_MODEL = "ai.model"
    AI_PROVIDER = "ai.provider"
    AI_TOKENS = "ai.tokens"

    # Processing attributes
    WORKFLOW_ID = "workflow.id"
    WORKFLOW_TYPE = "workflow.type"
    PROCESSING_DURATION_MS = "processing.duration_ms"

    # Error attributes
    ERROR_TYPE = "error.type"
    ERROR_MESSAGE = "error.message"
