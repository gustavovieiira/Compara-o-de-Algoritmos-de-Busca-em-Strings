from __future__ import annotations

import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import Any, TextIO

from search_app.domain import SearchResult

try:
    from opentelemetry import metrics, trace
    from opentelemetry.sdk.metrics import MeterProvider
    from opentelemetry.sdk.metrics.export import ConsoleMetricExporter, PeriodicExportingMetricReader
    from opentelemetry.sdk.resources import Resource
    from opentelemetry.sdk.trace import TracerProvider
    from opentelemetry.sdk.trace.export import ConsoleSpanExporter, SimpleSpanProcessor

    OTEL_AVAILABLE = True
except Exception:  # pragma: no cover - exercised when optional dependency is missing
    metrics = None
    trace = None
    MeterProvider = None
    ConsoleMetricExporter = None
    PeriodicExportingMetricReader = None
    Resource = None
    TracerProvider = None
    ConsoleSpanExporter = None
    SimpleSpanProcessor = None
    OTEL_AVAILABLE = False


class NoopInstrument:
    def add(self, *_args: Any, **_kwargs: Any) -> None:
        return None

    def record(self, *_args: Any, **_kwargs: Any) -> None:
        return None


class NoopSpan:
    def __enter__(self) -> "NoopSpan":
        return self

    def __exit__(self, *_args: Any) -> None:
        return None

    def set_attribute(self, *_args: Any, **_kwargs: Any) -> None:
        return None

    def record_exception(self, *_args: Any, **_kwargs: Any) -> None:
        return None


class NoopTracer:
    def start_as_current_span(self, *_args: Any, **_kwargs: Any) -> NoopSpan:
        return NoopSpan()


@dataclass
class Observability:
    logger: logging.Logger
    tracer: Any
    execution_counter: Any
    duration_histogram: Any
    found_counter: Any
    metrics_path: Path
    enabled: bool
    _handles: list[TextIO]

    def record_result(self, result: SearchResult) -> None:
        payload = result.to_dict()
        self.metrics_path.parent.mkdir(parents=True, exist_ok=True)
        with self.metrics_path.open("a", encoding="utf-8") as file:
            file.write(json.dumps(payload, ensure_ascii=True) + "\n")

        attributes = {
            "algorithm": result.algorithm,
            "dataset": result.dataset,
            "found": result.found,
        }
        self.execution_counter.add(1, attributes)
        self.duration_histogram.record(result.elapsed_ms, attributes)
        if result.found:
            self.found_counter.add(1, attributes)

        self.logger.info("search_result", extra={"search_result": payload})

    def shutdown(self) -> None:
        global _GLOBAL_OBSERVABILITY

        if OTEL_AVAILABLE:
            try:
                trace_provider = trace.get_tracer_provider()
                if hasattr(trace_provider, "shutdown"):
                    trace_provider.shutdown()
                else:
                    trace_provider.force_flush()
            except Exception:
                pass
            try:
                meter_provider = metrics.get_meter_provider()
                if hasattr(meter_provider, "shutdown"):
                    meter_provider.shutdown()
                else:
                    meter_provider.force_flush()
            except Exception:
                pass

        _GLOBAL_OBSERVABILITY = None

        for handle in self._handles:
            try:
                handle.flush()
                handle.close()
            except Exception:
                pass


class JsonLogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": self.formatTime(record, "%Y-%m-%dT%H:%M:%S"),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        search_result = getattr(record, "search_result", None)
        if search_result is not None:
            payload["search_result"] = search_result

        if OTEL_AVAILABLE:
            try:
                span = trace.get_current_span()
                span_context = span.get_span_context()
                if span_context.is_valid:
                    payload["trace_id"] = format(span_context.trace_id, "032x")
                    payload["span_id"] = format(span_context.span_id, "016x")
            except Exception:
                pass

        return json.dumps(payload, ensure_ascii=True)


_GLOBAL_OBSERVABILITY: Observability | None = None


def configure_observability(monitoring_dir: str | Path = "monitoring") -> Observability:
    global _GLOBAL_OBSERVABILITY

    if _GLOBAL_OBSERVABILITY is not None:
        return _GLOBAL_OBSERVABILITY

    base_dir = Path(monitoring_dir)
    logs_dir = base_dir / "logs"
    metrics_dir = base_dir / "metrics"
    traces_dir = base_dir / "traces"
    for directory in (logs_dir, metrics_dir, traces_dir):
        directory.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger("search_app")
    logger.setLevel(logging.INFO)
    logger.propagate = False
    logger.handlers.clear()

    log_handler = logging.FileHandler(logs_dir / "application.log", encoding="utf-8")
    log_handler.setFormatter(JsonLogFormatter())
    logger.addHandler(log_handler)

    handles: list[TextIO] = []
    tracer: Any = NoopTracer()
    execution_counter: Any = NoopInstrument()
    duration_histogram: Any = NoopInstrument()
    found_counter: Any = NoopInstrument()
    enabled = False

    if OTEL_AVAILABLE:
        try:
            resource = Resource.create({"service.name": "search-observability-app"})

            trace_provider = TracerProvider(resource=resource)
            trace_file = (traces_dir / "traces.jsonl").open("a", encoding="utf-8")
            handles.append(trace_file)
            trace_provider.add_span_processor(SimpleSpanProcessor(ConsoleSpanExporter(out=trace_file)))
            trace.set_tracer_provider(trace_provider)
            tracer = trace.get_tracer("search_app")

            metric_file = (metrics_dir / "otel_metrics.jsonl").open("a", encoding="utf-8")
            handles.append(metric_file)
            metric_reader = PeriodicExportingMetricReader(
                ConsoleMetricExporter(out=metric_file),
                export_interval_millis=60_000,
            )
            metrics.set_meter_provider(MeterProvider(resource=resource, metric_readers=[metric_reader]))
            meter = metrics.get_meter("search_app")
            execution_counter = meter.create_counter(
                "search.executions",
                description="Numero de execucoes por algoritmo.",
            )
            duration_histogram = meter.create_histogram(
                "search.duration_ms",
                unit="ms",
                description="Tempo total de execucao da busca.",
            )
            found_counter = meter.create_counter(
                "search.found",
                description="Numero de buscas com alvo encontrado.",
            )
            enabled = True
        except Exception as exc:
            logger.warning("opentelemetry_setup_failed", extra={"search_result": {"error": str(exc)}})

    _GLOBAL_OBSERVABILITY = Observability(
        logger=logger,
        tracer=tracer,
        execution_counter=execution_counter,
        duration_histogram=duration_histogram,
        found_counter=found_counter,
        metrics_path=metrics_dir / "search_runs.jsonl",
        enabled=enabled,
        _handles=handles,
    )
    return _GLOBAL_OBSERVABILITY
