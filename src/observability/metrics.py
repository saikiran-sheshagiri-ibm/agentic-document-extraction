"""Metrics collection and monitoring."""

import time
from contextlib import contextmanager
from typing import Any, Iterator
from collections import defaultdict
from datetime import datetime

from opentelemetry import metrics
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics.export import PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from azure.monitor.opentelemetry.exporter import AzureMonitorMetricExporter

from src.config.settings import get_settings


class MetricsCollector:
    """Collector for application metrics."""

    def __init__(self) -> None:
        """Initialize metrics collector."""
        self._counters: dict[str, int] = defaultdict(int)
        self._gauges: dict[str, float] = {}
        self._histograms: dict[str, list[float]] = defaultdict(list)
        self._timers: dict[str, list[float]] = defaultdict(list)

    def increment_counter(self, name: str, value: int = 1, tags: dict[str, str] | None = None) -> None:
        """
        Increment a counter metric.

        Args:
            name: Metric name
            value: Increment value
            tags: Optional tags
        """
        key = self._make_key(name, tags)
        self._counters[key] += value

    def set_gauge(self, name: str, value: float, tags: dict[str, str] | None = None) -> None:
        """
        Set a gauge metric.

        Args:
            name: Metric name
            value: Gauge value
            tags: Optional tags
        """
        key = self._make_key(name, tags)
        self._gauges[key] = value

    def record_histogram(self, name: str, value: float, tags: dict[str, str] | None = None) -> None:
        """
        Record a histogram value.

        Args:
            name: Metric name
            value: Value to record
            tags: Optional tags
        """
        key = self._make_key(name, tags)
        self._histograms[key].append(value)

    def record_timer(self, name: str, duration_ms: float, tags: dict[str, str] | None = None) -> None:
        """
        Record a timer value.

        Args:
            name: Metric name
            duration_ms: Duration in milliseconds
            tags: Optional tags
        """
        key = self._make_key(name, tags)
        self._timers[key].append(duration_ms)

    @contextmanager
    def timer(self, name: str, tags: dict[str, str] | None = None) -> Iterator[None]:
        """
        Context manager for timing operations.

        Args:
            name: Metric name
            tags: Optional tags

        Yields:
            None
        """
        start_time = time.time()
        try:
            yield
        finally:
            duration_ms = (time.time() - start_time) * 1000
            self.record_timer(name, duration_ms, tags)

    def _make_key(self, name: str, tags: dict[str, str] | None) -> str:
        """Create a key from name and tags."""
        if not tags:
            return name
        tag_str = ",".join(f"{k}={v}" for k, v in sorted(tags.items()))
        return f"{name}[{tag_str}]"

    def get_counter(self, name: str, tags: dict[str, str] | None = None) -> int:
        """Get current counter value."""
        key = self._make_key(name, tags)
        return self._counters.get(key, 0)

    def get_gauge(self, name: str, tags: dict[str, str] | None = None) -> float | None:
        """Get current gauge value."""
        key = self._make_key(name, tags)
        return self._gauges.get(key)

    def get_histogram_stats(self, name: str, tags: dict[str, str] | None = None) -> dict[str, float] | None:
        """Get histogram statistics."""
        key = self._make_key(name, tags)
        values = self._histograms.get(key)

        if not values:
            return None

        return {
            "count": len(values),
            "sum": sum(values),
            "min": min(values),
            "max": max(values),
            "avg": sum(values) / len(values),
        }

    def reset(self) -> None:
        """Reset all metrics."""
        self._counters.clear()
        self._gauges.clear()
        self._histograms.clear()
        self._timers.clear()


# Singleton instance
_metrics_collector: MetricsCollector | None = None


def get_metrics_collector() -> MetricsCollector:
    """
    Get singleton metrics collector instance.

    Returns:
        MetricsCollector instance
    """
    global _metrics_collector
    if _metrics_collector is None:
        _metrics_collector = MetricsCollector()
    return _metrics_collector


def setup_metrics() -> MeterProvider:
    """
    Configure OpenTelemetry metrics with Azure Monitor.

    Returns:
        MeterProvider instance
    """
    settings = get_settings()

    # Create resource with service information
    resource = Resource.create(
        {
            "service.name": "agentic-document-extraction",
            "service.version": "0.1.0",
            "deployment.environment": settings.environment,
        }
    )

    # Create meter provider
    if settings.applicationinsights_connection_string:
        azure_exporter = AzureMonitorMetricExporter(
            connection_string=settings.applicationinsights_connection_string
        )
        reader = PeriodicExportingMetricReader(azure_exporter, export_interval_millis=60000)
        meter_provider = MeterProvider(resource=resource, metric_readers=[reader])
    else:
        meter_provider = MeterProvider(resource=resource)

    # Set global meter provider
    metrics.set_meter_provider(meter_provider)

    return meter_provider


def get_meter(name: str) -> metrics.Meter:
    """
    Get a meter instance for a module.

    Args:
        name: Meter name (typically __name__)

    Returns:
        Meter instance
    """
    return metrics.get_meter(name)


# Standard metrics names
class MetricNames:
    """Standard metric names for the application."""

    # Document processing
    DOCUMENTS_UPLOADED = "documents.uploaded"
    DOCUMENTS_PROCESSED = "documents.processed"
    DOCUMENTS_FAILED = "documents.failed"
    PROCESSING_DURATION_MS = "processing.duration.ms"

    # Extraction
    EXTRACTIONS_COMPLETED = "extractions.completed"
    EXTRACTIONS_FAILED = "extractions.failed"
    EXTRACTION_CONFIDENCE = "extraction.confidence"
    FIELDS_EXTRACTED = "fields.extracted"

    # Validation
    VALIDATIONS_PASSED = "validations.passed"
    VALIDATIONS_FAILED = "validations.failed"

    # API
    API_REQUESTS = "api.requests"
    API_ERRORS = "api.errors"
    API_LATENCY_MS = "api.latency.ms"

    # System
    SYSTEM_ERRORS = "system.errors"
    RETRIES = "retries"
