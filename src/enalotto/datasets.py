#!/usr/bin/env python3
## @file datasets.py
# @brief Acquisition, structural parsing, validation, and persistence of
#        the SuperEnalotto draw statistics tables.
# @details Downloads two HTML pages over HTTPS (REQ-060, REQ-061) with the
#          hardcoded timeout (CTN-015), parses the data rows of each
#          statistics table with the standard-library HTML parser without
#          depending on CSS class names (DES-088), validates that every
#          number from 1 to 90 carries two integer values (REQ-062,
#          REQ-063), and persists each validated table as a
#          `number;value;value` CSV copy under the application cache
#          directory through an atomic replace (REQ-064..REQ-066).
#          Persisted copies are never read back (DES-087).
import http.client
import os
import re
import urllib.error
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

from enalotto import config

## @brief HTTPS endpoint of the delay statistics table (REQ-060, CTN-015).
DELAY_STATISTICS_ENDPOINT: str = (
    "https://www.estrazioninumerilotto.com/"
    "numeri_ritardatari_superenalotto.php"
)
## @brief HTTPS endpoint of the frequency statistics table (REQ-061).
FREQUENCY_STATISTICS_ENDPOINT: str = (
    "https://www.estrazioninumerilotto.com/"
    "frequenze_numeri_superenalotto.php"
)
## @brief File name of the persisted delay table copy (REQ-064).
DELAY_DATASET_FILE_NAME: str = "numeri_ritardatari_superenalotto.csv"
## @brief File name of the persisted frequency table copy (REQ-064).
FREQUENCY_DATASET_FILE_NAME: str = "frequenze_numeri_superenalotto.csv"
## @brief Cache directory segments relative to `$HOME` (DES-007
#        consistency with the version-check cache).
_CACHE_DIR_SEGMENTS: tuple[str, ...] = (".cache", "enalotto")
## @brief Lowest number covered by the statistics tables (REQ-062).
LOWEST_NUMBER: int = 1
## @brief Highest number covered by the statistics tables (REQ-062).
HIGHEST_NUMBER: int = 90
## @brief Column separator of the persisted CSV copies (REQ-065).
_CSV_SEPARATOR: str = ";"
## @brief Cells of one data row: the number plus two value cells.
_ROW_CELL_COUNT: int = 3
## @brief Exact integer cell pattern of the number column.
_INTEGER_CELL: re.Pattern[str] = re.compile(r"\s*(\d+)\s*")
## @brief Leading-integer extraction of one value cell (REQ-062).
_LEADING_INTEGER: re.Pattern[str] = re.compile(r"\s*(\d+)")
## @brief HTTP client identification sent to the statistics endpoints.
_USER_AGENT: str = "enalotto"
## @brief Hardcoded HTTPS timeout of every statistics request in seconds
#        (CTN-015).
HTTP_TIMEOUT_SECONDS: int = 10
## @brief Transport failures converted into `DatasetError`.
_TRANSPORT_ERRORS: tuple[type[BaseException], ...] = (
    urllib.error.URLError,
    TimeoutError,
    OSError,
    http.client.HTTPException,
)


class DatasetError(Exception):
    """@brief Statistics acquisition failure carrying a user-facing diagnostic."""


