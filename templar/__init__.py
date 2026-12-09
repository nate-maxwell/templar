"""
Templar - Type-safe path templating for production pipelines.

This module provides a lightweight templating system for building and parsing
file paths using strongly-typed dataclass contexts. Define path templates with
token placeholders, then generate paths from context values or parse existing
paths back into structured data.
"""

from templar.query import Query
from templar.query import CachedQuery
from templar.query import TwoTierCachedQuery
from templar.query import LazyQuery
from templar.composite_resolver import CompositeResolver
from templar.path_resolver import PathResolver
from templar.path_template import PathTemplate
from templar.path_template import ContextT
