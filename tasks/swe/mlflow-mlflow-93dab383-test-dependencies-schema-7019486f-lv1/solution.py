#!/usr/bin/env python3
from __future__ import annotations

import shutil
from pathlib import Path


INPUT_REPO = Path("../environment/data/repo")
OUTPUT_REPO = Path("repo")

DEPENDENCIES_SCHEMAS = '''from __future__ import annotations

import logging
import warnings
from contextlib import contextmanager
from dataclasses import dataclass, field
from enum import Enum
from typing import Any

_logger = logging.getLogger(__name__)


class DependenciesSchemasType(Enum):
    RETRIEVERS = "retrievers"


def set_retriever_schema(
    *,
    primary_key: str,
    text_column: str,
    doc_uri: str | None = None,
    other_columns: list[str] | None = None,
    name: str | None = "retriever",
):
    warnings.warn(
        "set_retriever_schema is deprecated and will be removed in a future version.",
        category=FutureWarning,
        stacklevel=2,
    )
    retriever_schemas = globals().get(DependenciesSchemasType.RETRIEVERS.value, [])
    normalized_other_columns = other_columns or []
    existing_schema = next(
        (schema for schema in retriever_schemas if schema["name"] == name),
        None,
    )
    if existing_schema is not None:
        unchanged = (
            existing_schema["primary_key"] == primary_key
            and existing_schema["text_column"] == text_column
            and existing_schema["doc_uri"] == doc_uri
            and existing_schema["other_columns"] == normalized_other_columns
        )
        if unchanged:
            return
        _logger.warning(
            f"A retriever schema with the name '{name}' already exists. "
            "Overriding the existing schema."
        )
        existing_schema.update(
            {
                "primary_key": primary_key,
                "text_column": text_column,
                "doc_uri": doc_uri,
                "other_columns": normalized_other_columns,
            }
        )
    else:
        retriever_schemas.append(
            {
                "name": name,
                "primary_key": primary_key,
                "text_column": text_column,
                "doc_uri": doc_uri,
                "other_columns": normalized_other_columns,
            }
        )
    globals()[DependenciesSchemasType.RETRIEVERS.value] = retriever_schemas


def _get_retriever_schema():
    return [
        RetrieverSchema(
            name=schema["name"],
            primary_key=schema["primary_key"],
            text_column=schema["text_column"],
            doc_uri=schema.get("doc_uri"),
            other_columns=schema.get("other_columns", []),
        )
        for schema in globals().get(DependenciesSchemasType.RETRIEVERS.value, [])
    ]


def _clear_retriever_schema():
    globals().pop(DependenciesSchemasType.RETRIEVERS.value, None)


def _clear_dependencies_schemas():
    _clear_retriever_schema()


@contextmanager
def _get_dependencies_schemas():
    try:
        yield DependenciesSchemas(retriever_schemas=_get_retriever_schema())
    finally:
        _clear_dependencies_schemas()


@dataclass
class RetrieverSchema:
    name: str
    primary_key: str
    text_column: str
    doc_uri: str | None = None
    other_columns: list[str] = field(default_factory=list)
    type: DependenciesSchemasType = field(
        init=False,
        default=DependenciesSchemasType.RETRIEVERS,
    )

    def __post_init__(self):
        self.other_columns = self.other_columns or []

    def to_dict(self):
        return {
            self.type.value: [
                {
                    "name": self.name,
                    "primary_key": self.primary_key,
                    "text_column": self.text_column,
                    "doc_uri": self.doc_uri,
                    "other_columns": self.other_columns,
                }
            ]
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]):
        return cls(
            name=data["name"],
            primary_key=data["primary_key"],
            text_column=data["text_column"],
            doc_uri=data.get("doc_uri"),
            other_columns=data.get("other_columns", []),
        )


@dataclass
class DependenciesSchemas:
    retriever_schemas: list[RetrieverSchema] = field(default_factory=list)

    def to_dict(self):
        if not self.retriever_schemas:
            return None
        return {
            "dependencies_schemas": {
                DependenciesSchemasType.RETRIEVERS.value: [
                    schema.to_dict()[DependenciesSchemasType.RETRIEVERS.value][0]
                    for schema in self.retriever_schemas
                ]
            }
        }
'''


def main() -> None:
    if not INPUT_REPO.exists():
        raise FileNotFoundError(f"Missing repo fixture at {INPUT_REPO.resolve()}")
    if OUTPUT_REPO.exists():
        shutil.rmtree(OUTPUT_REPO)
    shutil.copytree(INPUT_REPO, OUTPUT_REPO)
    shutil.rmtree(OUTPUT_REPO / "tests", ignore_errors=True)

    mlflow_pkg = OUTPUT_REPO / "mlflow"
    models_pkg = mlflow_pkg / "models"
    mlflow_pkg.mkdir(parents=True, exist_ok=True)
    models_pkg.mkdir(parents=True, exist_ok=True)
    (mlflow_pkg / "__init__.py").write_text("", encoding="utf-8")
    (models_pkg / "__init__.py").write_text(
        "from . import dependencies_schemas\n"
        "from .dependencies_schemas import set_retriever_schema\n"
        "__all__ = ['dependencies_schemas', 'set_retriever_schema']\n",
        encoding="utf-8",
    )
    (models_pkg / "dependencies_schemas.py").write_text(
        DEPENDENCIES_SCHEMAS,
        encoding="utf-8",
    )
    print(f"Wrote repaired MLflow fixture to {OUTPUT_REPO}")


if __name__ == "__main__":
    main()
