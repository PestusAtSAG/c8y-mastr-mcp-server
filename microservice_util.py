import json

from dotenv import load_dotenv

from c8y_api.app import SimpleCumulocityApp
from c8y_api.model import Application


def register_microservice(name: str):
    """Register a microservice at Cumulocity.

    Connection information is read from a .env file in the working directory.
    """
    load_dotenv()
    c8y = SimpleCumulocityApp()

    if c8y.applications.get_all(name=name):
        raise ValueError(f"Microservice application named '{name}' seems to be already registered.")

    with open('./src/cumulocity.json') as fp:
        manifest_json = json.load(fp)

    required_roles = manifest_json.get('requiredRoles', [])
    app = Application(c8y, name=name, key=f'{name}-key',
                      type=Application.MICROSERVICE_TYPE,
                      availability=Application.PRIVATE_AVAILABILITY,
                      required_roles=required_roles)
    app = app.create()

    subscription_json = {'application': {'self': f'{c8y.base_url}/application/applications/{app.id}'}}
    c8y.post(f'/tenant/tenants/{c8y.tenant_id}/applications', json=subscription_json)

    print(f"Microservice application '{name}' (ID {app.id}) created. Tenant '{c8y.tenant_id}' subscribed.")


def unregister_microservice(name: str):
    """Unregister a microservice from Cumulocity."""
    load_dotenv()

    try:
        c8y = SimpleCumulocityApp()
        app = c8y.applications.get_all(name=name)[0]
        app.delete()
    except IndexError as e:
        raise LookupError(f"Cannot retrieve information for an application named '{name}'.") from e

    print(f"Microservice application '{name}' (ID {app.id}) deleted.")


def update_microservice(name: str):
    """Update a microservice's required roles at Cumulocity."""
    load_dotenv()

    try:
        c8y = SimpleCumulocityApp()
        app = c8y.applications.get_all(name=name)[0]
        with open('./src/cumulocity.json') as fp:
            manifest_json = json.load(fp)
        required_roles = manifest_json.get('requiredRoles', [])
        app.required_roles = required_roles
        app.update()
    except IndexError as e:
        raise LookupError(f"Cannot retrieve information for an application named '{name}'.") from e

    print(f"Microservice application '{name}' (ID {app.id}) updated.")


def get_bootstrap_credentials(name: str):
    """Get bootstrap user credentials of a registered microservice.

    Returns:
        Tuple of (base_url, tenant, username, password).
    """
    load_dotenv()

    c8y = SimpleCumulocityApp()
    try:
        app = c8y.applications.get_all(name=name)[0]
    except IndexError as e:
        raise LookupError(f"Cannot retrieve information for an application named '{name}'.") from e

    user_json = c8y.get(f'/application/applications/{app.id}/bootstrapUser')
    return c8y.base_url, user_json['tenant'], user_json['name'], user_json['password']
