#!/usr/bin/env python3
## @file ranking.py
# @brief Pure ranking of the ninety numbers from in-memory draw
#        statistics.
# @details Implements the index arithmetic of the `execute` command
#          (DES-086): every input series is min-max normalized onto the
#          per-mille scale (REQ-067); the delay gap (REQ-068) and the
#          frequency gap (REQ-069) derive from the raw and normalized
#          series; the rank is the floor of the mean of four equally
#          weighted indexes (REQ-070); the selection keeps the seven
#          highest ranks in descending rank order, breaking ties by the
#          smaller number (REQ-071).
#          With min-max normalization the delay index and the delay-gap
#          index are complementary (their sum is SCALE or SCALE - 1),
#          leaving the floor rounding and the frequency indexes to drive
#          the rank. No network, filesystem, or clock access occurs.
from collections.abc import Mapping
from dataclasses import dataclass

## @brief Shape of one statistics series: number -> (current, historical)
#        or number -> (total, recent) values.
Series = Mapping[int, tuple[int, int]]

## @brief Shape of the ranking result: number -> rank record.
Ranks = Mapping[int, "Rank"]

## @brief Upper bound of every normalized index (per-mille scale).
SCALE: int = 1000

## @brief Number of numbers returned by the selection (REQ-071).
SELECTION_SIZE: int = 7

## @brief Count of equally weighted indexes summed into one rank.
_INDEX_COUNT: int = 4


@dataclass(frozen=True)
class Rank:
    """@brief Ranking record of one number.

    @details Every index lies in `[0, SCALE]`; `value` is the rank
             driving the selection order (REQ-070).
    """

    ## @brief Ranked number.
    number: int
    ## @brief Normalized current delay (REQ-067).
    delay_index: int
    ## @brief Normalized frequency over the last 100 draws (REQ-067).
    recent_frequency_index: int
    ## @brief Normalized delay gap (REQ-068).
    delay_gap_index: int
    ## @brief Normalized frequency gap (REQ-069).
    frequency_gap_index: int
    ## @brief Rank of the number (REQ-070).
    value: int


def normalize(values: Mapping[int, int]) -> dict[int, int]:
    """@brief Min-max normalize one series onto the per-mille scale.

    @details Computes `SCALE * (value - minimum) // (maximum - minimum)`
             with integer floor division; a constant series (maximum
             equals minimum) normalizes every value to 0 (REQ-067). An
             empty series yields an empty mapping.
    @param values {Mapping[int, int]} Number to raw value.
    @return {dict[int, int]} Number to normalized index in `[0, SCALE]`.
    @satisfies REQ-067
    """
    if not values:
        return {}
    low = min(values.values())
    high = max(values.values())
    if high == low:
        return {number: 0 for number in values}
    span = high - low
    return {
        number: SCALE * (value - low) // span
        for number, value in values.items()
    }


def compute_ranks(delays: Series, frequencies: Series) -> dict[int, Rank]:
    """@brief Compute the rank of every number from both statistics series.

    @details `delays` maps each number to `(current delay, historical
             maximum delay)`; `frequencies` maps each number to
             `(total frequency, frequency over the last 100 draws)`. The
             delay gap is the highest current delay over all numbers
             minus the current delay of the number (REQ-068); the
             frequency gap is the normalized total frequency minus the
             normalized recent frequency (REQ-069); the rank is
             `(delay index + (SCALE - recent frequency index) + delay gap
             index + frequency gap index) // 4` (REQ-070). The historical
             maximum delay is carried by the series but is not a ranking
             input. Complexity: O(N) over the N ranked numbers.
    @param delays {Series} Delay statistics per number.
    @param frequencies {Series} Frequency statistics per number.
    @return {dict[int, Rank]} Rank record per number, keyed in ascending
            number order.
    @throws {ValueError} When both series do not cover the same numbers.
    @satisfies REQ-067 REQ-068 REQ-069 REQ-070 DES-086
    """
    if delays.keys() != frequencies.keys():
        raise ValueError(
            "delay and frequency statistics must cover the same numbers"
        )
    numbers = sorted(delays)
    current_delay = {number: delays[number][0] for number in numbers}
    total_frequency = {number: frequencies[number][0] for number in numbers}
    recent_frequency = {number: frequencies[number][1] for number in numbers}
    delay_index = normalize(current_delay)
    total_frequency_index = normalize(total_frequency)
    recent_frequency_index = normalize(recent_frequency)
    highest_current_delay = max(current_delay.values())
    delay_gap_index = normalize(
        {
            number: highest_current_delay - current_delay[number]
            for number in numbers
        }
    )
    frequency_gap_index = normalize(
        {
            number: total_frequency_index[number] - recent_frequency_index[number]
            for number in numbers
        }
    )
    ranks: dict[int, Rank] = {}
    for number in numbers:
        value = (
            delay_index[number]
            + (SCALE - recent_frequency_index[number])
            + delay_gap_index[number]
            + frequency_gap_index[number]
        ) // _INDEX_COUNT
        ranks[number] = Rank(
            number=number,
            delay_index=delay_index[number],
            recent_frequency_index=recent_frequency_index[number],
            delay_gap_index=delay_gap_index[number],
            frequency_gap_index=frequency_gap_index[number],
            value=value,
        )
    return ranks


def select(ranks: Ranks, size: int = SELECTION_SIZE) -> list[int]:
    """@brief Select the numbers holding the highest ranks.

    @details Orders by rank descending, breaking ties by the smaller
             number, and keeps the first `size` entries in that order
             (REQ-071). Complexity: O(N log N).
    @param ranks {Ranks} Rank record per number.
    @param size {int} Number of numbers to select; defaults to 7.
    @return {list[int]} Selected numbers in descending rank order with
            ties placing the smaller number first; fewer than `size`
            entries when fewer numbers are ranked.
    @satisfies REQ-071
    """
    ordered = sorted(
        ranks.values(), key=lambda rank: (-rank.value, rank.number)
    )
    return [rank.number for rank in ordered[:size]]
