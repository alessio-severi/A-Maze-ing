# Copyright (C) 2026 Alessio Severi
# SPDX-License-Identifier: GPL-3.0-only

"""Exceptions raised by ``nio``.

The classes are declared as follows::

    ConfigFormatError(Exception)
    ConfigKeyError(ConfigFormatError)
    ConfigValueError(ConfigFormatError)

Consequently, ``except ConfigFormatError`` catches every error about the
configuration that ``nio`` reports explicitly.
"""


class ConfigFormatError(Exception):
    """Base exception for configuration format errors.

    Every error about the configuration that ``nio`` reports explicitly
    derives from this class. It is also raised on its own when a line of the
    configuration file does not have the form ``KEY=VALUE``.
    """


class ConfigKeyError(ConfigFormatError):
    """Raised when a configuration key is unknown or missing.

    It is a ``ConfigFormatError``.
    """


class ConfigValueError(ConfigFormatError):
    """Raised when a configuration value is not valid.

    It is a ``ConfigFormatError``. It is raised for an invalid colour, an
    invalid figure size or an output file name that does not end in ``.txt``.
    """
