"""Custom error classes for edge cases in the path templating system."""


class ParseError(Exception):
    """Raise when a template is unable to parse a path."""


class FormatError(Exception):
    """Raise when a template is unable to format data into a path."""


class TemplateNotFound(Exception):
    """Raise when a template cannot be found."""


class ResolveError(Exception):
    """Raise when a template reference can not be resolved."""


class NormalizeError(Exception):
    """Raise when a template token cannot be normalized."""
