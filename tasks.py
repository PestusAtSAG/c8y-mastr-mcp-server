import glob
import os
import sys
from datetime import datetime
from dunamai import Version
from invoke import task
import re

import microservice_util as ms_util


def read_file(fn):
    with open(fn, 'rt') as fp:
        return fp.readline().strip()


def write_file(fn, text):
    with open(fn, 'wt') as fp:
        fp.write(text)


MICROSERVICE_NAME = read_file('MICROSERVICE_NAME')
ISOLATION = read_file('ISOLATION')


def resolve_version():
    """Resolve a version string from the latest git tag."""
    version = Version.from_any_vcs()
    result = version.base
    if version.distance:
        result = result + '-c' + str(version.distance).rjust(2, '0')
    if version.dirty:
        result = result + datetime.now().strftime('-r%y%m%d%H%M')
    return result


@task(help={
    'name': "Microservice name (must conform to Cumulocity naming rules).",
    'isolation': "Isolation level: MULTI_TENANT or PER_TENANT.",
})
def init(c, name=None, isolation=None):
    """Init the microservice project with name and isolation level."""
    if name and not re.match(r'[a-zA-Z]+[a-zA-Z0-9\-]+', name):
        print(f"Name '{name}' does not conform to Cumulocity naming standards.", file=sys.stderr)
        exit(2)
    if isolation and isolation not in ['MULTI_TENANT', 'PER_TENANT']:
        print(f"Isolation level '{isolation}' is invalid.", file=sys.stderr)
        exit(2)
    if name:
        write_file('MICROSERVICE_NAME', name)
        print(f'New microservice name: {name}')
    if isolation:
        write_file('ISOLATION', isolation)
        print(f'New isolation level: {isolation}')


@task
def show_version(_):
    """Print the version string inferred from the last git tag."""
    print(resolve_version())


@task(help={
    'name': f"Microservice name. Defaults to '{MICROSERVICE_NAME}'.",
    'version': "Version string. Defaults to a value derived from the last git tag.",
    'isolation': f"Isolation level. Defaults to '{ISOLATION}'.",
})
def build_ms(c, name=MICROSERVICE_NAME, version=None, isolation=ISOLATION):
    """Build a Cumulocity microservice ZIP archive for upload."""
    version = version or resolve_version()
    c.run(f'./build.sh {name} {version} {isolation}')


@task(help={'name': f"Microservice name. Defaults to '{MICROSERVICE_NAME}'."})
def register_ms(_, name=MICROSERVICE_NAME):
    """Register a microservice at Cumulocity."""
    try:
        ms_util.register_microservice(name)
    except ValueError:
        print(f"Microservice '{name}' appears to be already registered.")


@task(help={'name': f"Microservice name. Defaults to '{MICROSERVICE_NAME}'."})
def deregister_ms(_, name=MICROSERVICE_NAME):
    """Deregister a microservice from Cumulocity."""
    try:
        ms_util.unregister_microservice(name)
    except LookupError:
        print(f"Microservice '{name}' appears not to be registered.")


@task(help={'name': f"Microservice name. Defaults to '{MICROSERVICE_NAME}'."})
def update_ms(_, name=MICROSERVICE_NAME):
    """Update microservice required roles at Cumulocity."""
    try:
        ms_util.update_microservice(name)
    except LookupError:
        print(f"Microservice '{name}' appears not to be registered.")


@task(help={'name': f"Microservice name. Defaults to '{MICROSERVICE_NAME}'."})
def get_credentials(_, name=MICROSERVICE_NAME):
    """Print bootstrap credentials of a registered microservice."""
    _, tenant, user, password = ms_util.get_bootstrap_credentials(name)
    print(f"Tenant:    {tenant}\nUsername:  {user}\nPassword:  {password}")


@task(help={'name': f"Microservice name. Defaults to '{MICROSERVICE_NAME}'."})
def create_env(_, name=MICROSERVICE_NAME):
    """Write bootstrap credentials to .env-ms for local testing."""
    base_url, tenant, user, password = ms_util.get_bootstrap_credentials(name)
    with open('.env-ms', 'w', encoding='UTF-8') as f:
        f.write(f'C8Y_BASEURL={base_url}\n'
                f'C8Y_BOOTSTRAP_TENANT={tenant}\n'
                f'C8Y_BOOTSTRAP_USER={user}\n'
                f'C8Y_BOOTSTRAP_PASSWORD={password}\n')
    print("Written to .env-ms")
