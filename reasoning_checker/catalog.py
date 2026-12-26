"""Dynamic loader for FAILURE_MODES.md (F01-F41) so the catalog stays in sync with the repo."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Iterable

from pydantic import BaseModel

from .models import LayerType

_SECTION_TO_LAYER: dict[str, tuple[LayerType, str]] = {
    "A": ("discovery", "FN"),
    "B": ("verification", "FP"),
    "C": ("structural", "both"),
    "D": ("aggregation", "both"),
}

_HEADER_RE = re.compile(r"^##\s+([A-D])\.\s+(.+)$")
# Matches both:
#   - **F06.** **Incomplete mental models / failure to iterate.** ...
#   - **F36. Context-bound correction / failure of structural transfer.** ...
_ITEM_RE = re.compile(
    r"^-\s+\*\*(F\d{2})\.\*\*\s+\*\*(.+?)\.\*\*\s*(.*)$"
    r"|^-\s+\*\*(F\d{2})\.\s+(.+?)\.\*\*\s*(.*)$"
)
_RATIONALE_RE = re.compile(r"^\s+-\s+\*\*Priority rationale:\*\*\s*(.+)$")
_CHECK_RE = re.compile(r"\*\*Check:\*\*\s*(.+?)(?=\s*\*\*Priority:\*\*|\s*\*[^*]+\*\s*$|$)")
_PRIORITY_INLINE_RE = re.compile(r"\((lower|higher|both)\)\s*$")


class FailureMode(BaseModel):
    """Structured entry parsed from FAILURE_MODES.md."""

    id: str
    title: str
    section_code: str
    layer: LayerType
    primary_harm: str
    description: str
    check: str = ""
    priority_rationale: str = ""


class FailureModeCatalog:
    """Queryable collection of all catalogued scientific reasoning failure modes."""

    def __init__(self, modes: Iterable[FailureMode], source_path: Path | None = None) -> None:
        self._modes: dict[str, FailureMode] = {m.id: m for m in modes}
        self.source_path = source_path

    def __len__(self) -> int:
        return len(self._modes)

    def __contains__(self, mode_id: str) -> bool:
        return mode_id in self._modes

    def get(self, mode_id: str) -> FailureMode | None:
        return self._modes.get(mode_id.upper())

    def all(self) -> list[FailureMode]:
        return sorted(self._modes.values(), key=lambda m: int(m.id[1:]))

    def by_layer(self, layer: LayerType) -> list[FailureMode]:
        return [m for m in self.all() if m.layer == layer]

    def search(self, query: str) -> list[FailureMode]:
        q = query.strip().lower()
        if not q:
            return self.all()
        return [
            m
            for m in self.all()
            if q in m.id.lower()
            or q in m.title.lower()
            or q in m.description.lower()
            or q in m.check.lower()
        ]

    def format_for_prompt(self, layers: Iterable[LayerType] | None = None) -> str:
        """Compact catalog representation suitable for long-context LLM prompts."""
        allowed = set(layers) if layers is not None else None
        lines: list[str] = []
        for m in self.all():
            if allowed is not None and m.layer not in allowed:
                continue
            check_part = f" Check: {m.check}" if m.check else ""
            lines.append(
                f"- {m.id} [{m.layer}/{m.primary_harm}] {m.title}: {m.description}{check_part}"
            )
        return "\n".join(lines)


def find_failure_modes_file() -> Path:
    """Locate FAILURE_MODES.md relative to this package or current working directory."""
    candidates = [
        Path(__file__).resolve().parent.parent / "FAILURE_MODES.md",
        Path.cwd() / "FAILURE_MODES.md",
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError(
        "Could not locate FAILURE_MODES.md. Expected it at repository root."
    )


def parse_failure_modes(markdown_text: str, source_path: Path | None = None) -> FailureModeCatalog:
    """Parse FAILURE_MODES.md into a validated FailureModeCatalog."""
    modes: list[FailureMode] = []
    current_section: str | None = None
    last_mode: FailureMode | None = None

    for raw_line in markdown_text.splitlines():
        line = raw_line.rstrip()
        header_match = _HEADER_RE.match(line)
        if header_match:
            current_section = header_match.group(1)
            last_mode = None
            continue

        if current_section is None:
            continue

        if line.startswith("## "):
            # Left sections A-D (e.g. Reporting template)
            current_section = None
            last_mode = None
            continue

        item_match = _ITEM_RE.match(line)
        if item_match:
            if item_match.group(1):
                mode_id, raw_title, rest = (
                    item_match.group(1),
                    item_match.group(2),
                    item_match.group(3),
                )
            else:
                mode_id, raw_title, rest = (
                    item_match.group(4),
                    item_match.group(5),
                    item_match.group(6),
                )

            layer, default_harm = _SECTION_TO_LAYER[current_section]
            primary_harm = default_harm
            title = raw_title.strip()

            inline_prio = _PRIORITY_INLINE_RE.search(title)
            if inline_prio:
                tag = inline_prio.group(1)
                if tag == "lower":
                    primary_harm = "FN"
                elif tag == "higher":
                    primary_harm = "FP"
                else:
                    primary_harm = "both"
                title = title[: inline_prio.start()].strip()

            check_text = ""
            description = rest.strip()
            check_match = _CHECK_RE.search(description)
            if check_match:
                check_text = check_match.group(1).strip()
                description = description[: check_match.start()].strip()

            mode = FailureMode(
                id=mode_id,
                title=title,
                section_code=current_section,
                layer=layer,
                primary_harm=primary_harm,
                description=description,
                check=check_text,
            )
            modes.append(mode)
            last_mode = mode
            continue

        rationale_match = _RATIONALE_RE.match(line)
        if rationale_match and last_mode is not None:
            last_mode.priority_rationale = rationale_match.group(1).strip()

    return FailureModeCatalog(modes, source_path=source_path)


def load_default_catalog(path: Path | None = None) -> FailureModeCatalog:
    """Load FAILURE_MODES.md from the default repo location or an explicit path."""
    target = path or find_failure_modes_file()
    return parse_failure_modes(target.read_text(encoding="utf-8"), source_path=target)
