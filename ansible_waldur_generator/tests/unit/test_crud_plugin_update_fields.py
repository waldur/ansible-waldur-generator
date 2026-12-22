"""Which fields the CRUD plugin offers for update when the config lists none."""

from ansible_waldur_generator.api_parser import ApiSpecParser
from ansible_waldur_generator.helpers import ValidationErrorCollector
from ansible_waldur_generator.plugins.crud.plugin import CrudPlugin


def _operation(operation_id, **extra):
    return {
        "operationId": operation_id,
        "responses": {"200": {"description": ""}},
        **extra,
    }


SPEC = {
    "paths": {
        "/api/subnets/": {"get": _operation("subnets_list")},
        "/api/subnets/{uuid}/": {
            "patch": _operation(
                "subnets_partial_update",
                requestBody={
                    "content": {
                        "application/json": {
                            "schema": {"$ref": "#/components/schemas/PatchedSubnet"}
                        }
                    }
                },
            )
        },
    },
    "components": {
        "schemas": {
            "PatchedSubnet": {
                "type": "object",
                "properties": {
                    "uuid": {"type": "string", "readOnly": True},
                    "description": {"type": "string"},
                    "skip_router_connection": {
                        "type": "boolean",
                        "writeOnly": True,
                        "default": False,
                    },
                },
            }
        }
    },
}


def test_inferred_update_fields_leave_out_what_the_api_never_returns():
    parser = ApiSpecParser(SPEC, ValidationErrorCollector())
    config = CrudPlugin()._parse_configuration(
        "subnet",
        {
            "resource_type": "subnet",
            "operations": {
                "check": "subnets_list",
                "create": False,
                "destroy": False,
                "update": "subnets_partial_update",
            },
        },
        parser,
    )

    assert config.update_config.fields == ["description"]