class _TableRowCollector(HTMLParser):
    """@brief Collect the stripped text of every cell of every table row.

    @details Internal worker of `parse_statistics_table`; markup outside
             `<tr>`, `<td>`, and `<th>` is ignored, character references
             are converted, and an unclosed cell or row is implicitly
             closed when its successor starts.
    """

    def __init__(self) -> None:
        """@brief Initialize the collector with no rows."""
        super().__init__(convert_charrefs=True)
        self.rows: list[list[str]] = []
        self._row: list[str] | None = None
        self._cell: list[str] | None = None

    def _close_cell(self) -> None:
        """@brief Append the open cell, if any, to the open row."""
        if self._cell is not None and self._row is not None:
            self._row.append("".join(self._cell).strip())
        self._cell = None

    def _close_row(self) -> None:
        """@brief Append the open row, if any, to the collected rows."""
        self._close_cell()
        if self._row is not None:
            self.rows.append(self._row)
        self._row = None

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        """@brief Open a row or a cell, implicitly closing the predecessor.

        @param tag {str} Lower-case start tag name.
        @param attrs {list[tuple[str, str | None]]} Tag attributes; unused.
        @return {None}
        """
        if tag == "tr":
            self._close_row()
            self._row = []
        elif tag in ("td", "th") and self._row is not None:
            self._close_cell()
            self._cell = []

    def handle_endtag(self, tag: str) -> None:
        """@brief Close the open cell or row named by the end tag.

        @param tag {str} Lower-case end tag name.
        @return {None}
        """
        if tag in ("td", "th"):
            self._close_cell()
        elif tag == "tr":
            self._close_row()

    def handle_data(self, data: str) -> None:
        """@brief Accumulate text inside the open cell.

        @param data {str} Text node content.
        @return {None}
        """
        if self._cell is not None:
            self._cell.append(data)


def parse_statistics_table(html: str) -> dict[int, tuple[int, int]]:
    """@brief Parse one statistics table into its number mapping.

    @details Selects structurally every three-cell row whose first cell
             is exactly a number from 1 to 90; header rows, rows with a
             different cell count, and out-of-range numbers are ignored
             (DES-088). Each value cell contributes its leading integer,
             so parenthesized percentages are ignored (REQ-062). Raises
             when a selected row holds a non-numeric value cell or when
             any number from 1 to 90 is missing (REQ-063). Complexity:
             O(S) over the HTML size S.
    @param html {str} HTML document holding the statistics table.
    @return {dict[int, tuple[int, int]]} Number to its two values, keyed
            in ascending number order.
    @throws {DatasetError} On a non-numeric value cell or a missing
            number.
    @satisfies REQ-062 REQ-063 DES-088
    """
    collector = _TableRowCollector()
    collector.feed(html)
    collector.close()
    table: dict[int, tuple[int, int]] = {}
    for row in collector.rows:
        if len(row) != _ROW_CELL_COUNT:
            continue
        number_match = _INTEGER_CELL.fullmatch(row[0])
        if number_match is None:
            continue
        number = int(number_match.group(1))
        if not LOWEST_NUMBER <= number <= HIGHEST_NUMBER or number in table:
            continue
        values: list[int] = []
        for cell in row[1:]:
            value_match = _LEADING_INTEGER.match(cell)
            if value_match is None:
                raise DatasetError(
                    f"statistics table holds a non-numeric value cell for "
                    f"number {number}: {cell!r}"
                )
            values.append(int(value_match.group(1)))
        table[number] = (values[0], values[1])
    missing = [
        number
        for number in range(LOWEST_NUMBER, HIGHEST_NUMBER + 1)
        if number not in table
    ]
    if missing:
        raise DatasetError(
            f"statistics table lacks numbers {missing}"
        )
    return dict(sorted(table.items()))


def _download(url: str) -> str:
    """@brief GET one HTTPS document and decode it as UTF-8.

    @param url {str} Hardcoded HTTPS endpoint (CTN-015).
    @return {str} Decoded document body.
    @throws {DatasetError} On HTTP, network, timeout, transport, or
            decoding failure; the message carries the endpoint and the
            reason.
    @satisfies REQ-060 REQ-061 REQ-063 CTN-015
    """
    request = urllib.request.Request(url, headers={"User-Agent": _USER_AGENT})
    try:
        with urllib.request.urlopen(  # nosec B310 - hardcoded HTTPS endpoints (REQ-060, REQ-061).
            request, timeout=HTTP_TIMEOUT_SECONDS
        ) as response:
            return response.read().decode("utf-8")
    except (*_TRANSPORT_ERRORS, ValueError) as error:
        raise DatasetError(f"cannot download {url}: {error}") from error


