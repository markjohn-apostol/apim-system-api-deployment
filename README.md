# Anaplan API mock

The OpenAPI contract in [apis/anaplan-api.yml](apis/anaplan-api.yml) exposes
mock investor, fund, entity, transaction, calculation and job endpoints. All
data and job IDs are fictional fixed examples. Path IDs, query filters and
request bodies are ignored: detail endpoints return the same example for any
ID, and POST requests do not start an Anaplan import or process. Job status
and results are fixed and are not linked to submitted requests. The proposed
`lastModified` query parameter is a date (`YYYY-MM-DD`); its final name and
semantics, like the example data shapes, need agreement before integration.

The deployment workflow imports the entire contract and installs operation-level
mock policies from [policies/mock-operations.json](policies/mock-operations.json).
GET mocks return 200 and POST mocks return 202. Existing inherited policies,
including subscription or authorization checks, still apply. The configured
API path is a prefix; for example, the sandbox investor path is
`/anaplan/investors`. The nested job path is
`/anaplan/anaplan/jobs/{jobId}` with that prefix.
The workflow does not create a product or associate this API with one;
configure any required product membership and consumer access separately.

## Global inbound CORS policy

[policies/inbound.xml](policies/inbound.xml) contains the requested global
inbound CORS configuration. It is an inbound section, not a complete APIM
service policy, and the Anaplan workflow does not deploy it. After reviewing
the target service's existing global policy, merge the `cors` element into
**All APIs** > **Inbound processing**, preserving the other global policies.
Do not replace the entire service policy with this file. Lower-scope policies
must inherit the global inbound policy with `<base />` for it to apply.

This allows credentialed requests from the literal `null` origin, which can
include untrusted sandboxed or local documents; review the security impact
across all APIs. Unmatched origins are not authorized by this policy, but
`terminate-unmatched-request="false"` is not a general request-denial control.
Microsoft's CORS policy reference describes allowed origins as `*` or an origin
URI; acceptance of the literal `null` by the target APIM service and its
gateway behavior must be verified before relying on it. If necessary, remove
the added `cors` element to roll back, preserving the remaining global policy.

Run `python -m openapi_spec_validator apis/anaplan-api.yml`,
`python scripts/validate_policies.py`, and
`python -m unittest discover -s tests` after installing the workflow's pinned
OpenAPI validator. The policy check skips empty or whitespace-only XML files
and checks the rest for XML well-formedness; it does not validate APIM policy
semantics or gateway compatibility. These are static checks, not gateway tests.

Before deploying, configure the target environment JSON, GitHub environment
protection, Azure OIDC credentials and appropriate APIM permissions. The import
updates the existing API and deletes unmatched operations; review the target
and existing operation policies first. Policies are applied after import, so a
failed or interrupted deployment can leave operations without mocks. Restrict
gateway access during deployment and verify every operation afterward. To
recover, rerun the corrected workflow or redeploy a reviewed previous commit;
check the API, operations and policies explicitly, since API revisions do not
restore all APIM resources. No Anaplan integration or live gateway validation is
provided by this mock.
