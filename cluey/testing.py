from typing import IO, Any, Mapping, Optional, Sequence, Union
import shlex
from unittest import mock

import typer.testing
from typer.testing import CliRunner as TyperCliRunner

from .cli import ClueyTyper


class CliRunner(TyperCliRunner):
    """
    A test runner for Cluey apps.

    It runs the command from `ClueyTyper.getcommand`, which includes the app's flags (e.g. ``--version``).
    """

    def invoke(  # type: ignore[override]
        self,
        app: ClueyTyper,
        args: Optional[Union[str, Sequence[str]]] = None,
        input: Optional[Union[bytes, str, IO[Any]]] = None,
        env: Optional[Mapping[str, str]] = None,
        catch_exceptions: bool = True,
        color: bool = False,
        **extra: Any,
    ):
        # Ensure stable, no-color environment so Rich/Typer don't add styling
        default_env = {"NO_COLOR": "1", "TERM": "dumb", "COLUMNS": "120"}
        merged_env = {**default_env, **(env or {})}

        if isinstance(args, str):
            # Split like a shell, so quoted arguments stay together (as Click's and Typer's runners do)
            args = shlex.split(args)

        # Typer's runner builds the command with `typer.main.get_command`, which every version of
        # `typer.testing` calls through its module-level `_get_command`. Give it the patched command instead.
        command = app.getcommand()
        with mock.patch.object(typer.testing, "_get_command", lambda _app: command):
            return super().invoke(
                app,
                args=args,
                input=input,
                env=merged_env,
                catch_exceptions=catch_exceptions,
                color=color,
                **extra,
            )
