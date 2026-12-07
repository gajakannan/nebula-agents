"""Shared test setup for the KG tooling suite."""
import os

# These tests exercise this repository's own graph and tooling. An ambient product
# selection exported in a developer's shell must not redirect them to another
# product; tests that need an explicit root set it themselves.
os.environ.pop("NEBULA_PRODUCT_ROOT", None)