def cache_directory() -> Path:
    """@brief Resolve the absolute application cache directory from `$HOME`.

    @details Prefers the `HOME` environment variable (CTN-008
             consistency); falls back to `Path.home()` when unset. Does
             not create directories.
    @return {Path} Absolute `$HOME/.cache/enalotto` directory path.
    @satisfies REQ-064 DES-007
    """
    if "HOME" in os.environ:
        base = Path(os.environ["HOME"])
    else:
        base = Path.home()
    return base.joinpath(*_CACHE_DIR_SEGMENTS)


def format_csv(table: dict[int, tuple[int, int]]) -> str:
    """@brief Render one validated table as the persisted CSV text.

    @details One `number;value;value` line per number in ascending order,
             each terminated by a newline (REQ-065).
    @param table {dict[int, tuple[int, int]]} Number to its two values.
    @return {str} CSV document text.
    @satisfies REQ-065
    """
    return "".join(
        f"{number}{_CSV_SEPARATOR}{values[0]}{_CSV_SEPARATOR}{values[1]}\n"
        for number, values in sorted(table.items())
    )


def _persist(file_name: str, table: dict[int, tuple[int, int]]) -> None:
    """@brief Atomically replace one persisted dataset copy.

    @details Writes the formatted table through `config.atomic_write_text`
             so the previous copy survives any failure and the replacement
             is complete or absent (REQ-066).
    @param file_name {str} Data set copy file name under the cache directory.
    @param table {dict[int, tuple[int, int]]} Validated table.
    @return {None}
    @throws {DatasetError} When the write fails.
    @satisfies REQ-064 REQ-066
    """
    path = cache_directory().joinpath(file_name)
    try:
        config.atomic_write_text(path, format_csv(table))
    except config.ConfigError as error:
        raise DatasetError(f"cannot persist {path}: {error}") from error


def _fetch(endpoint: str, file_name: str) -> dict[int, tuple[int, int]]:
    """@brief Download, validate, and persist one statistics table.

    @details The ranking input is the freshly downloaded in-memory table
             (DES-087); persistence happens only after validation.
    @param endpoint {str} Hardcoded HTTPS endpoint.
    @param file_name {str} Persisted copy file name.
    @return {dict[int, tuple[int, int]]} Validated number mapping.
    @throws {DatasetError} On download, parse, or persistence failure.
    @satisfies REQ-060 REQ-061 REQ-064 REQ-066 DES-087
    """
    table = parse_statistics_table(_download(endpoint))
    _persist(file_name, table)
    return table


def fetch_delay_statistics() -> dict[int, tuple[int, int]]:
    """@brief Acquire the delay statistics table.

    @details Downloads `DELAY_STATISTICS_ENDPOINT` with the hardcoded
             timeout and persists the validated table as
             `DELAY_DATASET_FILE_NAME` (REQ-060, REQ-064). Each number maps
             to `(current delay, historical maximum delay)`.
    @return {dict[int, tuple[int, int]]} Number to its delay values.
    @throws {DatasetError} On download, parse, or persistence failure.
    @satisfies REQ-060 REQ-063 REQ-064 CTN-015
    """
    return _fetch(DELAY_STATISTICS_ENDPOINT, DELAY_DATASET_FILE_NAME)


def fetch_frequency_statistics() -> dict[int, tuple[int, int]]:
    """@brief Acquire the frequency statistics table.

    @details Downloads `FREQUENCY_STATISTICS_ENDPOINT` with the hardcoded
             timeout and persists the validated table as
             `FREQUENCY_DATASET_FILE_NAME` (REQ-061, REQ-064). Each number
             maps to `(total frequency, frequency over the last 100 draws)`.
    @return {dict[int, tuple[int, int]]} Number to its frequency values.
    @throws {DatasetError} On download, parse, or persistence failure.
    @satisfies REQ-061 REQ-063 REQ-064 CTN-015
    """
    return _fetch(FREQUENCY_STATISTICS_ENDPOINT, FREQUENCY_DATASET_FILE_NAME)
