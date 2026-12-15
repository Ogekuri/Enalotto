#!/usr/bin/env python3
## @file execute.py
# @brief Application command `execute`: acquire the draw statistics, rank
#        the ninety numbers, and deliver the selection through Pushover.
# @details Orchestrates the dedicated components (DES-085): reads the
#          Pushover credentials and priority from the global configuration
#          (REQ-058) and refuses unset credentials before any network
#          access (REQ-059); downloads both statistics tables (CTN-015);
#          ranks the freshly downloaded data
#          (DES-087); posts the notification (REQ-072, REQ-073); and
#          reports the outcome on stdout only after Pushover accepts it
#          (REQ-075, REQ-076). Every failure exits 1 with exactly one
#          `Error:` diagnostic on stderr.
import sys
import time

from enalotto import config, datasets, pushover, ranking

## @brief Positional command token dispatched by `core.main` (REQ-056,
#        A-14) and listed first in the help screen (REQ-057).
EXECUTE_COMMAND_TOKEN: str = "execute"

## @brief Canonical token of the Pushover schema section (REQ-053).
_SECTION_TOKEN: str = "pushover"
## @brief Canonical token of the Pushover application token parameter.
_TOKEN_PARAM_TOKEN: str = "token"
## @brief Canonical token of the Pushover user key parameter.
_USER_PARAM_TOKEN: str = "user"
## @brief Canonical token of the Pushover priority parameter.
_PRIORITY_PARAM_TOKEN: str = "priority"
## @brief Credentials that must be non-empty before any HTTPS request
#        (REQ-059).
_CREDENTIAL_PARAM_TOKENS: tuple[str, ...] = (
    _TOKEN_PARAM_TOKEN,
    _USER_PARAM_TOKEN,
)
## @brief Local-date format of the notification title (REQ-073).
_TITLE_DATE_FORMAT: str = "%Y-%m-%d"
## @brief Notification title template (REQ-073, A-15).
_TITLE_TEMPLATE: str = "Estrazione del {date}"
## @brief Separator joining the selected numbers in the message (REQ-073).
_NUMBER_SEPARATOR: str = " "
## @brief stdout line reporting the selection (REQ-075).
_SELECTION_LINE_TEMPLATE: str = "Selected numbers: {numbers}"
## @brief stdout line confirming the accepted notification (REQ-075).
_CONFIRMATION_LINE: str = "Pushover notification sent."


def load_credentials() -> pushover.Credentials:
    """@brief Resolve the Pushover credentials from the configuration.

    @details An absent configuration file resolves to every schema default
             (REQ-058); a present file loads strictly, so malformed or
             schema-invalid content raises. Every parameter resolves
             through the schema so absent entries default (REQ-052).
    @return {pushover.Credentials} Resolved token, user, and priority.
    @throws {config.ConfigError} On unreadable, malformed, or
            schema-invalid configuration content.
    @satisfies REQ-058
    """
    path = config.config_path()
    payload = config.load_strict() if path.exists() else {}
    section = config.section(_SECTION_TOKEN)
    if section is None:
        raise config.ConfigError(
            f"unknown configuration section {_SECTION_TOKEN!r}"
        )
    values = {
        param.token: config.get_value(
            payload, config.resolve_segments(f"{section.token}:{param.token}")
        )
        for param in section.params
    }
    return pushover.Credentials(
        token=values[_TOKEN_PARAM_TOKEN],
        user=values[_USER_PARAM_TOKEN],
        priority=values[_PRIORITY_PARAM_TOKEN],
    )


def validate_credentials(credentials: pushover.Credentials) -> None:
    """@brief Reject credentials holding an unset token or user key.

    @details The diagnostic names every unset credential with its
             canonical path and the matching `--set` command (REQ-059).
    @param credentials {pushover.Credentials} Resolved credentials.
    @return {None}
    @throws {config.ConfigError} When the token or the user key is empty.
    @satisfies REQ-059
    """
    unset = [
        token
        for token in _CREDENTIAL_PARAM_TOKENS
        if not getattr(credentials, token)
    ]
    if unset:
        paths = ", ".join(f"{_SECTION_TOKEN}:{token}" for token in unset)
        commands = ", ".join(
            f"--set {_SECTION_TOKEN}:{token} <{token.upper()}>" for token in unset
        )
        raise config.ConfigError(
            f"unset Pushover credentials: {paths}; configure them with {commands}"
        )


def compose_notification(selection: list[int], date_text: str) -> tuple[str, str]:
    """@brief Build the notification title and message (REQ-073).

    @details Title is `Estrazione del <date>` (A-15); message joins the
             numbers with single spaces in the given descending rank order
             (REQ-071, REQ-073).
    @param selection {list[int]} Selected numbers in descending rank order.
    @param date_text {str} Local date rendered as `YYYY-MM-DD`.
    @return {tuple[str, str]} Notification title and message.
    @satisfies REQ-073
    """
    title = _TITLE_TEMPLATE.format(date=date_text)
    message = _NUMBER_SEPARATOR.join(str(number) for number in selection)
    return title, message


def _local_date() -> str:
    """@brief Render the local date of the notification title (REQ-073).

    @return {str} Local date shaped `YYYY-MM-DD`.
    """
    return time.strftime(_TITLE_DATE_FORMAT)


def cmd_execute() -> int:
    """@brief Execute the application command `execute`.

    @details Flow: load credentials -> reject unset credentials -> download
             the delay and the frequency statistics -> rank -> select ->
             post the notification -> report on stdout. The selection and
             the confirmation print only after Pushover accepts, so a
             failed run prints nothing on stdout (REQ-075, REQ-076); every
             failure prints one `Error:` diagnostic on stderr and exits 1
             (REQ-059, REQ-063, REQ-074).
    @return {int} 0 after Pushover accepts the notification; 1 on any
            failure.
    @satisfies PRJ-011 REQ-056 REQ-059 REQ-063 REQ-074 REQ-075 REQ-076
               DES-085
    """
    try:
        credentials = load_credentials()
        validate_credentials(credentials)
        delays = datasets.fetch_delay_statistics()
        frequencies = datasets.fetch_frequency_statistics()
        selection = ranking.select(ranking.compute_ranks(delays, frequencies))
        title, message = compose_notification(selection, _local_date())
        pushover.send_notification(credentials, title, message)
    except (
        config.ConfigError,
        datasets.DatasetError,
        pushover.PushoverError,
        ValueError,
    ) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    print(_SELECTION_LINE_TEMPLATE.format(numbers=message))
    print(_CONFIRMATION_LINE)
    return 0
