import ast
import inspect
from importlib import import_module
from pathlib import Path

import pytest
import yaml

from ansible_collections.oxlorg.opnsense.plugins.module_utils.test.util_pytest import log_test

COLLECTION = Path(__file__).parents[3]
PKG = 'ansible_collections.oxlorg.opnsense.plugins'
MULTI_MODULES = sorted(p.stem for p in (COLLECTION / 'plugins' / 'modules').glob('*_multi.py'))


def _action_group_members() -> set:
    with open(COLLECTION / 'meta' / 'runtime.yml', 'r', encoding='utf-8') as f:
        groups = yaml.safe_load(f)['action_groups']

    return {m for members in groups.values() for m in members if isinstance(m, str)}


def _entry_class(module: str) -> type:
    tree = ast.parse((COLLECTION / 'plugins' / 'modules' / f'{module}.py').read_text(encoding='utf-8'))
    obj = None
    for node in ast.walk(tree):
        if isinstance(node, ast.keyword) and node.arg == 'obj':
            obj = node.value.id

    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and obj in [a.name for a in node.names]:
            return getattr(import_module(node.module), obj)

    raise AssertionError(f"{module} passes no 'obj' to module_multi_wrapper")


@pytest.mark.parametrize('module', MULTI_MODULES)
def test_multi_module_in_action_group(module):
    log_test(f'multi-module-group-{module}')
    # module_defaults on group/oxlorg.opnsense.all only reach modules listed in a group
    assert f'oxlorg.opnsense.{module}' in _action_group_members()


@pytest.mark.parametrize('module', MULTI_MODULES)
def test_multi_module_entry_class_accepts_multi(module):
    log_test(f'multi-module-class-{module}')
    import_module(f'{PKG}.modules.{module}')
    params = inspect.signature(_entry_class(module).__init__).parameters
    assert 'multi' in params
    assert 'fail' in params
