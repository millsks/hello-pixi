#!/usr/bin/env python3
"""Script to update recipe.yaml with dependencies from pyproject.toml"""

import re
import sys
import yaml
from pathlib import Path

# Try to import tomllib (Python 3.11+) or fallback to tomli
try:
    import tomllib
except ImportError:
    try:
        import tomli as tomllib
    except ImportError:
        print("Error: Need tomllib (Python 3.11+) or tomli package to parse TOML files")
        print("Install with: pixi add --feature build tomli")
        sys.exit(1)

def update_recipe():
    # Read pyproject.toml using proper TOML parser
    pyproject_path = Path('pyproject.toml')
    with open(pyproject_path, 'rb') as f:
        pyproject = tomllib.load(f)
    
    # Extract the project name
    project_name = pyproject.get('project', {}).get('name', 'unknown-project')

    # Extract Python version requirement from project.requires-python
    python_requirement = pyproject.get('project', {}).get('requires-python', '>=3.12')

    # Normalize the Python version specifier for conda
    python_conda_spec = f"python {python_requirement}"
    
    # Extract runtime dependencies
    runtime_dependencies = pyproject.get('project', {}).get('dependencies', [])
    
    # Extract build dependencies from tool.pixi.feature.build.dependencies
    build_dependencies_dict = pyproject.get('tool', {}).get('pixi', {}).get('feature', {}).get('build', {}).get('dependencies', {})
    # Get just the package names (keys of the dict)
    build_dependencies = list(build_dependencies_dict.keys())
    
    # Extract host dependencies from tool.pixi.host-dependencies
    host_dependencies_dict = pyproject.get('tool', {}).get('pixi', {}).get('host-dependencies', {})
    # Get just the package names (keys of the dict)
    host_dependencies = list(host_dependencies_dict.keys())
    
    print(f"Updating recipe for project: {project_name}")
    print(f"Found Python requirement: {python_conda_spec}")
    print(f"Found runtime dependencies: {runtime_dependencies}")
    print(f"Found build dependencies: {build_dependencies}")
    print(f"Found host dependencies: {host_dependencies}")
    
    # Read recipe.yaml using PyYAML
    recipe_path = Path('recipe/recipe.yaml')
    with open(recipe_path, 'r') as f:
        recipe = yaml.safe_load(f)

    # Ensure requirements section exists and is not None
    if 'requirements' not in recipe or recipe['requirements'] is None:
        recipe['requirements'] = {}
    
    if 'build' not in recipe['requirements']:
        recipe['requirements']['build'] = []

    if 'host' not in recipe['requirements']:
        recipe['requirements']['host'] = []

    if 'run' not in recipe['requirements']:
        recipe['requirements']['run'] = []

    # Update build requirements - filter out packages that shouldn't be in conda build
    build_deps_list = []
    for dep in build_dependencies:
        # Skip packages that aren't needed in conda recipe build or are runtime tools
        if dep not in ['pip', 'rattler-build', 'pyyaml', 'tomli']:
            build_deps_list.append(dep)
    
    recipe['requirements']['build'] = build_deps_list
    
    # Update host requirements - use dependencies from tool.pixi.host-dependencies
    host_deps_list = [python_conda_spec] + host_dependencies
    recipe['requirements']['host'] = host_deps_list

    # Update run requirements - start with Python version from pyproject.toml
    runtime_deps_list = [python_conda_spec] + runtime_dependencies
    recipe['requirements']['run'] = runtime_deps_list

    # Write back to recipe.yaml using PyYAML
    with open(recipe_path, 'w') as f:
        yaml.dump(recipe, f, default_flow_style=False, sort_keys=False, indent=2)

    print(f"Updated recipe.yaml with {len(build_deps_list)} build dependencies, {len(host_deps_list)} host dependencies, and {len(runtime_deps_list)} runtime dependencies")
    print(f"Python requirement set to: {python_conda_spec}")

if __name__ == '__main__':
    update_recipe()
