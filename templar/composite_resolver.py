"""
A lightweight object to manage multiple PathResolvers that each have a
different dataclass registered to them.
"""

from pathlib import Path
from typing import Optional

from templar.error import ResolveError
from templar.path_template import ContextT
from templar.path_resolver import PathResolver
from templar.path_resolver import StrToNormalizerMapping

BasePathMapping = dict[str, str]
"""Base path name to path template."""


class CompositeResolver(object):
    """
    Manages multiple PathResolvers for different context types.

    Allows registration and resolution of path templates across multiple
    context dataclasses without needing separate resolver instances. Routes
    operations to the appropriate resolver based on context type.

    Supports shared base paths across context types. Base lookup checks the
    current context's templates first, then falls back to global bases.
    """

    def __init__(
        self,
        variables: Optional[dict[str, str]] = None,
        normalizers: Optional[StrToNormalizerMapping] = None,
    ) -> None:
        self._registry: dict[type, PathResolver] = {}
        self._template_groups: dict[str, dict] = {}
        self._global_bases: BasePathMapping = {}
        self.variables = variables or {}
        self.normalizers = normalizers or {}

    def from_dict(self, data: dict[str, dict]) -> None:
        """
        Load named groups of PathResolver templates from a dictionary.

        Loading configuration does not require the context types to exist yet.
        Call register() later with a context type and group name to bind and
        load that group's templates. The reserved "global" group defines base
        paths that configured templates can reference by name.

        Args:
            data (dict[str, dict]): Mapping of group names to PathResolver
                template dictionaries.

        The dictionary should have the format:
        {
            "global": {
                "projects": "V:/projects"
            },
            "vfx": {
                "show": "V:/shows/<show>",
                "shot": {
                    "pattern": "seq/<seq>/<shot>",
                    "base": "show"
                }
            }
        }
        """
        for name, pattern in data.get("global", {}).items():
            self.register_global_base(name, pattern)

        self._template_groups.update(
            {name: templates for name, templates in data.items() if name != "global"}
        )

    def register_global_base(self, name: str, pattern: str) -> None:
        """
        Register a global base path shared across all context types.

        Global bases are used when a context does not contain a template with
        the requested base name.

        Args:
            name (str): Global base identifier (e.g., "studio_root").
            pattern (str): Path pattern with <token> placeholders.
        """
        self._global_bases[name] = pattern

    def register(
        self,
        context_type: type[ContextT],
        name: str,
        pattern: Optional[str] = None,
        base: Optional[str] = None,
    ) -> None:
        """
        Register a configured template group or a path template.

        Creates a PathResolver for the context type if one doesn't exist, then
        loads the configured group identified by name when pattern is omitted.
        When pattern is provided, registers a single template as before.

        Args:
            context_type (type[ContextT]): The dataclass type this template applies to.
            name (str): Configured group name when pattern is omitted, otherwise
                the template identifier.
            pattern (Optional[str]): Path pattern with <token> placeholders.
            base (Optional[str]): Optional name of base template to extend
                within the same context type. Falls back to a global base when
                the name is not found in the context.
        """
        resolver = self._get_or_create_resolver(context_type)

        if pattern is None:
            if base is not None:
                raise ResolveError(
                    "base cannot be used when registering a template group"
                )
            if name not in self._template_groups:
                raise ResolveError(f"Template group '{name}' is not configured")
            for template_name, value in self._template_groups[name].items():
                if isinstance(value, str):
                    self.register(context_type, template_name, value)
                elif isinstance(value, dict):
                    self.register(
                        context_type,
                        template_name,
                        value["pattern"],
                        base=value.get("base"),
                    )
            return

        if base and base not in resolver.templates and base in self._global_bases:
            pattern = f"{self._global_bases[base]}/{pattern}"
            base = None

        resolver.register(name, pattern, base=base)

    def _get_or_create_resolver(
        self, context_type: type[ContextT]
    ) -> PathResolver[ContextT]:
        if context_type not in self._registry:
            self._registry[context_type] = PathResolver(
                context_type, variables=self.variables, normalizers=self.normalizers
            )
        return self._registry[context_type]

    def resolve(self, name: str, context: ContextT) -> Path:
        """
        Resolve a template by name using the context's type.

        Args:
            name (str): Template name.
            context (ContextT): Context instance with values.
        Returns:
            Path: Formatted path.
        """
        resolver = self._registry[type(context)]
        return resolver.resolve(name, context)

    def resolve_any(
        self, context: ContextT, prefer: Optional[list[str]] = None
    ) -> Optional[Path]:
        """
        Find and resolve the first matching template for the context's type.

        Args:
            context (ContextT): Context instance with values.
            prefer (Optional[list[str]]): Optional ordered list of template names to try first.
        Returns:
            Path: Formatted path from first matching template, or None.
        """
        resolver = self._registry[type(context)]
        return resolver.resolve_any(context, prefer)

    def find_matches(self, context: ContextT) -> list[str]:
        """
        Find all templates that can be formatted with the given context.

        Args:
            context (ContextT): Context instance to check.
        Returns:
            list[str]: Names of matching templates.
        """
        resolver = self._registry[type(context)]
        return resolver.find_matches(context)

    def parse_path(
        self, context_type: type[ContextT], path: Path
    ) -> Optional[ContextT]:
        """
        Parse a path into a context instance using registered templates.

        Args:
            context_type (type[ContextT]): Dataclass type to parse into.
            path (Path): File path to parse.
        Returns:
            ContextT: Context with extracted values, or None if no match.
        Raises:
            ResolveError: If context_type has no registered templates.
        """
        if context_type not in self._registry:
            raise ResolveError(
                f"Context type {context_type} is not currently registered!"
            )

        resolver = self._registry[context_type]
        return resolver.parse_path(path)

    def get_resolver_for(self, context_type: type[ContextT]) -> PathResolver:
        """
        Returns the specific path resolver the composite resolver is using for
        the given dataclass type.

        Args:
            context_type (type[ContextT]): The dataclass type to get the tracked
                path resolver for.
        Returns:
            PathResolver: The requested path resolver.
        Raises:
            ResolveError: If context_type is not registered.
        """
        if context_type in self._registry:
            return self._registry[context_type]

        raise ResolveError(f"{context_type} is not registered in CompositeResolver.")
